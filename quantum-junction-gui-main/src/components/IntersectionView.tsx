import { LaneData, TrafficLightState, ControlMode } from "./TrafficDashboard";
import { LaneControl } from "./LaneControl";
import { ArrowUp, ArrowDown, ArrowLeft, ArrowRight, Wifi, WifiOff, RefreshCw, Clock } from "lucide-react";
import { useRealTimeTraffic } from "@/hooks/useRealTimeTraffic";
import { Button } from "./ui/button";
import { Badge } from "./ui/badge";
import { useEffect, useState } from "react";

interface IntersectionViewProps {
  lanes: LaneData[];
  onManualOverride: (laneId: string, newLight: TrafficLightState) => void;
  controlMode: ControlMode;
  intersectionId?: string;
  enableRealTime?: boolean;
}

export const IntersectionView = ({ 
  lanes, 
  onManualOverride, 
  controlMode, 
  intersectionId = "INT_001",
  enableRealTime = true 
}: IntersectionViewProps) => {
  const [realTimeLanes, setRealTimeLanes] = useState<LaneData[]>(lanes);
  
  const { 
    data: realTimeData, 
    isLoading, 
    error, 
    isConnected, 
    lastUpdate,
    refreshData 
  } = useRealTimeTraffic({ 
    intersectionId,
    intervalMs: 3000, // 3 seconds
    autoStart: enableRealTime
  });

  // Update lanes with real-time data
  useEffect(() => {
    if (enableRealTime && realTimeData) {
      const updatedLanes = lanes.map(lane => {
        const realTimeSignal = realTimeData.signals.find(s => s.direction === lane.direction);
        if (realTimeSignal) {
          return {
            ...lane,
            currentLight: realTimeSignal.status.toLowerCase() as TrafficLightState,
            timeRemaining: realTimeSignal.timeRemaining,
            vehicleCount: realTimeSignal.vehicleCount
          };
        }
        return lane;
      });
      setRealTimeLanes(updatedLanes);
    } else {
      setRealTimeLanes(lanes);
    }
  }, [realTimeData, lanes, enableRealTime]);
  const getLanesByDirection = (direction: string) => 
    realTimeLanes.filter(lane => lane.direction === direction);

  const getDirectionIcon = (direction: string) => {
    switch (direction) {
      case "north": return <ArrowUp className="w-6 h-6" />;
      case "south": return <ArrowDown className="w-6 h-6" />;
      case "east": return <ArrowRight className="w-6 h-6" />;
      case "west": return <ArrowLeft className="w-6 h-6" />;
      default: return null;
    }
  };

  return (
    <div className="control-card p-6">
      {/* Real-time Status Header */}
      {enableRealTime && (
        <div className="mb-4 p-3 bg-muted/30 rounded-lg border">
          <div className="flex items-center justify-between mb-2">
            <div className="flex items-center gap-2">
              {isConnected ? (
                <Wifi className="w-4 h-4 text-green-500" />
              ) : (
                <WifiOff className="w-4 h-4 text-red-500" />
              )}
              <span className="text-sm font-medium">
                Real-time Data: {isConnected ? 'Connected' : 'Disconnected'}
              </span>
              {isLoading && <RefreshCw className="w-4 h-4 animate-spin text-blue-500" />}
            </div>
            
            <div className="flex items-center gap-2">
              {lastUpdate && (
                <div className="flex items-center gap-1 text-xs text-muted-foreground">
                  <Clock className="w-3 h-3" />
                  <span>{lastUpdate.toLocaleTimeString()}</span>
                </div>
              )}
              <Button 
                size="sm" 
                variant="outline" 
                onClick={refreshData}
                className="h-6 px-2 text-xs"
              >
                <RefreshCw className="w-3 h-3" />
              </Button>
            </div>
          </div>
          
          {error && (
            <div className="text-xs text-red-600 bg-red-50 p-2 rounded border">
              Error: {error}
            </div>
          )}
          
          {realTimeData && (
            <div className="grid grid-cols-4 gap-2 text-xs">
              <div className="text-center">
                <div className="font-medium text-blue-600">{realTimeData.totalVehicles}</div>
                <div className="text-muted-foreground">Total Vehicles</div>
              </div>
              <div className="text-center">
                <div className="font-medium text-orange-600">{realTimeData.avgWaitTime.toFixed(1)}s</div>
                <div className="text-muted-foreground">Avg Wait</div>
              </div>
              <div className="text-center">
                <div className="font-medium text-green-600">{realTimeData.avgSpeed.toFixed(1)} km/h</div>
                <div className="text-muted-foreground">Avg Speed</div>
              </div>
              <div className="text-center">
                <div className="font-medium text-purple-600">{realTimeData.cycleTime}s</div>
                <div className="text-muted-foreground">Cycle Time</div>
              </div>
            </div>
          )}
        </div>
      )}
      <div className="flex items-center gap-3 mb-6">
        <div className="w-3 h-3 rounded-full bg-primary glow-primary"></div>
        <h2 className="text-xl font-semibold text-foreground">
          4-Way Intersection Control
        </h2>
        <div className={`px-3 py-1 rounded-full text-xs font-medium ${
          controlMode === "ai" ? "bg-primary/20 text-primary" :
          controlMode === "manual" ? "bg-warning/20 text-warning" :
          "bg-destructive/20 text-destructive"
        }`}>
          {controlMode.toUpperCase()} MODE
        </div>
      </div>

      {/* Intersection Grid */}
      <div className="grid grid-cols-3 gap-4 max-w-4xl mx-auto">
        {/* Top Row - North */}
        <div></div>
        <div className="space-y-4">
          <div className="flex items-center justify-center gap-2 text-primary font-medium">
            {getDirectionIcon("north")}
            <span>NORTH</span>
          </div>
          <div className="space-y-3">
            {getLanesByDirection("north").map(lane => (
              <LaneControl
                key={lane.id}
                lane={lane}
                onManualOverride={onManualOverride}
                disabled={controlMode === "emergency"}
                orientation="vertical"
              />
            ))}
          </div>
        </div>
        <div></div>

        {/* Middle Row - West & Center & East */}
        <div className="space-y-4">
          <div className="flex items-center justify-center gap-2 text-primary font-medium">
            {getDirectionIcon("west")}
            <span>WEST</span>
          </div>
          <div className="space-y-3">
            {getLanesByDirection("west").map(lane => (
              <LaneControl
                key={lane.id}
                lane={lane}
                onManualOverride={onManualOverride}
                disabled={controlMode === "emergency"}
                orientation="horizontal"
              />
            ))}
          </div>
        </div>

        {/* Center Intersection */}
        <div className="flex items-center justify-center">
          <div className="w-32 h-32 border-4 border-primary/30 rounded-lg flex items-center justify-center bg-muted/20 relative">
            <div className="text-center">
              <div className={`w-8 h-8 rounded-full mx-auto mb-2 ${
                isConnected ? 'bg-green-500/30 animate-pulse' : 'bg-primary/20'
              }`}></div>
              <span className="text-xs text-muted-foreground">{intersectionId}</span>
              {realTimeData && (
                <div className="text-xs font-mono text-primary mt-1">
                  {realTimeData.totalVehicles} vehicles
                </div>
              )}
            </div>
            
            {/* Live indicator */}
            {isConnected && (
              <Badge 
                variant="secondary" 
                className="absolute -top-2 -right-2 text-xs bg-green-500 text-white"
              >
                LIVE
              </Badge>
            )}
          </div>
        </div>

        <div className="space-y-4">
          <div className="flex items-center justify-center gap-2 text-primary font-medium">
            {getDirectionIcon("east")}
            <span>EAST</span>
          </div>
          <div className="space-y-3">
            {getLanesByDirection("east").map(lane => (
              <LaneControl
                key={lane.id}
                lane={lane}
                onManualOverride={onManualOverride}
                disabled={controlMode === "emergency"}
                orientation="horizontal"
              />
            ))}
          </div>
        </div>

        {/* Bottom Row - South */}
        <div></div>
        <div className="space-y-4">
          <div className="space-y-3">
            {getLanesByDirection("south").map(lane => (
              <LaneControl
                key={lane.id}
                lane={lane}
                onManualOverride={onManualOverride}
                disabled={controlMode === "emergency"}
                orientation="vertical"
              />
            ))}
          </div>
          <div className="flex items-center justify-center gap-2 text-primary font-medium">
            {getDirectionIcon("south")}
            <span>SOUTH</span>
          </div>
        </div>
        <div></div>
      </div>
    </div>
  );
};