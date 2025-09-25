#!/usr/bin/env python3
"""
Complete Real-Time Test for Frontend Integration
Tests both data ingestion and frontend API endpoints
"""

import asyncio
import json
import time
import random
import requests
from datetime import datetime
from typing import Dict, List, Any
import threading
from concurrent.futures import ThreadPoolExecutor

# Configuration
BACKEND_URL = "http://localhost:8000"
INTERSECTION_ID = "INT_001"
UPDATE_INTERVAL = 3  # seconds
ENABLE_DATA_INGESTION = True  # Set to False to only test frontend endpoints

class ComprehensiveTrafficTester:
    """
    Realistic traffic simulation for frontend integration tests
    """

    def __init__(self):
        self.current_cycle = 0
        self.simulation_start = datetime.now()
        self.total_requests = 0
        self.successful_requests = 0

        # Initial traffic state
        self.traffic_state = {
            "current_phase": {},
            "directions": {
                "north": {"vehicles": {"car": 12, "bus": 1, "truck": 0, "bike": 3, "rickshaw": 1},
                          "queue_length": 5, "vehicles_crossed": 8, "avg_wait_time": 22.5,
                          "signal_status": "RED"},
                "south": {"vehicles": {"car": 10, "bus": 0, "truck": 1, "bike": 2, "rickshaw": 0},
                          "queue_length": 4, "vehicles_crossed": 6, "avg_wait_time": 18.3,
                          "signal_status": "RED"},
                "east": {"vehicles": {"car": 15, "bus": 2, "truck": 1, "bike": 4, "rickshaw": 2},
                         "queue_length": 8, "vehicles_crossed": 3, "avg_wait_time": 35.7,
                         "signal_status": "RED"},
                "west": {"vehicles": {"car": 11, "bus": 1, "truck": 0, "bike": 3, "rickshaw": 1},
                         "queue_length": 6, "vehicles_crossed": 4, "avg_wait_time": 28.9,
                         "signal_status": "RED"},
            },
            "overall_metrics": {
                "total_vehicles_passed": 21,
                "avg_wait_time_all_sides": 26.1,
                "throughput": 0.85,
                "avg_speed": 32.4,
                "cycle_time": 120
            }
        }

    def update_traffic_simulation(self):
        """Update traffic with realistic traffic flow dynamics"""

        # Signal phases
        phases = [
            {"id": 0, "directions": ["north", "south"], "duration": 45},
            {"id": 1, "directions": ["east", "west"], "duration": 40},
            {"id": 2, "directions": ["north"], "duration": 20},
            {"id": 3, "directions": ["east"], "duration": 15},
        ]

        # Determine current phase
        total_cycle_time = sum(p["duration"] for p in phases)
        cycle_position = (self.current_cycle * UPDATE_INTERVAL) % total_cycle_time
        elapsed = 0
        current_phase = phases[0]

        for phase in phases:
            if elapsed <= cycle_position < elapsed + phase["duration"]:
                current_phase = phase
                current_phase["time_remaining"] = phase["duration"] - (cycle_position - elapsed)
                break
            elapsed += phase["duration"]

        self.traffic_state["current_phase"] = {
            "phase_id": current_phase["id"],
            "active_directions": current_phase["directions"],
            "status": "GREEN",
            "remaining_time": int(current_phase.get("time_remaining", current_phase["duration"]))
        }

        # Update traffic for each direction
        for direction, data in self.traffic_state["directions"].items():
            is_green = direction in current_phase["directions"]

            # Vehicle arrival probabilities per type
            arrival_rates = {"car": 5, "bus": 0.5, "truck": 0.2, "bike": 3, "rickshaw": 0.5}

            for vehicle_type in data["vehicles"]:
                if is_green:
                    # Vehicles passing
                    passed = random.randint(0, max(1, data["vehicles"][vehicle_type] // 2))
                    data["vehicles"][vehicle_type] = max(0, data["vehicles"][vehicle_type] - passed)
                    data["vehicles_crossed"] += passed
                else:
                    # Vehicles arriving
                    arrivals = random.choices([0, 1, 2], weights=[0.5, 0.3, 0.2])[0]
                    data["vehicles"][vehicle_type] += int(arrivals * arrival_rates.get(vehicle_type, 1))

            # Update signal and queue
            data["signal_status"] = "GREEN" if is_green else "RED"
            data["queue_length"] = sum(data["vehicles"].values())

            # Wait time influenced by congestion
            avg_wait = sum(data["vehicles"].values()) * random.uniform(1.0, 1.5)
            data["avg_wait_time"] = min(avg_wait, 120.0)

        # Update overall metrics
        total_vehicles = sum(sum(d["vehicles"].values()) for d in self.traffic_state["directions"].values())
        total_crossed = sum(d["vehicles_crossed"] for d in self.traffic_state["directions"].values())
        avg_wait = sum(d["avg_wait_time"] for d in self.traffic_state["directions"].values()) / 4

        self.traffic_state["overall_metrics"].update({
            "total_vehicles_passed": total_crossed,
            "avg_wait_time_all_sides": round(avg_wait, 1),
            "throughput": round(total_crossed / max(1, self.current_cycle * UPDATE_INTERVAL / 60), 2),
            "avg_speed": round(max(15, 50 - (avg_wait * 0.4)), 1)
        })

    def generate_ingestion_data(self) -> Dict[str, Any]:
        """Prepare realistic ingestion data"""
        return {
            "simulation_id": f"SIM_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{self.current_cycle}",
            "timestamp": datetime.now().isoformat() + "Z",
            "intersection_id": INTERSECTION_ID,
            "current_phase": self.traffic_state["current_phase"],
            "direction_metrics": {
                dir_: {
                    "vehicle_counts": data["vehicles"],
                    "queue_length": data["queue_length"],
                    "vehicles_crossed": data["vehicles_crossed"],
                    "avg_wait_time": data["avg_wait_time"]
                } for dir_, data in self.traffic_state["directions"].items()
            },
            "overall_metrics": self.traffic_state["overall_metrics"]
        }
        
    def test_ingestion_endpoint(self) -> bool:
        """Test the data ingestion endpoint"""
        if not ENABLE_DATA_INGESTION:
            return True
            
        try:
            data = self.generate_ingestion_data()
            response = requests.post(
                f"{BACKEND_URL}/api/v1/ingest/simulation",
                json={"data": data},
                timeout=5
            )
            
            self.total_requests += 1
            if response.status_code == 200:
                self.successful_requests += 1
                print("✅ Ingestion successful")
                return True
            else:
                print(f"❌ Ingestion failed: {response.status_code}")
                return False
                
        except Exception as e:
            self.total_requests += 1
            print(f"❌ Ingestion error: {e}")
            return False

    def test_frontend_endpoints(self) -> Dict[str, bool]:
        """Test all frontend-facing endpoints"""
        results = {}
        
        endpoints = [
            ("/health", "Health Check"),
            ("/api/v1/dashboard/live-metrics", "Live Metrics"),
            ("/api/v1/dashboard/performance-comparison", "Performance Comparison"),
            ("/api/v1/analytics/wait-times", "Wait Times Analytics"),
            ("/api/v1/analytics/environmental-impact", "Environmental Impact")
        ]
        
        for endpoint, name in endpoints:
            try:
                response = requests.get(f"{BACKEND_URL}{endpoint}", timeout=5)
                self.total_requests += 1
                
                if response.status_code == 200:
                    self.successful_requests += 1
                    results[name] = True
                    print(f"✅ {name}: OK")
                else:
                    results[name] = False
                    print(f"❌ {name}: {response.status_code}")
                    
            except Exception as e:
                self.total_requests += 1
                results[name] = False
                print(f"❌ {name}: {e}")
        
        return results

    def display_traffic_status(self):
        """Display current traffic status"""
        phase = self.traffic_state["current_phase"]
        metrics = self.traffic_state["overall_metrics"]
        
        print(f"\n🔄 Cycle {self.current_cycle} - {datetime.now().strftime('%H:%M:%S')}")
        print(f"🚦 Phase {phase['phase_id']}: {', '.join(phase['active_directions'])} ({phase['remaining_time']}s)")
        print(f"📊 Metrics: {metrics['total_vehicles_passed']} passed | {metrics['avg_wait_time_all_sides']}s wait | {metrics['avg_speed']} km/h")
        
        print("🚦 Direction Status:")
        for direction, data in self.traffic_state["directions"].items():
            total_vehicles = sum(data["vehicles"].values())
            status_emoji = "🟢" if data["signal_status"] == "GREEN" else "🔴"
            print(f"   {direction.upper()}: {status_emoji} {total_vehicles} vehicles | Queue: {data['queue_length']} | Wait: {data['avg_wait_time']:.1f}s")

    def run_test_cycle(self):
        """Run one complete test cycle"""
        print(f"\n{'='*60}")
        
        # Update simulation
        self.update_traffic_simulation()
        
        # Display status
        self.display_traffic_status()
        
        print(f"\n🧪 Testing Endpoints:")
        
        # Test ingestion
        ingestion_success = self.test_ingestion_endpoint()
        
        # Test frontend endpoints
        frontend_results = self.test_frontend_endpoints()
        
        # Summary
        success_rate = (self.successful_requests / max(1, self.total_requests)) * 100
        print(f"\n📊 Success Rate: {self.successful_requests}/{self.total_requests} ({success_rate:.1f}%)")
        
        self.current_cycle += 1

def test_backend_availability():
    """Test if backend is running"""
    try:
        response = requests.get(f"{BACKEND_URL}/health", timeout=5)
        if response.status_code == 200:
            print("✅ Backend is running and healthy")
            return True
        else:
            print(f"⚠️ Backend responded with status: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Backend not available: {e}")
        return False

def main():
    """Main test loop"""
    print("🧪 Complete Real-Time Frontend Integration Test")
    print("=" * 60)
    print(f"Backend URL: {BACKEND_URL}")
    print(f"Intersection ID: {INTERSECTION_ID}")
    print(f"Update Interval: {UPDATE_INTERVAL} seconds")
    print(f"Data Ingestion: {'Enabled' if ENABLE_DATA_INGESTION else 'Disabled'}")
    print("=" * 60)
    
    # Test backend availability
    if not test_backend_availability():
        print("\n🛑 Backend is not available!")
        print("Please start the backend server:")
        print("  cd 'Traffic Backend'")
        print("  python -m uvicorn fastapi_main:app --reload --host 0.0.0.0 --port 8000")
        return
    
    # Initialize tester
    tester = ComprehensiveTrafficTester()
    
    print(f"\n🚀 Starting comprehensive test...")
    print("This will test both data ingestion and frontend endpoints")
    print("Press Ctrl+C to stop\n")
    
    try:
        while True:
            tester.run_test_cycle()
            time.sleep(UPDATE_INTERVAL)
            
    except KeyboardInterrupt:
        print(f"\n🛑 Test stopped by user")
        
        # Final statistics
        elapsed = (datetime.now() - tester.simulation_start).total_seconds()
        print(f"\n📊 Final Statistics:")
        print(f"Duration: {elapsed:.1f} seconds")
        print(f"Cycles Completed: {tester.current_cycle}")
        print(f"Total Requests: {tester.total_requests}")
        print(f"Successful Requests: {tester.successful_requests}")
        print(f"Success Rate: {(tester.successful_requests/max(1,tester.total_requests)*100):.1f}%")

if __name__ == "__main__":
    main()
