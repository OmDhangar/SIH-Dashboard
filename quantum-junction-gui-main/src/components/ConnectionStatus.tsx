import React from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { AlertCircle, CheckCircle, XCircle, Clock } from 'lucide-react';

interface ConnectionStatusProps {
  websocket: {
    connected: boolean;
    error: string | null;
    lastUpdate: Date | null;
  };
  polling: {
    connected: boolean;
    error: string | null;
    lastUpdate: Date | null;
  };
  primarySource: 'websocket' | 'polling';
  connectionStatus: string;
}

export const ConnectionStatus: React.FC<ConnectionStatusProps> = ({
  websocket,
  polling,
  primarySource,
  connectionStatus
}) => {
  const getStatusIcon = (connected: boolean, error: string | null) => {
    if (error) return <XCircle className="w-4 h-4 text-red-500" />;
    if (connected) return <CheckCircle className="w-4 h-4 text-green-500" />;
    return <Clock className="w-4 h-4 text-yellow-500" />;
  };

  const getStatusColor = (connected: boolean, error: string | null) => {
    if (error) return 'destructive';
    if (connected) return 'default';
    return 'secondary';
  };

  const formatLastUpdate = (lastUpdate: Date | null) => {
    if (!lastUpdate) return 'Never';
    const now = new Date();
    const diff = Math.floor((now.getTime() - lastUpdate.getTime()) / 1000);
    if (diff < 60) return `${diff}s ago`;
    if (diff < 3600) return `${Math.floor(diff / 60)}m ago`;
    return `${Math.floor(diff / 3600)}h ago`;
  };

  return (
    <Card className="w-full">
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <AlertCircle className="w-5 h-5" />
          Connection Status
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        {/* Primary Source Indicator */}
        <div className="flex items-center justify-between">
          <span className="text-sm font-medium">Primary Data Source:</span>
          <Badge variant={primarySource === 'websocket' ? 'default' : 'secondary'}>
            {primarySource === 'websocket' ? 'WebSocket (Real-time)' : 'Polling (Fallback)'}
          </Badge>
        </div>

        {/* WebSocket Status */}
        <div className="space-y-2">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              {getStatusIcon(websocket.connected, websocket.error)}
              <span className="text-sm font-medium">WebSocket</span>
            </div>
            <Badge variant={getStatusColor(websocket.connected, websocket.error)}>
              {websocket.error ? 'Error' : websocket.connected ? 'Connected' : 'Disconnected'}
            </Badge>
          </div>
          {websocket.error && (
            <p className="text-xs text-red-600 bg-red-50 p-2 rounded">
              {websocket.error}
            </p>
          )}
          <p className="text-xs text-gray-600">
            Last Update: {formatLastUpdate(websocket.lastUpdate)}
          </p>
        </div>

        {/* Polling Status */}
        <div className="space-y-2">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              {getStatusIcon(polling.connected, polling.error)}
              <span className="text-sm font-medium">REST API Polling</span>
            </div>
            <Badge variant={getStatusColor(polling.connected, polling.error)}>
              {polling.error ? 'Error' : polling.connected ? 'Active' : 'Inactive'}
            </Badge>
          </div>
          {polling.error && (
            <p className="text-xs text-red-600 bg-red-50 p-2 rounded">
              {polling.error}
            </p>
          )}
          <p className="text-xs text-gray-600">
            Last Update: {formatLastUpdate(polling.lastUpdate)}
          </p>
        </div>

        {/* Overall Status */}
        <div className="pt-2 border-t">
          <div className="flex items-center justify-between">
            <span className="text-sm font-medium">Overall Status:</span>
            <Badge variant={connectionStatus.includes('connected') ? 'default' : 'destructive'}>
              {connectionStatus.replace('_', ' ').toUpperCase()}
            </Badge>
          </div>
        </div>

        {/* Troubleshooting Tips */}
        {(!websocket.connected && !polling.connected) && (
          <div className="mt-4 p-3 bg-yellow-50 border border-yellow-200 rounded">
            <h4 className="text-sm font-medium text-yellow-800 mb-2">Troubleshooting:</h4>
            <ul className="text-xs text-yellow-700 space-y-1">
              <li>• Check if backend server is running on localhost:8000</li>
              <li>• Verify Redis server is running (for WebSocket)</li>
              <li>• Check network connectivity</li>
              <li>• Review browser console for errors</li>
            </ul>
          </div>
        )}
      </CardContent>
    </Card>
  );
};

export default ConnectionStatus;
