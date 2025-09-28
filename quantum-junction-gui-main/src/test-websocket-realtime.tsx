import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { useWebSocketTraffic } from '@/hooks/useWebSocketTraffic';

interface TrafficSignalDisplayProps {
  direction: string;
  signal: {
    signal_status: 'GREEN' | 'RED' | 'YELLOW';
    remaining_time: number;
  };
}

const TrafficSignalDisplay: React.FC<TrafficSignalDisplayProps> = ({ direction, signal }) => {
  const getSignalColor = (status: string) => {
    switch (status) {
      case 'GREEN': return 'bg-green-500';
      case 'YELLOW': return 'bg-yellow-500';
      case 'RED': return 'bg-red-500';
      default: return 'bg-gray-500';
    }
  };

  const getSignalTextColor = (status: string) => {
    switch (status) {
      case 'GREEN': return 'text-green-700';
      case 'YELLOW': return 'text-yellow-700';
      case 'RED': return 'text-red-700';
      default: return 'text-gray-700';
    }
  };

  return (
    <div className="flex flex-col items-center p-4 border rounded-lg">
      <h3 className="font-semibold text-lg mb-2 capitalize">{direction}</h3>
      <div className={`w-16 h-16 rounded-full ${getSignalColor(signal.signal_status)} mb-2 flex items-center justify-center`}>
        <span className="text-white font-bold">{signal.signal_status[0]}</span>
      </div>
      <Badge variant="outline" className={getSignalTextColor(signal.signal_status)}>
        {signal.remaining_time}s
      </Badge>
    </div>
  );
};

