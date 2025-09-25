import React from 'react';
import { useRealTimeTraffic } from './hooks/useRealTimeTraffic';
import { Card, CardContent, CardHeader, CardTitle } from './components/ui/card';

export const TestRealTime: React.FC = () => {
  const { data, isLoading, error, isConnected, lastUpdate } = useRealTimeTraffic({
    intersectionId: 'INT_001',
    intervalMs: 3000
  });

  return (
    <Card className="w-full max-w-2xl mx-auto">
      <CardHeader>
        <CardTitle>Real-Time Traffic Test</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="space-y-4">
          <div className="flex items-center gap-2">
            <div className={`w-3 h-3 rounded-full ${isConnected ? 'bg-green-500' : 'bg-red-500'}`} />
            <span>Status: {isConnected ? 'Connected' : 'Disconnected'}</span>
          </div>
          
          {isLoading && <div>Loading...</div>}
          {error && <div className="text-red-600">Error: {error}</div>}
          {lastUpdate && <div>Last Update: {lastUpdate.toLocaleTimeString()}</div>}
          
          {data && (
            <div className="space-y-2">
              <h3 className="font-semibold">Traffic Data:</h3>
              <div>Total Vehicles: {data.totalVehicles}</div>
              <div>Avg Wait Time: {data.avgWaitTime.toFixed(1)}s</div>
              <div>Avg Speed: {data.avgSpeed.toFixed(1)} km/h</div>
              
              <h4 className="font-semibold mt-4">Signal States:</h4>
              {data.signals.map((signal, index) => (
                <div key={index} className="flex items-center gap-2">
                  <span className="capitalize">{signal.direction}:</span>
                  <span className={`px-2 py-1 rounded text-xs ${
                    signal.status === 'GREEN' ? 'bg-green-100 text-green-800' :
                    signal.status === 'RED' ? 'bg-red-100 text-red-800' :
                    'bg-yellow-100 text-yellow-800'
                  }`}>
                    {signal.status}
                  </span>
                  <span>{signal.timeRemaining}s</span>
                  <span>{signal.vehicleCount} vehicles</span>
                </div>
              ))}
            </div>
          )}
        </div>
      </CardContent>
    </Card>
  );
};

export default TestRealTime;
