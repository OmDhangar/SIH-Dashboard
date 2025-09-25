#!/usr/bin/env python3
"""
Real-Time Traffic Simulator for Frontend Testing
Generates realistic traffic data and sends it to the backend API
"""

import asyncio
import json
import time
import random
import requests
from datetime import datetime, timedelta
from typing import Dict, List, Any
import threading
from dataclasses import dataclass, asdict

# Configuration
BACKEND_URL = "http://localhost:8000"
INTERSECTION_ID = "INT_001"
UPDATE_INTERVAL = 3  # seconds
SIMULATION_DURATION = 300  # 5 minutes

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
class SimulationData:
    simulation_id: str
    timestamp: str
    intersection_id: str
    current_phase: CurrentPhase
    direction_metrics: Dict[str, DirectionData]
    overall_metrics: OverallMetrics

class RealisticTrafficSimulator:
    """
    Advanced traffic simulator that generates realistic traffic patterns
    """
    
    def __init__(self):
        self.current_cycle = 0
        self.phase_timer = 0
        self.current_phase_id = 0
        self.simulation_start = datetime.now()
        
        # Traffic signal phases (realistic 4-phase cycle)
        self.signal_phases = [
            {"id": 0, "directions": ["north", "south"], "duration": 45},
            {"id": 1, "directions": ["east", "west"], "duration": 40}, 
            {"id": 2, "directions": ["north"], "duration": 20},  # Left turn
            {"id": 3, "directions": ["east"], "duration": 15}   # Left turn
        ]
        
        # Base traffic patterns (vehicles per minute)
        self.base_traffic_rates = {
            "north": {"peak": 25, "normal": 15, "low": 8},
            "south": {"peak": 22, "normal": 12, "low": 6},
            "east": {"peak": 30, "normal": 18, "low": 10},
            "west": {"peak": 28, "normal": 16, "low": 9}
        }
        
        # Current state
        self.direction_states = {
            "north": {"vehicles": 12, "queue": 5, "wait_time": 25.0, "crossed": 0},
            "south": {"vehicles": 10, "queue": 4, "wait_time": 22.0, "crossed": 0},
            "east": {"vehicles": 15, "queue": 7, "wait_time": 30.0, "crossed": 0},
            "west": {"vehicles": 13, "queue": 6, "wait_time": 28.0, "crossed": 0}
        }
        
        self.total_vehicles_passed = 0
        self.fuel_saved_total = 0.0
        self.co2_saved_total = 0.0

    def get_traffic_intensity(self) -> str:
        """Determine traffic intensity based on time of day"""
        current_hour = datetime.now().hour
        
        if 7 <= current_hour <= 9 or 17 <= current_hour <= 19:
            return "peak"
        elif 10 <= current_hour <= 16 or 20 <= current_hour <= 22:
            return "normal"
        else:
            return "low"

    def update_signal_phase(self):
        """Update current signal phase based on timing"""
        current_phase = self.signal_phases[self.current_phase_id]
        
        if self.phase_timer >= current_phase["duration"]:
            # Move to next phase
            self.current_phase_id = (self.current_phase_id + 1) % len(self.signal_phases)
            self.phase_timer = 0
            print(f"🚦 Phase changed to {self.current_phase_id}: {self.signal_phases[self.current_phase_id]['directions']}")
        
        self.phase_timer += UPDATE_INTERVAL

    def simulate_traffic_flow(self):
        """Simulate realistic traffic flow for each direction"""
        intensity = self.get_traffic_intensity()
        current_phase = self.signal_phases[self.current_phase_id]
        active_directions = current_phase["directions"]
        
        for direction in ["north", "south", "east", "west"]:
            state = self.direction_states[direction]
            base_rate = self.base_traffic_rates[direction][intensity]
            
            # Add some randomness to arrival rate
            arrival_rate = base_rate + random.randint(-3, 5)
            new_vehicles = max(0, random.poisson(arrival_rate * UPDATE_INTERVAL / 60))
            
            if direction in active_directions:
                # Green light - vehicles can pass
                vehicles_passing = min(state["vehicles"], random.randint(3, 8))
                state["vehicles"] = max(0, state["vehicles"] - vehicles_passing + new_vehicles)
                state["queue"] = max(0, state["queue"] - random.randint(1, 3))
                state["wait_time"] = max(5.0, state["wait_time"] - random.uniform(2, 5))
                state["crossed"] += vehicles_passing
                self.total_vehicles_passed += vehicles_passing
            else:
                # Red light - vehicles accumulate
                state["vehicles"] += new_vehicles
                state["queue"] += random.randint(0, 2)
                state["wait_time"] += random.uniform(1, 3)
                
            # Keep realistic bounds
            state["vehicles"] = min(state["vehicles"], 50)
            state["queue"] = min(state["queue"], 20)
            state["wait_time"] = min(state["wait_time"], 120.0)

    def generate_vehicle_counts(self, direction: str) -> VehicleCounts:
        """Generate realistic vehicle type distribution"""
        total_vehicles = self.direction_states[direction]["vehicles"]
        
        # Realistic distribution
        cars = int(total_vehicles * random.uniform(0.7, 0.85))
        bikes = int(total_vehicles * random.uniform(0.1, 0.2))
        buses = int(total_vehicles * random.uniform(0.02, 0.08))
        trucks = int(total_vehicles * random.uniform(0.01, 0.05))
        rickshaws = max(0, total_vehicles - cars - bikes - buses - trucks)
        
        return VehicleCounts(
            car=cars,
            bus=buses,
            truck=trucks,
            bike=bikes,
            rickshaw=rickshaws
        )

    def calculate_metrics(self) -> OverallMetrics:
        """Calculate overall intersection metrics"""
        total_vehicles = sum(state["vehicles"] for state in self.direction_states.values())
        avg_wait = sum(state["wait_time"] for state in self.direction_states.values()) / 4
        
        # Calculate throughput (vehicles per minute)
        elapsed_minutes = max(1, (datetime.now() - self.simulation_start).total_seconds() / 60)
        throughput = self.total_vehicles_passed / elapsed_minutes
        
        # Calculate average speed (km/h) - simulated based on wait times
        avg_speed = max(15, 45 - (avg_wait * 0.5))
        
        # Calculate cycle time
        total_cycle_time = sum(phase["duration"] for phase in self.signal_phases)
        
        return OverallMetrics(
            total_vehicles_passed=self.total_vehicles_passed,
            avg_wait_time_all_sides=round(avg_wait, 1),
            throughput=round(throughput, 2),
            avg_speed=round(avg_speed, 1),
            cycle_time=total_cycle_time
        )

    def generate_simulation_data(self) -> SimulationData:
        """Generate complete simulation data packet"""
        self.update_signal_phase()
        self.simulate_traffic_flow()
        
        current_phase = self.signal_phases[self.current_phase_id]
        
        # Create current phase data
        phase_data = CurrentPhase(
            phase_id=self.current_phase_id,
            active_directions=current_phase["directions"],
            status="GREEN",
            remaining_time=current_phase["duration"] - self.phase_timer
        )
        
        # Create direction metrics
        direction_metrics = {}
        for direction in ["north", "south", "east", "west"]:
            state = self.direction_states[direction]
            direction_metrics[direction] = DirectionData(
                vehicle_counts=self.generate_vehicle_counts(direction),
                queue_length=state["queue"],
                vehicles_crossed=state["crossed"],
                avg_wait_time=round(state["wait_time"], 1)
            )
        
        # Generate simulation data
        simulation_data = SimulationData(
            simulation_id=f"SIM_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            timestamp=datetime.now().isoformat() + "Z",
            intersection_id=INTERSECTION_ID,
            current_phase=phase_data,
            direction_metrics=direction_metrics,
            overall_metrics=self.calculate_metrics()
        )
        
        return simulation_data

    def send_to_backend(self, simulation_data: SimulationData) -> bool:
        """Send simulation data to backend API"""
        try:
            # Convert dataclass to dict
            data_dict = asdict(simulation_data)
            
            # Send to ingestion endpoint
            response = requests.post(
                f"{BACKEND_URL}/api/v1/ingest/simulation",
                json={"data": data_dict},
                timeout=5
            )
            
            if response.status_code == 200:
                return True
            else:
                print(f"❌ Backend error: {response.status_code} - {response.text}")
                return False
                
        except requests.exceptions.RequestException as e:
            print(f"❌ Connection error: {e}")
            return False

    def display_status(self, simulation_data: SimulationData):
        """Display current simulation status"""
        current_phase = simulation_data.current_phase
        metrics = simulation_data.overall_metrics
        
        print(f"\n🔄 Cycle {self.current_cycle} - {datetime.now().strftime('%H:%M:%S')}")
        print(f"🚦 Phase {current_phase.phase_id}: {', '.join(current_phase.active_directions)} - {current_phase.remaining_time}s remaining")
        print(f"📊 Total Vehicles: {sum(data.vehicle_counts.car + data.vehicle_counts.bus + data.vehicle_counts.truck + data.vehicle_counts.bike + data.vehicle_counts.rickshaw for data in simulation_data.direction_metrics.values())}")
        print(f"⏱️  Avg Wait: {metrics.avg_wait_time_all_sides}s | Speed: {metrics.avg_speed} km/h | Throughput: {metrics.throughput} v/min")
        
        # Direction status
        print("🚦 Direction Status:")
        for direction, data in simulation_data.direction_metrics.items():
            total_vehicles = data.vehicle_counts.car + data.vehicle_counts.bus + data.vehicle_counts.truck + data.vehicle_counts.bike + data.vehicle_counts.rickshaw
            status_emoji = "🟢" if direction in current_phase.active_directions else "🔴"
            print(f"   {direction.upper()}: {status_emoji} {total_vehicles} vehicles, Queue: {data.queue_length}, Wait: {data.avg_wait_time}s")

