#!/usr/bin/env python3
"""
Enhanced Real-Time Traffic Simulator with Redis Integration
Generates realistic traffic data and publishes it via Redis for WebSocket distribution
"""

import asyncio
import json
import time
import random
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict

# Import our services
from redis_service import redis_service
from realtime_status_handler import realtime_status_handler
from websocket_endpoints import publish_simulation_update

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("enhanced_simulation_service")

# Configuration
INTERSECTION_ID = "INT_001"
BASE_UPDATE_INTERVAL = 1  # Base interval in seconds
DYNAMIC_INTERVAL_RANGE = (0.5, 3.0)  # Dynamic interval range based on simulation state
SIMULATION_DURATION = 3600  # 1 hour simulation

@dataclass
class VehicleCounts:
    car: int = 0
    bus: int = 0
    truck: int = 0
    bike: int = 0
    rickshaw: int = 0

@dataclass
class DirectionData:
    vehicle_counts: VehicleCounts
    queue_length: int
    vehicles_crossed: int
    avg_wait_time: float
    emergency_vehicle_present: bool = False

@dataclass
class CurrentPhase:
    phase_id: int
    active_directions: List[str]
    status: str
    remaining_time: int

@dataclass
class OverallMetrics:
    total_vehicles_passed: int
    avg_wait_time_all_sides: float
    throughput: float
    avg_speed: float
    cycle_time: int

@dataclass
class EnvironmentalImpact:
    co2_saved: float
    fuel_saved: float
    noise_reduction: float