const WebSocketRealtimeTest: React.FC = () => {
  const [connectionHistory, setConnectionHistory] = useState<string[]>([]);
  const [messageCount, setMessageCount] = useState(0);
  const [lastMessageTime, setLastMessageTime] = useState<Date | null>(null);
  const [cycleCount, setCycleCount] = useState(0);
  const [emergencyActive, setEmergencyActive] = useState(false);

  const {
    isConnected,
    isConnecting,
    error,
    data,
    realtimeStatus,
    connect,
    disconnect,
    sendManualOverride,
    getAllSignals,
    getCurrentPhase,
    getActiveDirections
  } = useWebSocketTraffic({
    intersectionId: 'INT_001',
    autoConnect: true,
    wsUrl: 'ws://localhost:8000/api/ws/intersection/INT_001'
  });

  // Track connection changes
  useEffect(() => {
    const status = isConnected ? 'Connected' : isConnecting ? 'Connecting...' : 'Disconnected';
    const timestamp = new Date().toLocaleTimeString();
    setConnectionHistory(prev => [`${timestamp}: ${status}`, ...prev.slice(0, 9)]);
  }, [isConnected, isConnecting]);

  // Track messages
  useEffect(() => {
    if (data) {
      setMessageCount(prev => prev + 1);
      setLastMessageTime(new Date());
      
      // Extract cycle count and emergency status from raw data
      const rawData = data as any;
      if (rawData.cycle_count !== undefined) {
        setCycleCount(rawData.cycle_count);
      }
      if (rawData.emergency_active !== undefined) {
        setEmergencyActive(rawData.emergency_active);
      }
    }
  }, [data]);

  const handleManualOverride = async (direction: string) => {
    const newSignal = 'GREEN';
    const success = sendManualOverride(direction, newSignal, 30);
    
    if (success) {
      setConnectionHistory(prev => [
        `${new Date().toLocaleTimeString()}: Manual override sent - ${direction} -> ${newSignal}`,
        ...prev.slice(0, 9)
      ]);
    }
  };

  const signals = getAllSignals();
  const currentPhase = getCurrentPhase();
  const activeDirections = getActiveDirections();

  return (
    <div className="p-6 max-w-6xl mx-auto">
      <div className="mb-6">
        <h1 className="text-3xl font-bold mb-2">🚦 WebSocket Real-time Traffic Test</h1>
        <p className="text-gray-600">Testing real-time traffic data via WebSocket connection</p>
      </div>

      {/* Connection Status */}
      <Card className="mb-6">
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <div className={`w-3 h-3 rounded-full ${
              isConnected ? 'bg-green-500' : 
              isConnecting ? 'bg-yellow-500' : 
              'bg-red-500'
            }`}></div>
            Connection Status
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div>
              <p className="text-sm text-gray-600">Status</p>
              <p className="font-semibold">
                {isConnected ? '🟢 Connected' : 
                 isConnecting ? '🟡 Connecting' : 
                 '🔴 Disconnected'}
              </p>
            </div>
            <div>
              <p className="text-sm text-gray-600">Messages Received</p>
              <p className="font-semibold">{messageCount}</p>
            </div>
            <div>
              <p className="text-sm text-gray-600">Last Update</p>
              <p className="font-semibold">
                {lastMessageTime ? lastMessageTime.toLocaleTimeString() : 'None'}
              </p>
            </div>
            <div>
              <p className="text-sm text-gray-600">Cycle Count</p>
              <p className="font-semibold">{cycleCount}</p>
            </div>
          </div>
          
          {error && (
            <div className="mt-4 p-3 bg-red-100 border border-red-300 rounded">
              <p className="text-red-700">Error: {error}</p>
            </div>
          )}

          <div className="mt-4 flex gap-2">
            <Button onClick={connect} disabled={isConnected || isConnecting}>
              Connect
            </Button>
            <Button onClick={disconnect} disabled={!isConnected} variant="outline">
              Disconnect
            </Button>
          </div>
        </CardContent>
      </Card>

      {/* Emergency Status */}
      {emergencyActive && (
        <Card className="mb-6 border-red-500 bg-red-50">
          <CardHeader>
            <CardTitle className="text-red-700">🚨 Emergency Active</CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-red-600">Emergency vehicle priority is currently active</p>
          </CardContent>
        </Card>
      )}

      {/* Current Phase Info */}
      {currentPhase && (
        <Card className="mb-6">
          <CardHeader>
            <CardTitle>Current Traffic Phase</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div>
                <p className="text-sm text-gray-600">Phase ID</p>
                <p className="font-semibold">{currentPhase.phase_id}</p>
              </div>
              <div>
                <p className="text-sm text-gray-600">Active Directions</p>
                <p className="font-semibold">{activeDirections.join(', ')}</p>
              </div>
              <div>
                <p className="text-sm text-gray-600">Remaining Time</p>
                <p className="font-semibold">{currentPhase.remaining_time}s</p>
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Traffic Signals */}
      {realtimeStatus && (
        <Card className="mb-6">
          <CardHeader>
            <CardTitle>Traffic Signals</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              {Object.entries(realtimeStatus.directions).map(([direction, signal]) => (
                <TrafficSignalDisplay
                  key={direction}
                  direction={direction}
                  signal={signal}
                />
              ))}
            </div>
            
            {/* Manual Override Buttons */}
            <div className="mt-6">
              <h4 className="font-semibold mb-3">Manual Override Test</h4>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-2">
                {['north', 'south', 'east', 'west'].map(direction => (
                  <Button
                    key={direction}
                    onClick={() => handleManualOverride(direction)}
                    disabled={!isConnected}
                    variant="outline"
                    size="sm"
                  >
                    Override {direction}
                  </Button>
                ))}
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Connection History */}
      <Card>
        <CardHeader>
          <CardTitle>Connection History</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-1 max-h-48 overflow-y-auto">
            {connectionHistory.map((entry, index) => (
              <p key={index} className="text-sm font-mono bg-gray-100 p-2 rounded">
                {entry}
              </p>
            ))}
          </div>
        </CardContent>
      </Card>

      {/* Raw Data Display */}
      {data && (
        <Card className="mt-6">
          <CardHeader>
            <CardTitle>Raw WebSocket Data</CardTitle>
          </CardHeader>
          <CardContent>
            <pre className="text-xs bg-gray-100 p-4 rounded overflow-auto max-h-64">
              {JSON.stringify(data, null, 2)}
            </pre>
          </CardContent>
        </Card>
      )}
    </div>
  );
};

export default WebSocketRealtimeTest;