def test_backend_connection() -> bool:
    """Test if backend is available"""
    try:
        response = requests.get(f"{BACKEND_URL}/health", timeout=5)
        if response.status_code == 200:
            print("✅ Backend connection successful")
            return True
        else:
            print(f"❌ Backend returned status: {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Cannot connect to backend: {e}")
        return False

def main():
    """Main simulation loop"""
    print("🚦 Real-Time Traffic Simulator for Frontend Testing")
    print("=" * 60)
    print(f"Backend URL: {BACKEND_URL}")
    print(f"Update Interval: {UPDATE_INTERVAL} seconds")
    print(f"Intersection ID: {INTERSECTION_ID}")
    print("=" * 60)
    
    # Test backend connection
    if not test_backend_connection():
        print("\n🛑 Please start the backend server first!")
        print("Run: python -m uvicorn fastapi_main:app --reload --host 0.0.0.0 --port 8000")
        return
    
    # Initialize simulator
    simulator = RealisticTrafficSimulator()
    
    print(f"\n🚀 Starting simulation... (Duration: {SIMULATION_DURATION} seconds)")
    print("Press Ctrl+C to stop\n")
    
    start_time = time.time()
    success_count = 0
    total_count = 0
    
    try:
        while time.time() - start_time < SIMULATION_DURATION:
            # Generate and send data
            simulation_data = simulator.generate_simulation_data()
            
            # Send to backend
            if simulator.send_to_backend(simulation_data):
                success_count += 1
                print("✅ Data sent successfully")
            else:
                print("❌ Failed to send data")
            
            total_count += 1
            
            # Display status
            simulator.display_status(simulation_data)
            
            # Increment cycle
            simulator.current_cycle += 1
            
            # Wait for next update
            time.sleep(UPDATE_INTERVAL)
            
    except KeyboardInterrupt:
        print(f"\n🛑 Simulation stopped by user")
    
    # Final statistics
    print(f"\n📊 Simulation Complete!")
    print(f"Total Cycles: {total_count}")
    print(f"Successful Transmissions: {success_count}/{total_count} ({success_count/total_count*100:.1f}%)")
    print(f"Total Vehicles Processed: {simulator.total_vehicles_passed}")
    print(f"Duration: {time.time() - start_time:.1f} seconds")

if __name__ == "__main__":
    main()
