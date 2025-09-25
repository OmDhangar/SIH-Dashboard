#!/usr/bin/env python3
"""
Frontend Data Simulator
Directly provides realistic data to frontend API endpoints
"""

import asyncio
import json
import time
import random
import requests
from datetime import datetime
from typing import Dict, List, Any
import threading

# Configuration
BACKEND_URL = "http://localhost:8000"
UPDATE_INTERVAL = 3  # seconds

class FrontendDataSimulator:
    """
    Simulator that provides data directly to frontend-facing endpoints
    """
    
    def __init__(self):
        self.current_cycle = 0
        self.phase_timer = 0
        self.current_phase = 0
        
        # Signal phases with realistic timing
        self.phases = [
            {"directions": ["north", "south"], "duration": 45, "status": "GREEN"},
            {"directions": ["east", "west"], "duration": 40, "status": "GREEN"},
            {"directions": ["north"], "duration": 20, "status": "GREEN"},  # Left turn
            {"directions": ["east"], "duration": 15, "status": "GREEN"}   # Left turn
        ]
        
        # Current intersection state
        self.intersection_state = {
            "north": {
                "vehicle_count": random.randint(8, 15),
                "queue_length": random.randint(3, 8),
                "avg_wait_time": random.uniform(15, 35),
                "signal_status": "RED",
                "time_remaining": 30
            },
            "south": {
                "vehicle_count": random.randint(6, 12),
                "queue_length": random.randint(2, 6),
                "avg_wait_time": random.uniform(12, 28),
                "signal_status": "RED", 
                "time_remaining": 25
            },
            "east": {
                "vehicle_count": random.randint(10, 18),
                "queue_length": random.randint(4, 9),
                "avg_wait_time": random.uniform(18, 32),
                "signal_status": "GREEN",
                "time_remaining": 35
            },
            "west": {
                "vehicle_count": random.randint(7, 14),
                "queue_length": random.randint(3, 7),
                "avg_wait_time": random.uniform(16, 30),
                "signal_status": "RED",
                "time_remaining": 20
            }
        }
        
        self.total_vehicles_passed = 0
        self.fuel_saved = 0.0
        self.co2_saved = 0.0

    def update_signal_phase(self):
        """Update signal phases and timers"""
        current_phase_data = self.phases[self.current_phase]
        
        # Update phase timer
        if self.phase_timer >= current_phase_data["duration"]:
            self.current_phase = (self.current_phase + 1) % len(self.phases)
            self.phase_timer = 0
            print(f"🚦 Phase changed to: {self.phases[self.current_phase]['directions']}")
        
        # Update signal states
        active_directions = current_phase_data["directions"]
        for direction in self.intersection_state:
            if direction in active_directions:
                self.intersection_state[direction]["signal_status"] = "GREEN"
                self.intersection_state[direction]["time_remaining"] = current_phase_data["duration"] - self.phase_timer
            else:
                self.intersection_state[direction]["signal_status"] = "RED"
                self.intersection_state[direction]["time_remaining"] = random.randint(15, 45)
        
        self.phase_timer += UPDATE_INTERVAL

    def simulate_traffic_dynamics(self):
        """Simulate realistic traffic flow"""
        current_phase_data = self.phases[self.current_phase]
        active_directions = current_phase_data["directions"]
        
        for direction, state in self.intersection_state.items():
            if direction in active_directions:
                # Green light - vehicles pass through
                vehicles_passing = random.randint(2, 6)
                state["vehicle_count"] = max(0, state["vehicle_count"] - vehicles_passing + random.randint(0, 3))
                state["queue_length"] = max(0, state["queue_length"] - random.randint(1, 3))
                state["avg_wait_time"] = max(5.0, state["avg_wait_time"] - random.uniform(1, 4))
                self.total_vehicles_passed += vehicles_passing
            else:
                # Red light - vehicles accumulate
                new_arrivals = random.randint(0, 4)
                state["vehicle_count"] += new_arrivals
                state["queue_length"] += random.randint(0, 2)
                state["avg_wait_time"] += random.uniform(0.5, 2.0)
            
            # Keep realistic bounds
            state["vehicle_count"] = min(state["vehicle_count"], 25)
            state["queue_length"] = min(state["queue_length"], 15)
            state["avg_wait_time"] = min(state["avg_wait_time"], 90.0)

    def generate_live_metrics_data(self) -> Dict[str, Any]:
        """Generate data for /api/v1/dashboard/live-metrics endpoint"""
        
        # Calculate aggregated metrics
        total_vehicles = sum(state["vehicle_count"] for state in self.intersection_state.values())
        avg_wait_time = sum(state["avg_wait_time"] for state in self.intersection_state.values()) / 4
        avg_speed = max(20, 50 - (avg_wait_time * 0.3))  # Speed decreases with wait time
        
        # Environmental calculations
        self.fuel_saved += random.uniform(0.5, 2.0)
        self.co2_saved = self.fuel_saved * 2.3
        
        return {
            "timestamp": datetime.now().isoformat(),
            "wait_times": {
                "overall_avg_wait_time": round(avg_wait_time, 1),
                "best_performance": min(state["avg_wait_time"] for state in self.intersection_state.values()),
                "worst_performance": max(state["avg_wait_time"] for state in self.intersection_state.values()),
                "detailed_data": [
                    {
                        "intersection_id": "INT_001",
                        "simulation_id": f"SIM_{self.current_cycle:03d}",
                        "avg_wait_time": round(avg_wait_time, 1),
                        "total_vehicles": total_vehicles
                    }
                ],
                "total_intersections": 1
            },
            "speeds": {
                "overall_avg_speed": round(avg_speed, 1),
                "speed_data": [
                    {
                        "intersection_id": "INT_001",
                        "simulation_id": f"SIM_{self.current_cycle:03d}",
                        "avg_speed": round(avg_speed, 1),
                        "avg_throughput": round(total_vehicles / 60, 2),
                        "total_vehicles": total_vehicles
                    }
                ]
            },
            "environmental_impact": {
                "environmental_data": [
                    {
                        "intersection_id": "INT_001",
                        "simulation_id": f"SIM_{self.current_cycle:03d}",
                        "co2_saved": round(self.co2_saved / 4, 2),
                        "fuel_saved": round(self.fuel_saved / 4, 2)
                    } for _ in range(4)  # One for each direction
                ],
                "total_fuel_saved": round(self.fuel_saved, 2),
                "total_co2_saved": round(self.co2_saved, 2)
            }
        }

    def generate_signal_timing_data(self) -> Dict[str, Any]:
        """Generate data for signal timing endpoints"""
        return {
            "intersection_id": "INT_001",
            "signals": [
                {
                    "lane_id": f"{direction[0]}-straight",
                    "direction": direction,
                    "type": "straight",
                    "current_light": state["signal_status"].lower(),
                    "time_remaining": state["time_remaining"],
                    "max_time": 45,
                    "vehicle_count": state["vehicle_count"],
                    "queue_length": state["queue_length"],
                    "avg_wait_time": round(state["avg_wait_time"], 1)
                }
                for direction, state in self.intersection_state.items()
            ],
            "timestamp": datetime.now().isoformat(),
            "cycle_number": self.current_cycle,
            "ai_status": "active"
        }

    def mock_backend_endpoints(self):
        """Mock the backend endpoints by storing data in memory"""
        # This would typically be handled by your actual backend
        # For now, we'll just print the data that would be available
        
        live_metrics = self.generate_live_metrics_data()
        signal_timings = self.generate_signal_timing_data()
        
        return {
            "live_metrics": live_metrics,
            "signal_timings": signal_timings
        }

    def display_status(self):
        """Display current simulation status"""
        current_phase_data = self.phases[self.current_phase]
        
        print(f"\n🔄 Cycle {self.current_cycle} - {datetime.now().strftime('%H:%M:%S')}")
        print(f"🚦 Active Phase: {', '.join(current_phase_data['directions'])} ({self.phase_timer}s/{current_phase_data['duration']}s)")
        
        total_vehicles = sum(state["vehicle_count"] for state in self.intersection_state.values())
        avg_wait = sum(state["avg_wait_time"] for state in self.intersection_state.values()) / 4
        
        print(f"📊 Total Vehicles: {total_vehicles} | Avg Wait: {avg_wait:.1f}s | Passed: {self.total_vehicles_passed}")
        
        # Signal states
        print("🚦 Signal States:")
        for direction, state in self.intersection_state.items():
            status_emoji = "🟢" if state["signal_status"] == "GREEN" else "🔴"
            print(f"   {direction.upper()}: {status_emoji} {state['signal_status']} ({state['time_remaining']}s) - {state['vehicle_count']} vehicles, Queue: {state['queue_length']}")

    def run_simulation_cycle(self):
        """Run one simulation cycle"""
        # Update traffic simulation
        self.update_signal_phase()
        self.simulate_traffic_dynamics()
        
        # Generate data for frontend
        data = self.mock_backend_endpoints()
        
        # Display status
        self.display_status()
        
        # Test actual backend endpoints if available
        self.test_backend_endpoints()
        
        self.current_cycle += 1

    def test_backend_endpoints(self):
        """Test if backend endpoints are responding"""
        try:
            # Test health endpoint
            health_response = requests.get(f"{BACKEND_URL}/health", timeout=2)
            if health_response.status_code == 200:
                print("✅ Backend health check passed")
            
            # Test live metrics endpoint
            metrics_response = requests.get(f"{BACKEND_URL}/api/v1/dashboard/live-metrics", timeout=2)
            if metrics_response.status_code == 200:
                print("✅ Live metrics endpoint responding")
            else:
                print(f"⚠️ Live metrics endpoint returned: {metrics_response.status_code}")
                
        except requests.exceptions.RequestException as e:
            print(f"❌ Backend connection failed: {e}")

