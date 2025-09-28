import json
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
from dataclasses import dataclass, asdict

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("realtime_status_handler")

@dataclass
class DirectionSignalStatus:
    """Signal status for a specific direction"""
    signal_status: str  # "GREEN", "RED", "YELLOW"
    remaining_time: int  # seconds

@dataclass
class CurrentPhaseStatus:
    """Current phase information"""
    phase_id: int
    active_directions: List[str]
    remaining_time: int

@dataclass
class RealtimeStatus:
    """Minimal realtime status data for frontend sync"""
    current_phase: CurrentPhaseStatus
    directions: Dict[str, DirectionSignalStatus]

class RealtimeStatusHandler:
    """
    Handler for creating and managing realtime status blocks.
    This integrates with existing JSON structures without disruption.
    """
    
    def __init__(self):
        self.signal_phases = {
            0: {"active_directions": ["north", "south"], "duration": 45},
            1: {"active_directions": ["east", "west"], "duration": 45},
            2: {"active_directions": ["north"], "duration": 30},  # Left turn phase
            3: {"active_directions": ["east"], "duration": 30}   # Left turn phase
        }
        self.current_phase_id = 0
        self.phase_start_time = datetime.now()
    
    def extract_realtime_status_from_full_data(self, full_traffic_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract minimal realtime status from existing full traffic data.
        
        Args:
            full_traffic_data: Complete traffic data JSON
            
        Returns:
            Minimal realtime status dictionary
        """
        try:
            # Extract current phase information
            current_phase = full_traffic_data.get("current_phase", {})
            phase_id = current_phase.get("phase_id", 0)
            active_directions = current_phase.get("active_directions", [])
            phase_remaining_time = current_phase.get("remaining_time", 30)
            
            # Extract direction metrics to determine signal states
            direction_metrics = full_traffic_data.get("direction_metrics", {})
            
            # Create direction signal statuses
            directions = {}
            for direction in ["north", "south", "east", "west"]:
                if direction in active_directions:
                    # Active directions have GREEN signal
                    signal_status = "GREEN"
                    remaining_time = phase_remaining_time
                else:
                    # Inactive directions have RED signal
                    # Calculate remaining time until their next green phase
                    remaining_time = self._calculate_red_remaining_time(direction, phase_id, phase_remaining_time)
                    signal_status = "RED"
                
                directions[direction] = {
                    "signal_status": signal_status,
                    "remaining_time": remaining_time
                }
            
            # Create realtime status block
            realtime_status = {
                "current_phase": {
                    "phase_id": phase_id,
                    "active_directions": active_directions,
                    "remaining_time": phase_remaining_time
                },
                "directions": directions
            }
            
            return realtime_status
            
        except Exception as e:
            logger.error(f"Error extracting realtime status: {e}")
            return self._create_fallback_realtime_status()
    
    def _calculate_red_remaining_time(self, direction: str, current_phase_id: int, phase_remaining_time: int) -> int:
        """
        Calculate remaining time for a direction currently on RED signal.
        
        Args:
            direction: Direction name (north, south, east, west)
            current_phase_id: Current active phase ID
            phase_remaining_time: Remaining time in current phase
            
        Returns:
            Remaining time until this direction gets GREEN signal
        """
        try:
            # Find the next phase where this direction will be active
            total_remaining = phase_remaining_time
            next_phase_id = (current_phase_id + 1) % len(self.signal_phases)
            
            while next_phase_id != current_phase_id:
                phase_info = self.signal_phases[next_phase_id]
                if direction in phase_info["active_directions"]:
                    # Found the next phase where this direction is active
                    break
                else:
                    # Add duration of this phase to remaining time
                    total_remaining += phase_info["duration"]
                    next_phase_id = (next_phase_id + 1) % len(self.signal_phases)
            
            return total_remaining
            
        except Exception as e:
            logger.error(f"Error calculating red remaining time: {e}")
            return 60  # Default fallback
    
    def _create_fallback_realtime_status(self) -> Dict[str, Any]:
        """
        Create a fallback realtime status when extraction fails.
        
        Returns:
            Default realtime status dictionary
        """
        return {
            "current_phase": {
                "phase_id": 0,
                "active_directions": ["north", "south"],
                "remaining_time": 30
            },
            "directions": {
                "north": {"signal_status": "GREEN", "remaining_time": 30},
                "south": {"signal_status": "GREEN", "remaining_time": 30},
                "east": {"signal_status": "RED", "remaining_time": 75},
                "west": {"signal_status": "RED", "remaining_time": 75}
            }
        }
    
    def add_realtime_status_to_full_data(self, full_traffic_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Add realtime status block to existing full traffic data without modifying other fields.
        
        Args:
            full_traffic_data: Complete traffic data JSON
            
        Returns:
            Enhanced traffic data with realtime_status block
        """
        try:
            # Create a copy to avoid modifying the original
            enhanced_data = full_traffic_data.copy()
            
            # Extract and add realtime status
            realtime_status = self.extract_realtime_status_from_full_data(full_traffic_data)
            enhanced_data["realtime_status"] = realtime_status
            
            return enhanced_data
            
        except Exception as e:
            logger.error(f"Error adding realtime status to full data: {e}")
            # Return original data if enhancement fails
            return full_traffic_data
    
    def create_standalone_realtime_status(self, intersection_id: str, simulation_data: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Create a standalone realtime status message for WebSocket/Redis publishing.
        
        Args:
            intersection_id: The intersection identifier
            simulation_data: Optional simulation data to base status on
            
        Returns:
            Standalone realtime status message
        """
        try:
            if simulation_data:
                realtime_status = self.extract_realtime_status_from_full_data(simulation_data)
            else:
                realtime_status = self._create_fallback_realtime_status()
            
            return {
                "intersection_id": intersection_id,
                "realtime_status": realtime_status,
                "timestamp": datetime.utcnow().isoformat(),
                "message_type": "realtime_update"
            }
            
        except Exception as e:
            logger.error(f"Error creating standalone realtime status: {e}")
            return {
                "intersection_id": intersection_id,
                "realtime_status": self._create_fallback_realtime_status(),
                "timestamp": datetime.utcnow().isoformat(),
                "message_type": "realtime_update",
                "error": str(e)
            }
    
    def validate_realtime_status(self, realtime_status: Dict[str, Any]) -> bool:
        """
        Validate the structure of a realtime status object.
        
        Args:
            realtime_status: Realtime status dictionary to validate
            
        Returns:
            True if valid, False otherwise
        """
        try:
            # Check required top-level keys
            required_keys = ["current_phase", "directions"]
            if not all(key in realtime_status for key in required_keys):
                return False
            
            # Check current_phase structure
            current_phase = realtime_status["current_phase"]
            phase_keys = ["phase_id", "active_directions", "remaining_time"]
            if not all(key in current_phase for key in phase_keys):
                return False
            
            # Check directions structure
            directions = realtime_status["directions"]
            required_directions = ["north", "south", "east", "west"]
            
            for direction in required_directions:
                if direction not in directions:
                    return False
                
                direction_data = directions[direction]
                direction_keys = ["signal_status", "remaining_time"]
                if not all(key in direction_data for key in direction_keys):
                    return False
                
                # Validate signal status values
                valid_statuses = ["GREEN", "RED", "YELLOW"]
                if direction_data["signal_status"] not in valid_statuses:
                    return False
            
            return True
            
        except Exception as e:
            logger.error(f"Error validating realtime status: {e}")
            return False
    
    def get_signal_timing_intervals(self) -> Dict[str, Any]:
        """
        Get the configured signal timing intervals for dynamic updates.
        
        Returns:
            Dictionary with timing configuration
        """
        return {
            "phases": self.signal_phases,
            "cycle_time": sum(phase["duration"] for phase in self.signal_phases.values()),
            "update_frequency": 1,  # seconds
            "yellow_duration": 3   # seconds for yellow signal
        }

# Global instance of the realtime status handler
realtime_status_handler = RealtimeStatusHandler()
