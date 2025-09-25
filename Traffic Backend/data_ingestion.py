# ingestion.py - Data ingestion service for simulation JSON data
from datetime import datetime
from typing import Dict, List, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import text
import logging
import json
from pydantic import BaseModel, Field, validator
from models import (
    Simulation, SignalState, TrafficData, PerformanceMetric, 
    EmergencyEvent, Signal, Intersection
)
from database import get_db_context

# Updated Pydantic models for JSON validation to match new data structure
class VehicleCountsModel(BaseModel):
    car: int = 0
    bus: int = 0
    truck: int = 0
    bike: int = 0
    rickshaw: int = 0

class CurrentPhaseModel(BaseModel):
    phase_id: int
    active_directions: List[str]
    status: str  # "GREEN", "RED", "YELLOW"
    remaining_time: int

class DirectionMetricsModel(BaseModel):
    vehicle_counts: VehicleCountsModel
    queue_length: int
    vehicles_crossed: int
    avg_wait_time: float

class OverallMetricsModel(BaseModel):
    total_vehicles_passed: int
    avg_wait_time_all_sides: float
    throughput: float
    avg_speed: float
    cycle_time: int


# Unified model that supports both new and legacy formats
class SimulationDataModel(BaseModel):
    simulation_id: str
    timestamp: str
    intersection_id: Optional[str] = "INT_001"  # Default intersection
    
    # New format fields (your JSON structure) - all required
    current_phase: CurrentPhaseModel
    direction_metrics: Dict[str, DirectionMetricsModel]
    overall_metrics: OverallMetricsModel
    
    @validator('timestamp')
    def validate_timestamp(cls, v):
        try:
            datetime.fromisoformat(v.replace('Z', '+00:00'))
            return v
        except ValueError:
            raise ValueError('Invalid timestamp format')
    
    @validator('direction_metrics')
    def validate_direction_metrics(cls, v):
        """Validate that direction_metrics contains valid directions"""
        if not v:
            raise ValueError('direction_metrics is required and cannot be empty')
        
        valid_directions = {'north', 'south', 'east', 'west'}
        for direction in v.keys():
            if direction not in valid_directions:
                raise ValueError(f'Invalid direction: {direction}. Must be one of {valid_directions}')
        
        return v
    
    def get_total_vehicle_counts(self) -> Dict[str, int]:
        """Calculate total vehicle counts across all directions"""
        total_counts = {}
        for direction_data in self.direction_metrics.values():
            for vehicle_type, count in direction_data.vehicle_counts.dict().items():
                total_counts[vehicle_type] = total_counts.get(vehicle_type, 0) + count
        return total_counts