def test_backend_connection() -> bool:
    """Test if backend is available"""
    try:
        response = requests.get(f"{BACKEND_URL}/health", timeout=5)
        return response.status_code == 200
    except:
        return False

def main():
    """Main simulation loop"""
    print("🚦 Frontend Data Simulator")
    print("=" * 50)
    print(f"Backend URL: {BACKEND_URL}")
    print(f"Update Interval: {UPDATE_INTERVAL} seconds")
    print("=" * 50)
    
    # Check backend connection
    if test_backend_connection():
        print("✅ Backend is running")
    else:
        print("⚠️ Backend not detected - running in standalone mode")
        print("Start backend with: python -m uvicorn fastapi_main:app --reload --port 8000")
    
    # Initialize simulator
    simulator = FrontendDataSimulator()
    
    print(f"\n🚀 Starting frontend data simulation...")
    print("This will generate realistic traffic data for your frontend")
    print("Press Ctrl+C to stop\n")
    
    try:
        while True:
            simulator.run_simulation_cycle()
            time.sleep(UPDATE_INTERVAL)
            
    except KeyboardInterrupt:
        print(f"\n🛑 Simulation stopped by user")
        print(f"Total cycles completed: {simulator.current_cycle}")
        print(f"Total vehicles processed: {simulator.total_vehicles_passed}")

if __name__ == "__main__":
    main()
