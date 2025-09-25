import { useState, useEffect } from "react";
import { LaneData, TrafficLightState } from "./TrafficDashboard";
import { Button } from "@/components/ui/button";
import { Progress } from "@/components/ui/progress";
import { Car, ArrowLeft, ArrowRight, ArrowUp, MoveUp } from "lucide-react";

interface LaneControlProps {
  lane: LaneData;
  onManualOverride: (laneId: string, newLight: TrafficLightState) => void;
  disabled?: boolean;
  orientation: "horizontal" | "vertical";
}

export const LaneControl = ({ lane, onManualOverride, disabled = false, orientation }: LaneControlProps) => {
  const [isExpanded, setIsExpanded] = useState(false);
  const [displayTime, setDisplayTime] = useState(lane.timeRemaining);

  // Update display time when lane time changes
  useEffect(() => {
    setDisplayTime(lane.timeRemaining);
  }, [lane.timeRemaining]);

  // Countdown effect for smoother timer display
  useEffect(() => {
    if (displayTime > 0) {
      const timer = setTimeout(() => {
        setDisplayTime(prev => Math.max(0, prev - 1));
      }, 1000);
      
      return () => clearTimeout(timer);
    }
  }, [displayTime]);

  const getLaneIcon = () => {
    switch (lane.type) {
      case "left": return <ArrowLeft className="w-4 h-4" />;
      case "right": return <ArrowRight className="w-4 h-4" />;
      case "straight": return <ArrowUp className="w-4 h-4" />;
      default: return <MoveUp className="w-4 h-4" />;
    }
  };

  const getProgressColor = () => {
    switch (lane.currentLight) {
      case "green": return "progress-green";
      case "yellow": return "progress-yellow";
      case "red": return "progress-red";
    }
  };

  const progressValue = ((lane.maxTime - displayTime) / lane.maxTime) * 100;

  return (
    <div 
      className={`control-card p-4 transition-all duration-300 cursor-pointer ${
        isExpanded ? "scale-105" : ""
      } ${disabled ? "opacity-50" : ""}`}
      onClick={() => !disabled && setIsExpanded(!isExpanded)}
    >
      {/* Lane Header */}
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center gap-2">
          {getLaneIcon()}
          <span className="text-sm font-medium text-foreground">
            {lane.type.toUpperCase()}
          </span>
        </div>
        
        {/* Traffic Light */}
        <div className="flex items-center gap-1">
          <div className={`w-3 h-3 rounded-full border ${
            lane.currentLight === "red" 
              ? "bg-red-500 border-red-600 shadow-lg shadow-red-500/50 animate-pulse" 
              : "bg-gray-300 border-gray-400"
          }`}></div>
          <div className={`w-3 h-3 rounded-full border ${
            lane.currentLight === "yellow" 
              ? "bg-yellow-500 border-yellow-600 shadow-lg shadow-yellow-500/50 animate-pulse" 
              : "bg-gray-300 border-gray-400"
          }`}></div>
          <div className={`w-3 h-3 rounded-full border ${
            lane.currentLight === "green" 
              ? "bg-green-500 border-green-600 shadow-lg shadow-green-500/50 animate-pulse" 
              : "bg-gray-300 border-gray-400"
          }`}></div>
        </div>
      </div>

      {/* Vehicle Count */}
      <div className="flex items-center gap-2 mb-3">
        <Car className="w-4 h-4 text-muted-foreground" />
        <span className="text-sm text-muted-foreground">×{lane.vehicleCount}</span>
      </div>

      {/* Timer & Progress */}
      <div className="space-y-2">
        <div className="flex items-center justify-between">
          <span className="text-xs text-muted-foreground">Time Remaining</span>
          <span className={`text-sm font-mono font-bold ${
            displayTime <= 10 ? 'text-red-500 animate-pulse' : 
            displayTime <= 20 ? 'text-yellow-500' : 'text-foreground'
          }`}>{displayTime}s</span>
        </div>
        
        <Progress 
          value={progressValue}
          className="h-2"
        />
      </div>

      {/* Manual Controls - Show when expanded and not disabled */}
      {isExpanded && !disabled && (
        <div className="mt-4 pt-3 border-t border-border">
          <div className="text-xs text-muted-foreground mb-2">Manual Override</div>
          <div className="flex gap-1">
            <Button
              size="sm"
              variant={lane.currentLight === "red" ? "destructive" : "outline"}
              className="flex-1 h-8 text-xs bg-red-600"
              onClick={(e) => {
                e.stopPropagation();
                onManualOverride(lane.id, "red");
              }}
            >
              RED
            </Button>
            <Button
              size="sm"
              variant={lane.currentLight === "yellow" ? "default" : "outline"}
              className="flex-1 h-8 text-xs bg-warning hover:bg-warning/80"
              onClick={(e) => {
                e.stopPropagation();
                onManualOverride(lane.id, "yellow");
              }}
            >
              YLW
            </Button>
            <Button
              size="sm"
              variant={lane.currentLight === "green" ? "default" : "outline"}
              className="flex-1 h-8 text-xs bg-success hover:bg-success/80"
              onClick={(e) => {
                e.stopPropagation();
                onManualOverride(lane.id, "green");
              }}
            >
              GRN
            </Button>
          </div>
        </div>
      )}
    </div>
  );
};