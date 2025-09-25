import { useState, useEffect, useRef, useCallback } from 'react';
import { trafficApi } from '@/service/apiService';

export interface SignalState {
  direction: 'north' | 'south' | 'east' | 'west';
  status: 'GREEN' | 'RED' | 'YELLOW';
  timeRemaining: number;
  vehicleCount: number;
  queueLength: number;
  avgWaitTime: number;
}

export interface RealTimeTrafficData {
  intersectionId: string;
  timestamp: string;
  signals: SignalState[];
  totalVehicles: number;
  avgWaitTime: number;
  throughput: number;
  avgSpeed: number;
  fuelSaved: number;
  co2Saved: number;
  cycleTime: number;
}

interface UseRealTimeTrafficOptions {
  intervalMs?: number;
  intersectionId?: string;
  autoStart?: boolean;
}

export const useRealTimeTraffic = (options: UseRealTimeTrafficOptions = {}) => {
  const {
    intervalMs = 3000, // 3 seconds default
    intersectionId = 'INT_001',
    autoStart = true
  } = options;

  const [data, setData] = useState<RealTimeTrafficData | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [isConnected, setIsConnected] = useState(false);
  const intervalRef = useRef<NodeJS.Timeout | null>(null);
  const [lastUpdate, setLastUpdate] = useState<Date | null>(null);

  const fetchTrafficData = useCallback(async () => {
    try {
      setIsLoading(true);
      setError(null);

      // Fetch live metrics from backend
      const response = await trafficApi.getLiveMetrics();
      const liveData = response.data;

      // Get signal timing data from a separate endpoint if available
      let signalTimings = null;
      try {
        const timingResponse = await fetch(`${import.meta.env.VITE_API_URL || 'http://localhost:8000'}/api/v1/signals/timings?intersection_id=${intersectionId}`);
        if (timingResponse.ok) {
          signalTimings = await timingResponse.json();
        }
      } catch (err) {
        console.warn('Could not fetch signal timings, using simulated data');
      }

      // Transform backend data to our format with proper signal mapping
      const transformedData: RealTimeTrafficData = {
        intersectionId,
        timestamp: liveData.timestamp,
        signals: ['north', 'south', 'east', 'west'].map((direction, index) => {
          // Try to get signal data from timing endpoint first
          let signalData = null;
          if (signalTimings?.signals) {
            signalData = signalTimings.signals.find((s: any) => s.direction === direction);
          }
          
          // Fallback to live data or simulation
          const detailedData = liveData.wait_times.detailed_data[index] || liveData.wait_times.detailed_data[0] || null;
          const speedData = liveData.speeds.speed_data[index] || liveData.speeds.speed_data[0] || null;
          
          return {
            direction: direction as 'north' | 'south' | 'east' | 'west',
            status: signalData?.current_light?.toUpperCase() as 'GREEN' | 'RED' | 'YELLOW' || 
                   (index < 2 ? 'GREEN' : 'RED'), // First two directions active by default
            timeRemaining: signalData?.time_remaining || Math.floor(Math.random() * 45 + 15),
            vehicleCount: signalData?.vehicle_count || detailedData?.total_vehicles || Math.floor(Math.random() * 20 + 5),
            queueLength: signalData?.queue_length || Math.floor(Math.random() * 10 + 2),
            avgWaitTime: detailedData?.avg_wait_time || Math.random() * 30 + 10
          };
        }),
        totalVehicles: liveData.wait_times.detailed_data.reduce((sum, item) => sum + item.total_vehicles, 0),
        avgWaitTime: liveData.wait_times.overall_avg_wait_time,
        throughput: liveData.speeds.speed_data[0]?.avg_throughput || 0,
        avgSpeed: liveData.speeds.overall_avg_speed,
        fuelSaved: liveData.environmental_impact.total_fuel_saved,
        co2Saved: liveData.environmental_impact.total_co2_saved,
        cycleTime: 120 // Default cycle time
      };

      setData(transformedData);
      setIsConnected(true);
      setLastUpdate(new Date());
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Failed to fetch traffic data';
      setError(errorMessage);
      setIsConnected(false);
      console.error('Real-time traffic data fetch error:', err);
    } finally {
      setIsLoading(false);
    }
  }, [intersectionId]);

  const startPolling = useCallback(() => {
    if (intervalRef.current) {
      clearInterval(intervalRef.current);
    }

    // Fetch immediately
    fetchTrafficData();

    // Set up polling
    intervalRef.current = setInterval(fetchTrafficData, intervalMs);
  }, [fetchTrafficData, intervalMs]);

  const stopPolling = useCallback(() => {
    if (intervalRef.current) {
      clearInterval(intervalRef.current);
      intervalRef.current = null;
    }
    setIsConnected(false);
  }, []);

  const refreshData = useCallback(() => {
    fetchTrafficData();
  }, [fetchTrafficData]);

  // Auto-start polling if enabled
  useEffect(() => {
    if (autoStart) {
      startPolling();
    }

    return () => {
      stopPolling();
    };
  }, [autoStart, startPolling, stopPolling]);

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      if (intervalRef.current) {
        clearInterval(intervalRef.current);
      }
    };
  }, []);

  return {
    data,
    isLoading,
    error,
    isConnected,
    lastUpdate,
    startPolling,
    stopPolling,
    refreshData,
    // Helper functions
    getSignalByDirection: (direction: 'north' | 'south' | 'east' | 'west') => 
      data?.signals.find(signal => signal.direction === direction),
    getTotalQueueLength: () => 
      data?.signals.reduce((sum, signal) => sum + signal.queueLength, 0) || 0,
    getActiveSignals: () => 
      data?.signals.filter(signal => signal.status === 'GREEN') || []
  };
};

export default useRealTimeTraffic;
