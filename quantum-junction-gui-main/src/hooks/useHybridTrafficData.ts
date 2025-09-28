import { useState, useEffect, useCallback } from 'react';
import { useWebSocketTraffic, RealtimeStatus } from './useWebSocketTraffic';
import { useRealTimeTraffic, RealTimeTrafficData } from './useRealTimeTraffic';

export interface HybridTrafficData {
  // Unified signal state
  signals: Array<{
    direction: 'north' | 'south' | 'east' | 'west';
    status: 'GREEN' | 'RED' | 'YELLOW';
    timeRemaining: number;
    vehicleCount?: number;
    queueLength?: number;
    avgWaitTime?: number;
  }>;
  
  // Current phase information
  currentPhase: {
    phaseId: number;
    activeDirections: string[];
    remainingTime: number;
  };
  
  // Metrics (from polling data)
  metrics: {
    totalVehicles: number;
    avgWaitTime: number;
    throughput: number;
    avgSpeed: number;
    fuelSaved: number;
    co2Saved: number;
    cycleTime: number;
  };
  
  // Connection info
  connectionInfo: {
    websocketConnected: boolean;
    pollingActive: boolean;
    primarySource: 'websocket' | 'polling';
    lastUpdate: Date | null;
  };
}

interface UseHybridTrafficDataOptions {
  intersectionId?: string;
  enableWebSocket?: boolean;
  enablePolling?: boolean;
  pollingInterval?: number;
  wsUrl?: string;
  fallbackToPolling?: boolean;
}

