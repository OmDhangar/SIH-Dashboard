import { useState, useEffect, useRef, useCallback } from 'react';

export interface RealtimeStatus {
  current_phase: {
    phase_id: number;
    active_directions: string[];
    remaining_time: number;
  };
  directions: {
    [key: string]: {
      signal_status: 'GREEN' | 'RED' | 'YELLOW';
      remaining_time: number;
    };
  };
}

export interface WebSocketTrafficData {
  intersectionId: string;
  timestamp: string;
  realtimeStatus: RealtimeStatus;
  messageType: string;
}

export interface WebSocketMessage {
  type: string;
  intersection_id?: string;
  data?: RealtimeStatus;
  timestamp?: string;
  message?: string;
  client_id?: string;
}

interface UseWebSocketTrafficOptions {
  intersectionId?: string;
  autoConnect?: boolean;
  reconnectInterval?: number;
  maxReconnectAttempts?: number;
  wsUrl?: string;
}

export const useWebSocketTraffic = (options: UseWebSocketTrafficOptions = {}) => {
  const {
    intersectionId = 'INT_001',
    autoConnect = true,
    reconnectInterval = 3000,
    maxReconnectAttempts = 5,
    wsUrl = `ws://localhost:8000/api/ws/intersection/${intersectionId}`
  } = options;

  const [data, setData] = useState<WebSocketTrafficData | null>(null);
  const [isConnected, setIsConnected] = useState(false);
  const [isConnecting, setIsConnecting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [lastUpdate, setLastUpdate] = useState<Date | null>(null);
  const [reconnectAttempts, setReconnectAttempts] = useState(0);

  const wsRef = useRef<WebSocket | null>(null);
  const reconnectTimeoutRef = useRef<NodeJS.Timeout | null>(null);
  const pingIntervalRef = useRef<NodeJS.Timeout | null>(null);

  const connect = useCallback(() => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      return; // Already connected
    }

    setIsConnecting(true);
    setError(null);

    try {
      const ws = new WebSocket(wsUrl);
      wsRef.current = ws;

      ws.onopen = () => {
        console.log(`WebSocket connected to intersection ${intersectionId}`);
        setIsConnected(true);
        setIsConnecting(false);
        setError(null);
        setReconnectAttempts(0);

        // Send subscription message
        ws.send(JSON.stringify({
          type: 'subscribe_updates'
        }));

        // Set up ping interval to keep connection alive
        pingIntervalRef.current = setInterval(() => {
          if (ws.readyState === WebSocket.OPEN) {
            ws.send(JSON.stringify({ type: 'ping' }));
          }
        }, 30000); // Ping every 30 seconds
      };

      ws.onmessage = (event) => {
        try {
          const message: WebSocketMessage = JSON.parse(event.data);
          
          switch (message.type) {
            case 'realtime_status':
              if (message.data) {
                const trafficData: WebSocketTrafficData = {
                  intersectionId: message.intersection_id || intersectionId,
                  timestamp: message.timestamp || new Date().toISOString(),
                  realtimeStatus: message.data,
                  messageType: message.type
                };
                setData(trafficData);
                setLastUpdate(new Date());
              }
              break;

            case 'connection_established':
              console.log('WebSocket connection established:', message.message);
              break;

            case 'subscription_confirmed':
              console.log('Subscription confirmed for intersection:', message.intersection_id);
              break;

            case 'ping':
              // Respond to server ping
              ws.send(JSON.stringify({ type: 'pong' }));
              break;

            case 'error':
              console.error('WebSocket error message:', message.message);
              setError(message.message || 'Unknown WebSocket error');
              break;

            default:
              console.log('Unknown message type:', message.type, message);
          }
        } catch (err) {
          console.error('Error parsing WebSocket message:', err);
          setError('Failed to parse WebSocket message');
        }
      };

      ws.onclose = (event) => {
        console.log('WebSocket connection closed:', event.code, event.reason);
        setIsConnected(false);
        setIsConnecting(false);

        // Clear ping interval
        if (pingIntervalRef.current) {
          clearInterval(pingIntervalRef.current);
          pingIntervalRef.current = null;
        }

        // Attempt to reconnect if not a normal closure
        if (event.code !== 1000 && reconnectAttempts < maxReconnectAttempts) {
          setReconnectAttempts(prev => prev + 1);
          reconnectTimeoutRef.current = setTimeout(() => {
            console.log(`Attempting to reconnect... (${reconnectAttempts + 1}/${maxReconnectAttempts})`);
            connect();
          }, reconnectInterval);
        } else if (reconnectAttempts >= maxReconnectAttempts) {
          setError('Maximum reconnection attempts reached');
        }
      };

      ws.onerror = (event) => {
        console.error('WebSocket error:', event);
        setError('WebSocket connection error');
        setIsConnecting(false);
      };

    } catch (err) {
      console.error('Failed to create WebSocket connection:', err);
      setError('Failed to create WebSocket connection');
      setIsConnecting(false);
    }
  }, [wsUrl, intersectionId, reconnectAttempts, maxReconnectAttempts, reconnectInterval]);

  const disconnect = useCallback(() => {
    // Clear reconnection timeout
    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current);
      reconnectTimeoutRef.current = null;
    }

    // Clear ping interval
    if (pingIntervalRef.current) {
      clearInterval(pingIntervalRef.current);
      pingIntervalRef.current = null;
    }

    // Close WebSocket connection
    if (wsRef.current) {
      wsRef.current.close(1000, 'Manual disconnect');
      wsRef.current = null;
    }

    setIsConnected(false);
    setIsConnecting(false);
    setReconnectAttempts(0);
  }, []);

  const sendMessage = useCallback((message: any) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify(message));
      return true;
    } else {
      console.warn('WebSocket not connected, cannot send message');
      return false;
    }
  }, []);

  const requestCurrentStatus = useCallback(() => {
    return sendMessage({ type: 'request_current_status' });
  }, [sendMessage]);

  const sendManualOverride = useCallback((direction: string, signalState: string, duration: number = 30) => {
    return sendMessage({
      type: 'manual_override',
      direction,
      signal_state: signalState,
      duration
    });
  }, [sendMessage]);

  // Auto-connect if enabled
  useEffect(() => {
    if (autoConnect) {
      connect();
    }

    return () => {
      disconnect();
    };
  }, [autoConnect, connect, disconnect]);

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      disconnect();
    };
  }, [disconnect]);

  // Helper functions to work with the realtime status data
  const getSignalStatus = useCallback((direction: 'north' | 'south' | 'east' | 'west') => {
    return data?.realtimeStatus.directions[direction] || null;
  }, [data]);

  const getCurrentPhase = useCallback(() => {
    return data?.realtimeStatus.current_phase || null;
  }, [data]);

  const getActiveDirections = useCallback(() => {
    return data?.realtimeStatus.current_phase.active_directions || [];
  }, [data]);

  const getAllSignals = useCallback(() => {
    if (!data?.realtimeStatus.directions) return [];
    
    return Object.entries(data.realtimeStatus.directions).map(([direction, signal]) => ({
      direction: direction as 'north' | 'south' | 'east' | 'west',
      ...signal
    }));
  }, [data]);

  return {
    // Connection state
    isConnected,
    isConnecting,
    error,
    lastUpdate,
    reconnectAttempts,

    // Data
    data,
    realtimeStatus: data?.realtimeStatus || null,

    // Connection control
    connect,
    disconnect,
    sendMessage,

    // Specific actions
    requestCurrentStatus,
    sendManualOverride,

    // Helper functions
    getSignalStatus,
    getCurrentPhase,
    getActiveDirections,
    getAllSignals,

    // Connection info
    connectionState: wsRef.current?.readyState || WebSocket.CLOSED,
    intersectionId
  };
};

export default useWebSocketTraffic;