class DataIngestionService:
    """
    Service for ingesting simulation JSON data into the database.
    Optimized for high-frequency inserts with batch processing.
    """
    
    def __init__(self):
        self.logger = logging.getLogger("ingestion")
        # Removed signal_cache for real-time performance
        # Each lookup ensures fresh data from database
        self.emergency_coefficients = {
            'car': 0.8,      # Fuel savings coefficient per vehicle type
            'bus': 2.5,
            'truck': 3.2,
            'bike': 0.1,
            'rickshaw': 0.3
        }
        
    def _get_or_create_signal(self, db: Session, intersection_id: str, direction: str) -> Signal:
        """
        Get or create a signal for the given intersection and direction.
        No caching for real-time data freshness.
        """
        # Check if signal exists
        signal = db.query(Signal).filter(
            Signal.intersection_id == intersection_id,
            Signal.direction == direction
        ).first()
        
        if not signal:
            # Create new signal
            signal = Signal(
                intersection_id=intersection_id,
                direction=direction,
                lane_type='straight'
            )
            db.add(signal)
            db.flush()  # Get the ID without committing
        
        return signal
    
    def _ensure_simulation_exists(self, db: Session, simulation_id: str, mode: str = "ai") -> Simulation:
        """
        Ensure simulation record exists, create if not found.
        """
        simulation = db.query(Simulation).filter(
            Simulation.simulation_id == simulation_id
        ).first()
        
        if not simulation:
            simulation = Simulation(
                simulation_id=simulation_id,
                start_time=datetime.utcnow(),
                mode=mode,
                status='running'
            )
            db.add(simulation)
            db.flush()
        
        return simulation
    
    def _calculate_fuel_savings(self, vehicle_counts: Dict[str, int], avg_wait_time: float) -> float:
        """
        Calculate estimated fuel savings based on vehicle types and wait time reduction.
        """
        base_wait_time = 30.0  # Baseline wait time in seconds
        time_saved = max(0, base_wait_time - avg_wait_time)
        
        fuel_saved = 0.0
        for vehicle_type, count in vehicle_counts.items():
            coefficient = self.emergency_coefficients.get(vehicle_type, 0.5)
            fuel_saved += count * coefficient * (time_saved / 60.0) * 0.1  # L per minute saved
        
        return fuel_saved
    
    def _calculate_co2_savings(self, fuel_saved: float) -> float:
        """
        Calculate CO2 savings based on fuel savings.
        Approximate: 1 liter of fuel = 2.3 kg CO2
        """
        return fuel_saved * 2.3
    
    async def ingest_simulation_data(self, json_data: str) -> Dict[str, Any]:
        """
        Ingest simulation JSON data into the database.
        Returns ingestion statistics.
        """
        try:
            # Parse and validate JSON
            data = json.loads(json_data) if isinstance(json_data, str) else json_data
            
            # Use new format model
            simulation_data = SimulationDataModel(**data)
            
            timestamp = datetime.fromisoformat(simulation_data.timestamp.replace('Z', '+00:00'))
            
            with get_db_context() as db:
                # Ensure simulation exists
                simulation = self._ensure_simulation_exists(
                    db, simulation_data.simulation_id
                )
                
                # Ensure intersection exists
                intersection_id = simulation_data.intersection_id
                intersection = db.query(Intersection).filter(
                    Intersection.intersection_id == intersection_id
                ).first()
                
                if not intersection:
                    intersection = Intersection(
                        intersection_id=intersection_id,
                        location=f"Auto-created intersection {intersection_id}",
                        lanes=4
                    )
                    db.add(intersection)
                    db.flush()
                
                # Batch insert signal states and traffic data
                signal_states = []
                traffic_data_records = []
                
                # Handle new format
                for direction, direction_data in simulation_data.direction_metrics.items():
                    signal = self._get_or_create_signal(
                        db, intersection_id, direction
                    )
                    
                    # Determine signal status based on current phase
                    signal_status = "GREEN" if direction in simulation_data.current_phase.active_directions else "RED"
                    
                    # Create signal state record
                    signal_state = SignalState(
                        simulation_id=simulation_data.simulation_id,
                        signal_id=signal.signal_id,
                        timestamp=timestamp,
                        status=signal_status,
                        timer_remaining=simulation_data.current_phase.remaining_time,
                        green_time_allocated=simulation_data.overall_metrics.cycle_time // 4  # Assume equal distribution
                    )
                    signal_states.append(signal_state)
                    
                    # Create traffic data record
                    traffic_record = TrafficData(
                        simulation_id=simulation_data.simulation_id,
                        signal_id=signal.signal_id,
                        timestamp=timestamp,
                        vehicle_counts=direction_data.vehicle_counts.dict(),
                        emergency_vehicle_present=False,  # Not provided in new format
                        vehicles_crossed=direction_data.vehicles_crossed,
                        avg_wait_time=direction_data.avg_wait_time,
                        queue_length=direction_data.queue_length
                    )
                    traffic_data_records.append(traffic_record)
                
                # Batch insert signal states and traffic data
                db.add_all(signal_states)
                db.add_all(traffic_data_records)
                
                # Calculate enhanced fuel and CO2 savings using new format
                total_vehicle_counts = simulation_data.get_total_vehicle_counts()
                
                enhanced_fuel_saved = self._calculate_fuel_savings(
                    total_vehicle_counts, simulation_data.overall_metrics.avg_wait_time_all_sides
                )
                enhanced_co2_saved = self._calculate_co2_savings(enhanced_fuel_saved)
                
                # Create performance metrics record
                performance_metric = PerformanceMetric(
                    simulation_id=simulation_data.simulation_id,
                    intersection_id=intersection_id,
                    timestamp=timestamp,
                    total_vehicles_passed=simulation_data.overall_metrics.total_vehicles_passed,
                    avg_wait_time_all_sides=simulation_data.overall_metrics.avg_wait_time_all_sides,
                    throughput=simulation_data.overall_metrics.throughput,
                    avg_speed=simulation_data.overall_metrics.avg_speed,
                    fuel_saved=enhanced_fuel_saved,
                    co2_saved=enhanced_co2_saved,
                    emergency_overrides=0,  # Not provided in new format
                    cycle_time=simulation_data.overall_metrics.cycle_time
                )
                db.add(performance_metric)
                
                # No emergency events in new format
                emergency_count = 0
                
                db.commit()
                
                return {
                    "status": "success",
                    "simulation_id": simulation_data.simulation_id,
                    "timestamp": timestamp.isoformat(),
                    "records_inserted": {
                        "signal_states": len(signal_states),
                        "traffic_data": len(traffic_data_records),
                        "performance_metrics": 1,
                        "emergency_events": emergency_count
                    },
                    "processing_time_ms": 0  # Would be calculated in production
                }
        
        except Exception as e:
            self.logger.error(f"Error ingesting data: {str(e)}")
            return {
                "status": "error",
                "error": str(e),
                "simulation_id": getattr(simulation_data, 'simulation_id', 'unknown')
            }
    
    async def batch_ingest(self, json_data_list: List[str]) -> Dict[str, Any]:
        """
        Batch ingest multiple simulation data points for better performance.
        """
        results = []
        successful = 0
        failed = 0
        
        for json_data in json_data_list:
            result = await self.ingest_simulation_data(json_data)
            results.append(result)
            
            if result["status"] == "success":
                successful += 1
            else:
                failed += 1
        
        return {
            "batch_status": "completed",
            "total_processed": len(json_data_list),
            "successful": successful,
            "failed": failed,
            "results": results
        }
    
    def clear_cache(self):
        """No cache to clear - using real-time database lookups."""
        self.logger.info("No cache to clear - using real-time lookups")

# Global ingestion service instance
ingestion_service = DataIngestionService()