class EnhancedTrafficSimulator:
    """
    Enhanced traffic simulator that generates realistic data and publishes updates
    via Redis for real-time WebSocket distribution.
    """
    
    def __init__(self, intersection_id: str = INTERSECTION_ID):
        self.intersection_id = intersection_id
        self.simulation_id = f"SIM_{int(time.time())}"
        self.running = False
        
        # Traffic signal phases with dynamic timing
        self.signal_phases = {
            0: {"active_directions": ["north", "south"], "base_duration": 45, "min_duration": 30, "max_duration": 60},
            1: {"active_directions": ["east", "west"], "base_duration": 45, "min_duration": 30, "max_duration": 60},
            2: {"active_directions": ["north"], "base_duration": 25, "min_duration": 15, "max_duration": 35},  # Left turn
            3: {"active_directions": ["east"], "base_duration": 25, "min_duration": 15, "max_duration": 35}   # Left turn
        }
        
        # Current simulation state
        self.current_phase_id = 0
        self.phase_start_time = datetime.now()
        self.phase_duration = self.signal_phases[0]["base_duration"]
        
        # Traffic state for each direction
        self.traffic_state = {
            "north": {"queue_length": 5, "vehicle_count": 8, "avg_speed": 25.0, "wait_time": 15.0},
            "south": {"queue_length": 4, "vehicle_count": 6, "avg_speed": 28.0, "wait_time": 12.0},
            "east": {"queue_length": 7, "vehicle_count": 12, "avg_speed": 20.0, "wait_time": 25.0},
            "west": {"queue_length": 6, "vehicle_count": 10, "avg_speed": 22.0, "wait_time": 20.0}
        }
        
        # Simulation statistics
        self.total_vehicles_processed = 0
        self.emergency_events = 0
        self.manual_overrides = 0
        
    async def start_simulation(self):
        """Start the enhanced traffic simulation with Redis publishing."""
        logger.info(f"Starting enhanced traffic simulation for intersection {self.intersection_id}")
        
        # Connect to Redis
        if not await redis_service.connect():
            logger.error("Failed to connect to Redis. Simulation cannot start.")
            return
        
        self.running = True
        simulation_start = datetime.now()
        
        try:
            while self.running and (datetime.now() - simulation_start).total_seconds() < SIMULATION_DURATION:
                # Generate current traffic data
                traffic_data = await self.generate_traffic_data()
                
                # Add realtime status to the full data
                enhanced_data = realtime_status_handler.add_realtime_status_to_full_data(traffic_data)
                
                # Publish full data to main API endpoint (for existing polling clients)
                await self.publish_full_data(enhanced_data)
                
                # Publish minimal realtime update via WebSocket system
                await publish_simulation_update(self.intersection_id, enhanced_data)
                
                # Calculate dynamic update interval based on simulation state
                update_interval = self.calculate_dynamic_interval()
                
                # Update simulation state
                await self.update_simulation_state()
                
                # Log simulation progress
                if random.random() < 0.1:  # Log 10% of updates
                    logger.info(f"Simulation update: Phase {self.current_phase_id}, "
                              f"Active: {self.get_current_active_directions()}, "
                              f"Next update in {update_interval:.1f}s")
                
                # Wait for next update
                await asyncio.sleep(update_interval)
                
        except KeyboardInterrupt:
            logger.info("Simulation interrupted by user")
        except Exception as e:
            logger.error(f"Simulation error: {e}")
        finally:
            self.running = False
            await self.cleanup()
    
    def calculate_dynamic_interval(self) -> float:
        """
        Calculate dynamic update interval based on current simulation state.
        More frequent updates during phase transitions and emergency situations.
        
        Returns:
            Update interval in seconds
        """
        base_interval = BASE_UPDATE_INTERVAL
        
        # Get remaining time in current phase
        elapsed_time = (datetime.now() - self.phase_start_time).total_seconds()
        remaining_time = max(0, self.phase_duration - elapsed_time)
        
        # More frequent updates near phase transitions
        if remaining_time <= 5:
            return DYNAMIC_INTERVAL_RANGE[0]  # Fastest updates
        elif remaining_time <= 15:
            return base_interval * 0.7  # Faster updates
        
        # Check for emergency vehicles
        emergency_present = any(
            direction_data.get("emergency_vehicle_present", False) 
            for direction_data in self.traffic_state.values()
        )
        
        if emergency_present:
            return DYNAMIC_INTERVAL_RANGE[0]  # Fastest updates for emergencies
        
        # Check traffic congestion level
        total_queue_length = sum(
            direction_data.get("queue_length", 0) 
            for direction_data in self.traffic_state.values()
        )
        
        if total_queue_length > 25:  # High congestion
            return base_interval * 0.8
        elif total_queue_length < 10:  # Low congestion
            return DYNAMIC_INTERVAL_RANGE[1]  # Slower updates
        
        return base_interval  # Normal updates
    
    async def generate_traffic_data(self) -> Dict[str, Any]:
        """
        Generate comprehensive traffic data for the current simulation state.
        
        Returns:
            Complete traffic data dictionary
        """
        # Calculate current phase info
        elapsed_time = (datetime.now() - self.phase_start_time).total_seconds()
        remaining_time = max(0, int(self.phase_duration - elapsed_time))
        active_directions = self.signal_phases[self.current_phase_id]["active_directions"]
        
        # Generate direction metrics
        direction_metrics = {}
        total_vehicles_passed = 0
        total_wait_time = 0
        
        for direction in ["north", "south", "east", "west"]:
            direction_state = self.traffic_state[direction]
            
            # Generate vehicle type distribution
            total_vehicles = direction_state["vehicle_count"]
            vehicle_counts = self.generate_vehicle_distribution(total_vehicles)
            
            # Calculate vehicles crossed based on signal state
            if direction in active_directions:
                vehicles_crossed = random.randint(2, 8)  # More vehicles cross on green
                direction_state["queue_length"] = max(0, direction_state["queue_length"] - vehicles_crossed)
            else:
                vehicles_crossed = random.randint(0, 2)  # Few vehicles cross on red
                direction_state["queue_length"] += random.randint(0, 3)  # Queue builds up
            
            total_vehicles_passed += vehicles_crossed
            total_wait_time += direction_state["wait_time"]
            
            # Check for emergency vehicles (5% chance)
            emergency_present = random.random() < 0.05
            if emergency_present:
                self.emergency_events += 1
            
            # Calculate environmental impact
            environmental_impact = self.calculate_environmental_impact(
                vehicle_counts, vehicles_crossed, direction_state["wait_time"], direction in active_directions
            )
            
            direction_metrics[direction] = {
                "vehicle_counts": asdict(vehicle_counts),
                "queue_length": direction_state["queue_length"],
                "vehicles_crossed": vehicles_crossed,
                "avg_wait_time": round(direction_state["wait_time"], 1),
                "emergency_vehicle_present": emergency_present,
                "environmental_impact": environmental_impact
            }
        
        # Calculate overall metrics
        avg_wait_all_sides = total_wait_time / 4
        avg_speed = sum(state["avg_speed"] for state in self.traffic_state.values()) / 4
        
        # Create complete traffic data
        traffic_data = {
            "simulation_id": self.simulation_id,
            "timestamp": datetime.now().isoformat() + "Z",
            "intersection_id": self.intersection_id,
            "current_phase": {
                "phase_id": self.current_phase_id,
                "active_directions": active_directions,
                "status": "GREEN" if remaining_time > 3 else "YELLOW" if remaining_time > 0 else "RED",
                "remaining_time": remaining_time
            },
            "direction_metrics": direction_metrics,
            "overall_metrics": {
                "total_vehicles_passed": total_vehicles_passed,
                "avg_wait_time_all_sides": round(avg_wait_all_sides, 1),
                "throughput": round(total_vehicles_passed / 60, 2),  # vehicles per second
                "avg_speed": round(avg_speed, 1),
                "cycle_time": sum(phase["base_duration"] for phase in self.signal_phases.values())
            },
            "simulation_stats": {
                "total_vehicles_processed": self.total_vehicles_processed,
                "emergency_events": self.emergency_events,
                "manual_overrides": self.manual_overrides,
                "simulation_duration": int((datetime.now() - self.phase_start_time).total_seconds())
            }
        }
        
        self.total_vehicles_processed += total_vehicles_passed
        return traffic_data
    
    def generate_vehicle_distribution(self, total_vehicles: int) -> VehicleCounts:
        """
        Generate realistic vehicle type distribution.
        
        Args:
            total_vehicles: Total number of vehicles
            
        Returns:
            VehicleCounts object with distribution
        """
        if total_vehicles == 0:
            return VehicleCounts()
        
        # Realistic distribution percentages
        car_pct = 0.65
        bike_pct = 0.20
        rickshaw_pct = 0.10
        bus_pct = 0.03
        truck_pct = 0.02
        
        cars = int(total_vehicles * car_pct)
        bikes = int(total_vehicles * bike_pct)
        rickshaws = int(total_vehicles * rickshaw_pct)
        buses = int(total_vehicles * bus_pct)
        trucks = total_vehicles - cars - bikes - rickshaws - buses  # Remainder
        
        return VehicleCounts(
            car=max(0, cars),
            bike=max(0, bikes),
            rickshaw=max(0, rickshaws),
            bus=max(0, buses),
            truck=max(0, trucks)
        )
    
    def calculate_environmental_impact(self, vehicle_counts: VehicleCounts, vehicles_crossed: int, 
                                     wait_time: float, is_green_phase: bool) -> Dict[str, float]:
        """
        Calculate environmental impact based on vehicle types and traffic flow.
        
        Args:
            vehicle_counts: Vehicle type distribution
            vehicles_crossed: Number of vehicles that crossed
            wait_time: Average wait time
            is_green_phase: Whether this direction has green signal
            
        Returns:
            Environmental impact metrics
        """
        # Emission factors (kg CO2 per hour per vehicle type)
        emission_factors = {"car": 2.3, "bus": 8.5, "truck": 12.0, "bike": 0.0, "rickshaw": 1.2}
        
        # Fuel consumption factors (liters per hour per vehicle type)
        fuel_factors = {"car": 1.0, "bus": 3.5, "truck": 5.0, "bike": 0.0, "rickshaw": 0.5}
        
        total_co2_saved = 0.0
        total_fuel_saved = 0.0
        
        if is_green_phase and vehicles_crossed > 0:
            # Calculate savings from reduced idling
            for vehicle_type, count in asdict(vehicle_counts).items():
                if count > 0:
                    # Assume AI system reduces wait time by 30% compared to fixed timing
                    time_saved_hours = (wait_time * 0.3) / 3600  # Convert seconds to hours
                    co2_saved = count * emission_factors.get(vehicle_type, 0) * time_saved_hours
                    fuel_saved = count * fuel_factors.get(vehicle_type, 0) * time_saved_hours
                    
                    total_co2_saved += co2_saved
                    total_fuel_saved += fuel_saved
        
        return {
            "co2_saved": round(total_co2_saved, 3),
            "fuel_saved": round(total_fuel_saved, 3),
            "noise_reduction": round(total_co2_saved * 0.1, 2)  # Approximate noise reduction
        }
    
    async def update_simulation_state(self):
        """Update the simulation state including phase transitions and traffic dynamics."""
        # Check if current phase should transition
        elapsed_time = (datetime.now() - self.phase_start_time).total_seconds()
        
        if elapsed_time >= self.phase_duration:
            # Transition to next phase
            self.current_phase_id = (self.current_phase_id + 1) % len(self.signal_phases)
            self.phase_start_time = datetime.now()
            
            # Calculate adaptive phase duration based on traffic conditions
            self.phase_duration = self.calculate_adaptive_phase_duration()
            
            logger.info(f"Phase transition: Now in phase {self.current_phase_id}, "
                       f"Active directions: {self.get_current_active_directions()}, "
                       f"Duration: {self.phase_duration}s")
        
        # Update traffic state for each direction
        for direction, state in self.traffic_state.items():
            # Simulate traffic arrival
            if random.random() < 0.7:  # 70% chance of new vehicles
                state["vehicle_count"] += random.randint(0, 3)
            
            # Update speeds based on congestion
            if state["queue_length"] > 10:
                state["avg_speed"] = max(5, state["avg_speed"] - random.uniform(0, 2))
            else:
                state["avg_speed"] = min(45, state["avg_speed"] + random.uniform(0, 1))
            
            # Update wait times
            if direction in self.get_current_active_directions():
                state["wait_time"] = max(5, state["wait_time"] - random.uniform(1, 3))
            else:
                state["wait_time"] += random.uniform(0.5, 2)
    
    def calculate_adaptive_phase_duration(self) -> int:
        """
        Calculate adaptive phase duration based on current traffic conditions.
        
        Returns:
            Phase duration in seconds
        """
        phase_config = self.signal_phases[self.current_phase_id]
        base_duration = phase_config["base_duration"]
        min_duration = phase_config["min_duration"]
        max_duration = phase_config["max_duration"]
        
        # Get traffic load for active directions
        active_directions = phase_config["active_directions"]
        total_queue_length = sum(
            self.traffic_state[direction]["queue_length"] 
            for direction in active_directions
        )
        
        # Adjust duration based on queue length
        if total_queue_length > 15:  # High congestion
            duration = min(max_duration, base_duration + 15)
        elif total_queue_length < 5:  # Low congestion
            duration = max(min_duration, base_duration - 10)
        else:
            duration = base_duration
        
        return duration
    
    def get_current_active_directions(self) -> List[str]:
        """Get currently active directions for the current phase."""
        return self.signal_phases[self.current_phase_id]["active_directions"]
    
    async def publish_full_data(self, traffic_data: Dict[str, Any]):
        """
        Publish full traffic data to Redis for existing API consumers.
        
        Args:
            traffic_data: Complete traffic data
        """
        try:
            # Publish to a general channel for full data consumers
            await redis_service.publish(f"traffic_full_data:{self.intersection_id}", traffic_data)
        except Exception as e:
            logger.error(f"Error publishing full data: {e}")
    
    async def handle_manual_override(self, override_data: Dict[str, Any]):
        """
        Handle manual signal override from WebSocket clients.
        
        Args:
            override_data: Override parameters
        """
        try:
            direction = override_data.get("direction")
            signal_state = override_data.get("signal_state")
            duration = override_data.get("duration", 30)
            
            if direction and signal_state:
                # Apply the override
                if signal_state == "GREEN":
                    # Force this direction to be active
                    self.signal_phases[self.current_phase_id]["active_directions"] = [direction]
                    self.phase_duration = duration
                    self.phase_start_time = datetime.now()
                
                self.manual_overrides += 1
                logger.info(f"Manual override applied: {direction} -> {signal_state} for {duration}s")
                
        except Exception as e:
            logger.error(f"Error handling manual override: {e}")
    
    async def cleanup(self):
        """Clean up resources when simulation ends."""
        logger.info(f"Simulation ended. Total vehicles processed: {self.total_vehicles_processed}")
        logger.info(f"Emergency events: {self.emergency_events}, Manual overrides: {self.manual_overrides}")
        
        # Disconnect from Redis
        await redis_service.disconnect()
    
    def stop_simulation(self):
        """Stop the simulation gracefully."""
        self.running = False
        logger.info("Simulation stop requested")

# Main execution
async def main():
    """Main function to run the enhanced simulation."""
    simulator = EnhancedTrafficSimulator()
    
    try:
        await simulator.start_simulation()
    except KeyboardInterrupt:
        logger.info("Simulation interrupted")
        simulator.stop_simulation()

if __name__ == "__main__":
    asyncio.run(main())