export const useHybridTrafficData = (options: UseHybridTrafficDataOptions = {}) => {
  const {
    intersectionId = 'INT_001',
    enableWebSocket = true,
    enablePolling = true,
    pollingInterval = 5000, // Slower polling when WebSocket is primary
    wsUrl,
    fallbackToPolling = true
  } = options;

  const [hybridData, setHybridData] = useState<HybridTrafficData | null>(null);
  const [primarySource, setPrimarySource] = useState<'websocket' | 'polling'>('websocket');

  // WebSocket hook
  const {
    isConnected: wsConnected,
    realtimeStatus,
    error: wsError,
    lastUpdate: wsLastUpdate,
    sendManualOverride,
    connect: connectWs,
    disconnect: disconnectWs
  } = useWebSocketTraffic({
    intersectionId,
    autoConnect: enableWebSocket,
    wsUrl
  });

  // Polling hook (with slower interval when WebSocket is working)
  const {
    data: pollingData,
    isConnected: pollingConnected,
    error: pollingError,
    lastUpdate: pollingLastUpdate,
    startPolling,
    stopPolling
  } = useRealTimeTraffic({
    intersectionId,
    intervalMs: pollingInterval,
    autoStart: enablePolling && (!enableWebSocket || !wsConnected)
  });

  // Convert WebSocket realtime status to unified format
  const convertRealtimeStatusToSignals = useCallback((realtimeStatus: RealtimeStatus) => {
    const directions: Array<'north' | 'south' | 'east' | 'west'> = ['north', 'south', 'east', 'west'];
    
    return directions.map(direction => ({
      direction,
      status: realtimeStatus.directions[direction]?.signal_status || 'RED',
      timeRemaining: realtimeStatus.directions[direction]?.remaining_time || 0
    }));
  }, []);

  // Convert polling data to unified format
  const convertPollingDataToSignals = useCallback((pollingData: RealTimeTrafficData) => {
    return pollingData.signals.map(signal => ({
      direction: signal.direction,
      status: signal.status,
      timeRemaining: signal.timeRemaining,
      vehicleCount: signal.vehicleCount,
      queueLength: signal.queueLength,
      avgWaitTime: signal.avgWaitTime
    }));
  }, []);

  // Determine primary data source and merge data
  useEffect(() => {
    let newPrimarySource: 'websocket' | 'polling' = 'polling';
    let signals: HybridTrafficData['signals'] = [];
    let currentPhase: HybridTrafficData['currentPhase'] = {
      phaseId: 0,
      activeDirections: [],
      remainingTime: 0
    };
    let lastUpdate: Date | null = null;

    // Prefer WebSocket data if available and connected
    if (enableWebSocket && wsConnected && realtimeStatus) {
      newPrimarySource = 'websocket';
      signals = convertRealtimeStatusToSignals(realtimeStatus);
      currentPhase = {
        phaseId: realtimeStatus.current_phase.phase_id,
        activeDirections: realtimeStatus.current_phase.active_directions,
        remainingTime: realtimeStatus.current_phase.remaining_time
      };
      lastUpdate = wsLastUpdate;
    }
    // Fallback to polling data only if it has valid data
    else if (enablePolling && pollingData && pollingConnected) {
      // Check if polling data has meaningful values (not all zeros)
      const hasValidData = pollingData.signals.some(s => 
        s.timeRemaining > 0 || s.vehicleCount > 0 || s.queueLength > 0
      );
      
      if (hasValidData) {
        newPrimarySource = 'polling';
        signals = convertPollingDataToSignals(pollingData);
        currentPhase = {
          phaseId: 0, // Polling data doesn't have phase info
          activeDirections: pollingData.signals
            .filter(s => s.status === 'GREEN')
            .map(s => s.direction),
          remainingTime: Math.min(...pollingData.signals.map(s => s.timeRemaining))
        };
        lastUpdate = pollingLastUpdate;
      } else {
        // No valid data available - show empty state
        signals = ['north', 'south', 'east', 'west'].map(direction => ({
          direction: direction as 'north' | 'south' | 'east' | 'west',
          status: 'RED' as const,
          timeRemaining: 0,
          vehicleCount: 0,
          queueLength: 0,
          avgWaitTime: 0
        }));
      }
    }
    // No data sources available
    else {
      signals = ['north', 'south', 'east', 'west'].map(direction => ({
        direction: direction as 'north' | 'south' | 'east' | 'west',
        status: 'RED' as const,
        timeRemaining: 0,
        vehicleCount: 0,
        queueLength: 0,
        avgWaitTime: 0
      }));
    }

    // Merge additional data from polling (metrics)
    const metrics: HybridTrafficData['metrics'] = pollingData ? {
      totalVehicles: pollingData.totalVehicles,
      avgWaitTime: pollingData.avgWaitTime,
      throughput: pollingData.throughput,
      avgSpeed: pollingData.avgSpeed,
      fuelSaved: pollingData.fuelSaved,
      co2Saved: pollingData.co2Saved,
      cycleTime: pollingData.cycleTime
    } : {
      totalVehicles: 0,
      avgWaitTime: 0,
      throughput: 0,
      avgSpeed: 0,
      fuelSaved: 0,
      co2Saved: 0,
      cycleTime: 120
    };

    // If using WebSocket for signals, enhance with vehicle data from polling
    if (newPrimarySource === 'websocket' && pollingData) {
      signals = signals.map((wsSignal, index) => {
        const pollingSignal = pollingData.signals[index];
        return {
          ...wsSignal,
          vehicleCount: pollingSignal?.vehicleCount || 0,
          queueLength: pollingSignal?.queueLength || 0,
          avgWaitTime: pollingSignal?.avgWaitTime || 0
        };
      });
    }

    setPrimarySource(newPrimarySource);
    setHybridData({
      signals,
      currentPhase,
      metrics,
      connectionInfo: {
        websocketConnected: wsConnected,
        pollingActive: pollingConnected,
        primarySource: newPrimarySource,
        lastUpdate
      }
    });

  }, [
    enableWebSocket, wsConnected, realtimeStatus, wsLastUpdate,
    enablePolling, pollingData, pollingConnected, pollingLastUpdate,
    convertRealtimeStatusToSignals, convertPollingDataToSignals
  ]);

  // Manage polling based on WebSocket status
  useEffect(() => {
    if (fallbackToPolling) {
      if (enableWebSocket && wsConnected) {
        // WebSocket is working, slow down or stop polling
        if (enablePolling && pollingInterval > 10000) {
          // Keep slow polling for metrics
          startPolling();
        } else {
          stopPolling();
        }
      } else if (enablePolling) {
        // WebSocket not available, use normal polling
        startPolling();
      }
    }
  }, [wsConnected, enableWebSocket, enablePolling, fallbackToPolling, startPolling, stopPolling, pollingInterval]);

  // Manual override function that uses WebSocket if available, falls back to API
  const handleManualOverride = useCallback(async (direction: string, signalState: string, duration: number = 30) => {
    if (wsConnected && sendManualOverride) {
      // Use WebSocket for real-time override
      const success = sendManualOverride(direction, signalState, duration);
      if (success) {
        return { success: true, method: 'websocket' };
      }
    }
    
    // Fallback to REST API (existing implementation)
    try {
      const { trafficApi } = await import('@/service/apiService');
      await trafficApi.updateSignalTiming(`${direction[0]}-straight`, signalState, duration);
      return { success: true, method: 'rest_api' };
    } catch (error) {
      return { success: false, error: error instanceof Error ? error.message : 'Unknown error' };
    }
  }, [wsConnected, sendManualOverride]);

  // Helper functions
  const getSignalByDirection = useCallback((direction: 'north' | 'south' | 'east' | 'west') => {
    return hybridData?.signals.find(signal => signal.direction === direction) || null;
  }, [hybridData]);

  const getActiveSignals = useCallback(() => {
    return hybridData?.signals.filter(signal => signal.status === 'GREEN') || [];
  }, [hybridData]);

  const getTotalQueueLength = useCallback(() => {
    return hybridData?.signals.reduce((sum, signal) => sum + (signal.queueLength || 0), 0) || 0;
  }, [hybridData]);

  const isRealTimeConnected = useCallback(() => {
    return wsConnected || pollingConnected;
  }, [wsConnected, pollingConnected]);

  const getConnectionStatus = useCallback(() => {
    if (wsConnected) return 'websocket_connected';
    if (pollingConnected) return 'polling_connected';
    if (wsError && pollingError) return 'all_failed';
    if (wsError) return 'websocket_failed';
    if (pollingError) return 'polling_failed';
    return 'connecting';
  }, [wsConnected, pollingConnected, wsError, pollingError]);

  return {
    // Main data
    data: hybridData,
    
    // Connection status
    isConnected: isRealTimeConnected(),
    connectionStatus: getConnectionStatus(),
    primarySource,
    
    // Individual connection states
    websocket: {
      connected: wsConnected,
      error: wsError,
      lastUpdate: wsLastUpdate
    },
    polling: {
      connected: pollingConnected,
      error: pollingError,
      lastUpdate: pollingLastUpdate
    },
    
    // Actions
    manualOverride: handleManualOverride,
    
    // Connection control
    reconnectWebSocket: connectWs,
    disconnectWebSocket: disconnectWs,
    startPolling,
    stopPolling,
    
    // Helper functions
    getSignalByDirection,
    getActiveSignals,
    getTotalQueueLength,
    
    // Raw data access
    rawWebSocketData: realtimeStatus,
    rawPollingData: pollingData
  };
};

export default useHybridTrafficData;
