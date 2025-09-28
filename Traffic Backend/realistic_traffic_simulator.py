#!/usr/bin/env python3
"""
Realistic Traffic Simulator
Simulates real-world traffic scenarios with dynamic signal timing,
vehicle counts, and emergency situations. Sends data via WebSocket
for every traffic signal cycle.
"""

import asyncio
import json
import logging
import random
import time
from datetime import datetime, timedelta
from typing import Dict, List, Any
import requests
import redis.asyncio as redis

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("traffic_simulator")

class RealisticTrafficSimulator:
    def __init__(self):
        self.intersection_id = "INT_001"
        self.simulation_id = f"SIM_{int(time.time())}"
        self.backend_url = "http://localhost:8000"
        self.redis_url = "redis://localhost:6379/0"
        
        # Traffic signal phases (realistic timing)
        self.phases = [
            {
                "id": 1,
                "name": "North-South Green",
                "active_directions": ["north", "south"],
                "duration": 45,  # 45 seconds
                "signals": {
                    "north": "GREEN", "south": "GREEN",
                    "east": "RED", "west": "RED"
                }
            },
            {
                "id": 2,
                "name": "North-South Yellow",
                "active_directions": ["north", "south"],
                "duration": 5,  # 5 seconds
                "signals": {
                    "north": "YELLOW", "south": "YELLOW",
                    "east": "RED", "west": "RED"
                }
            },
            {
                "id": 3,
                "name": "East-West Green",
                "active_directions": ["east", "west"],
                "duration": 40,  # 40 seconds
                "signals": {
                    "north": "RED", "south": "RED",
                    "east": "GREEN", "west": "GREEN"
                }
            },
            {
                "id": 4,
                "name": "East-West Yellow",
                "active_directions": ["east", "west"],
                "duration": 5,  # 5 seconds
                "signals": {
                    "north": "RED", "south": "RED",
                    "east": "YELLOW", "west": "YELLOW"
                }
            }
        ]
        
        # Current state
        self.current_phase_index = 0
        self.phase_start_time = time.time()
        self.cycle_count = 0
        self.emergency_active = False
        self.emergency_direction = None
        self.emergency_end_time = 0
        
        # Traffic patterns (vehicles per minute by time of day)
        self.traffic_patterns = {
            "morning_rush": {  # 7-9 AM
                "north": 25, "south": 30, "east": 20, "west": 18
            },
            "midday": {  # 11 AM - 2 PM
                "north": 15, "south": 15, "east": 12, "west": 12
            },
            "evening_rush": {  # 5-7 PM
                "north": 30, "south": 25, "east": 22, "west": 20
            },
            "night": {  # 9 PM - 6 AM
                "north": 8, "south": 8, "east": 6, "west": 6
            }
        }
        
        # Vehicle accumulation by direction
        self.vehicle_queues = {
            "north": 0, "south": 0, "east": 0, "west": 0
        }
        
        # Performance metrics
        self.total_vehicles_processed = 0
        self.total_wait_time = 0
        self.fuel_saved = 0
        self.co2_saved = 0
        
        # Redis client
        self.redis_client = None
    
    async def initialize(self):
        """Initialize Redis connection"""
        try:
            self.redis_client = await redis.from_url(self.redis_url)
            await self.redis_client.ping()
            logger.info("✅ Connected to Redis")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to connect to Redis: {e}")
            return False
    
    def get_current_traffic_pattern(self):
        """Get traffic pattern based on current time"""
        current_hour = datetime.now().hour
        
        if 7 <= current_hour <= 9:
            return "morning_rush"
        elif 11 <= current_hour <= 14:
            return "midday"
        elif 17 <= current_hour <= 19:
            return "evening_rush"
        else:
            return "night"
    
    def simulate_vehicle_arrival(self):
        """Simulate vehicles arriving at intersection"""
        pattern_name = self.get_current_traffic_pattern()
        pattern = self.traffic_patterns[pattern_name]
        
        # Add vehicles to queues (with some randomness)
        for direction in ["north", "south", "east", "west"]:
            base_rate = pattern[direction]
            # Add randomness: ±30% of base rate
            actual_rate = base_rate * random.uniform(0.7, 1.3)
            # Convert to vehicles per second
            vehicles_per_second = actual_rate / 60
            # Add vehicles (Poisson-like distribution)
            if random.random() < vehicles_per_second:
                self.vehicle_queues[direction] += random.randint(1, 3)
    
    def process_vehicles_through_intersection(self, active_directions: List[str]):
        """Process vehicles through intersection during green light"""
        processed = {"north": 0, "south": 0, "east": 0, "west": 0}
        
        for direction in active_directions:
            if self.vehicle_queues[direction] > 0:
                # Realistic throughput: 1800-2200 vehicles per hour per lane
                # That's about 0.5-0.6 vehicles per second
                throughput_rate = random.uniform(0.5, 0.6)
                vehicles_to_process = min(
                    int(throughput_rate * 2),  # 2-second processing window
                    self.vehicle_queues[direction]
                )
                
                self.vehicle_queues[direction] -= vehicles_to_process
                processed[direction] = vehicles_to_process
                self.total_vehicles_processed += vehicles_to_process
        
        return processed
    
    def calculate_wait_times(self):
        """Calculate realistic wait times based on queue lengths"""
        wait_times = {}
        current_phase = self.phases[self.current_phase_index]
        
        for direction in ["north", "south", "east", "west"]:
            queue_length = self.vehicle_queues[direction]
            
            if direction in current_phase["active_directions"]:
                # Currently green - minimal wait time
                wait_times[direction] = random.uniform(5, 15)
            else:
                # Currently red - wait time depends on queue and remaining cycle time
                remaining_cycle_time = self.get_remaining_cycle_time()
                base_wait = remaining_cycle_time + (queue_length * 2)  # 2 seconds per vehicle
                wait_times[direction] = min(base_wait, 120)  # Cap at 2 minutes
        
        return wait_times
    
    def get_remaining_cycle_time(self):
        """Get remaining time in current phase"""
        current_phase = self.phases[self.current_phase_index]
        elapsed = time.time() - self.phase_start_time
        remaining = max(0, current_phase["duration"] - elapsed)
        return remaining
    
    def get_phase_status(self, current_phase):
        """Get the primary status for the current phase"""
        # Check if any direction has GREEN signal
        for direction, signal in current_phase["signals"].items():
            if signal == "GREEN":
                return "GREEN"
        
        # Check if any direction has YELLOW signal
        for direction, signal in current_phase["signals"].items():
            if signal == "YELLOW":
                return "YELLOW"
        
        # Default to RED
        return "RED"
    
    def calculate_environmental_impact(self, processed_vehicles: Dict[str, int]):
        """Calculate fuel and CO2 savings from optimized signals"""
        total_processed = sum(processed_vehicles.values())
        
        # Realistic calculations based on reduced idling
        # Average car: 0.6 gallons/hour idling, 19.6 lbs CO2/gallon
        fuel_saved_per_vehicle = 0.02  # gallons saved per vehicle
        co2_per_gallon = 19.6  # lbs
        
        fuel_saved = total_processed * fuel_saved_per_vehicle
        co2_saved = fuel_saved * co2_per_gallon
        
        self.fuel_saved += fuel_saved
        self.co2_saved += co2_saved
        
        return fuel_saved, co2_saved
    
    def trigger_emergency_scenario(self):
        """Randomly trigger emergency scenarios"""
        if not self.emergency_active and random.random() < 0.02:  # 2% chance per cycle
            self.emergency_active = True
            self.emergency_direction = random.choice(["north", "south", "east", "west"])
            self.emergency_end_time = time.time() + random.randint(30, 90)  # 30-90 seconds
            logger.info(f"🚨 EMERGENCY: Clearing {self.emergency_direction} direction")
            return True
        return False
    
    def handle_emergency_phase(self):
        """Handle emergency vehicle priority"""
        if self.emergency_active:
            if time.time() >= self.emergency_end_time:
                self.emergency_active = False
                self.emergency_direction = None
                logger.info("✅ Emergency cleared, returning to normal operation")
                return False
            
            # Emergency phase: clear the emergency direction
            emergency_phase = {
                "id": 99,
                "name": f"Emergency - {self.emergency_direction.title()}",
                "active_directions": [self.emergency_direction],
                "duration": 60,
                "signals": {
                    "north": "RED", "south": "RED", 
                    "east": "RED", "west": "RED"
                }
            }
            emergency_phase["signals"][self.emergency_direction] = "GREEN"
            return emergency_phase
        
        return None
    
    def advance_phase(self):
        """Advance to next traffic phase"""
        remaining_time = self.get_remaining_cycle_time()
        
        if remaining_time <= 0:
            self.current_phase_index = (self.current_phase_index + 1) % len(self.phases)
            self.phase_start_time = time.time()
            
            # Complete cycle when we return to phase 0
            if self.current_phase_index == 0:
                self.cycle_count += 1
                logger.info(f"🔄 Completed cycle #{self.cycle_count}")
    
    def generate_realistic_data(self):
        """Generate realistic traffic data for current state"""
        # Handle emergency if active
        emergency_phase = self.handle_emergency_phase()
        current_phase = emergency_phase if emergency_phase else self.phases[self.current_phase_index]
        
        # Simulate vehicle arrivals
        self.simulate_vehicle_arrival()
        
        # Process vehicles through intersection
        processed_vehicles = self.process_vehicles_through_intersection(
            current_phase["active_directions"]
        )
        
        # Calculate metrics
        wait_times = self.calculate_wait_times()
        fuel_saved, co2_saved = self.calculate_environmental_impact(processed_vehicles)
        remaining_time = self.get_remaining_cycle_time()
        
        # Generate comprehensive data
        timestamp = datetime.utcnow().isoformat()
        
        # Direction metrics
        direction_metrics = {}
        for direction in ["north", "south", "east", "west"]:
            direction_metrics[direction] = {
                "vehicle_counts": {
                    "car": max(0, self.vehicle_queues[direction] - random.randint(0, 2)),  # Changed from cars
                    "truck": random.randint(0, max(1, self.vehicle_queues[direction] // 10)),  # Changed from trucks
                    "bus": random.randint(0, max(1, self.vehicle_queues[direction] // 15)),  # Changed from buses
                    "bike": random.randint(0, max(1, self.vehicle_queues[direction] // 8)),  # motorcycles -> bike
                    "rickshaw": random.randint(0, max(1, self.vehicle_queues[direction] // 20))
                },
                "avg_wait_time": wait_times[direction],
                "queue_length": self.vehicle_queues[direction],
                "vehicles_crossed": processed_vehicles[direction],  # Changed from throughput
                "avg_speed": 25.0 if direction in current_phase["active_directions"] else 0.0
            }
        
        # Overall metrics
        total_vehicles = sum(self.vehicle_queues.values())
        avg_wait_time = sum(wait_times.values()) / len(wait_times)
        
        overall_metrics = {
            "total_vehicles_passed": sum(processed_vehicles.values()),  # Changed from total_vehicles
            "avg_wait_time_all_sides": avg_wait_time,  # Changed from avg_wait_time
            "throughput": sum(processed_vehicles.values()),
            "avg_speed": sum(d["avg_speed"] for d in direction_metrics.values()) / 4,
            "cycle_time": sum(phase["duration"] for phase in self.phases)
        }
        
        # Realtime status for WebSocket
        realtime_status = {
            "current_phase": {
                "phase_id": current_phase["id"],
                "active_directions": current_phase["active_directions"],
                "remaining_time": int(remaining_time)
            },
            "directions": {}
        }
        
        for direction in ["north", "south", "east", "west"]:
            realtime_status["directions"][direction] = {
                "signal_status": current_phase["signals"][direction],
                "remaining_time": int(remaining_time) if direction in current_phase["active_directions"] else int(remaining_time + 45)
            }
        
        # Complete data structure
        traffic_data = {
            "simulation_id": self.simulation_id,
            "timestamp": timestamp,
            "intersection_id": self.intersection_id,
            "current_phase": {
                "phase_id": current_phase["id"],
                "active_directions": current_phase["active_directions"],
                "status": self.get_phase_status(current_phase),
                "remaining_time": int(remaining_time)
            },
            "direction_metrics": direction_metrics,
            "overall_metrics": overall_metrics,
            "realtime_status": realtime_status
        }
        
        return traffic_data
    
    async def send_to_backend(self, data: Dict[str, Any]):
        """Send data to FastAPI backend"""
        try:
            response = requests.post(
                f"{self.backend_url}/api/v1/ingest/simulation",
                json={"data": data},
                timeout=5
            )
            
            if response.status_code == 200:
                result = response.json()
                websocket_published = result.get("websocket_published", False)
                logger.debug(f"✅ Data sent to backend (WebSocket: {websocket_published})")
                return True
            else:
                logger.warning(f"⚠️ Backend returned {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            logger.error(f"❌ Failed to send to backend: {e}")
            return False
    
    async def publish_to_redis(self, data: Dict[str, Any]):
        """Publish data directly to Redis for WebSocket clients"""
        if not self.redis_client:
            return False
        
        try:
            channel = f"intersection_updates:{self.intersection_id}"
            message = {
                "intersection_id": self.intersection_id,
                "realtime_status": data["realtime_status"],
                "timestamp": data["timestamp"],
                "cycle_count": self.cycle_count,
                "emergency_active": self.emergency_active
            }
            
            result = await self.redis_client.publish(channel, json.dumps(message))
            logger.debug(f"📡 Published to Redis channel {channel} (subscribers: {result})")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to publish to Redis: {e}")
            return False
    
    def print_status(self, data: Dict[str, Any]):
        """Print current simulation status"""
        current_phase = data["current_phase"]
        overall = data["overall_metrics"]
        
        # Get phase name from the phases list
        phase_name = self.phases[self.current_phase_index]["name"]
        
        print(f"\n🚦 CYCLE #{self.cycle_count} - {phase_name}")
        print(f"⏱️  Remaining: {current_phase['remaining_time']}s")
        print(f"🚗 Total Vehicles: {overall['total_vehicles_passed']}")  
        print(f"⏳ Avg Wait Time: {overall['avg_wait_time_all_sides']:.1f}s")
        print(f"🚀 Throughput: {overall['throughput']} vehicles/cycle")
        print(f"⛽ Fuel Saved: {self.fuel_saved:.2f} gallons")
        print(f"🌱 CO2 Saved: {self.co2_saved:.1f} lbs")
        
        if self.emergency_active:
            print(f"🚨 EMERGENCY ACTIVE: {self.emergency_direction.upper()} direction")
        
        # Queue status
        queue_str = " | ".join([f"{d[:1].upper()}: {self.vehicle_queues[d]}" for d in ["north", "south", "east", "west"]])
        print(f"📊 Queues: {queue_str}")
    
    async def run_simulation(self, duration_minutes: int = 30):
        """Run the traffic simulation"""
        logger.info(f"🚀 Starting realistic traffic simulation for {duration_minutes} minutes")
        logger.info(f"📍 Intersection: {self.intersection_id}")
        logger.info(f"🆔 Simulation ID: {self.simulation_id}")
        
        # Initialize Redis connection
        if not await self.initialize():
            logger.warning("⚠️ Redis not available, will only send to backend")
        
        start_time = time.time()
        end_time = start_time + (duration_minutes * 60)
        last_update = 0
        update_interval = 2  # Update every 2 seconds
        
        try:
            while time.time() < end_time:
                current_time = time.time()
                
                # Update at regular intervals
                if current_time - last_update >= update_interval:
                    # Generate realistic data
                    traffic_data = self.generate_realistic_data()
                    
                    # Send to backend and Redis
                    backend_success = await self.send_to_backend(traffic_data)
                    redis_success = await self.publish_to_redis(traffic_data)
                    
                    # Print status
                    self.print_status(traffic_data)
                    
                    # Advance traffic phase
                    self.advance_phase()
                    
                    # Trigger emergency scenarios
                    self.trigger_emergency_scenario()
                    
                    last_update = current_time
                
                # Small delay to prevent CPU overload
                await asyncio.sleep(0.1)
        
        except KeyboardInterrupt:
            logger.info("\n🛑 Simulation stopped by user")
        
        finally:
            if self.redis_client:
                await self.redis_client.close()
            
            # Final statistics
            elapsed_minutes = (time.time() - start_time) / 60
            logger.info(f"\n📊 SIMULATION COMPLETE")
            logger.info(f"⏱️  Duration: {elapsed_minutes:.1f} minutes")
            logger.info(f"🔄 Cycles completed: {self.cycle_count}")
            logger.info(f"🚗 Total vehicles processed: {self.total_vehicles_processed}")
            logger.info(f"⛽ Total fuel saved: {self.fuel_saved:.2f} gallons")
            logger.info(f"🌱 Total CO2 saved: {self.co2_saved:.1f} lbs")

async def main():
    """Main function to run the simulation"""
    simulator = RealisticTrafficSimulator()
    
    # Run simulation for 30 minutes (adjust as needed)
    await simulator.run_simulation(duration_minutes=30)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n🛑 Simulation interrupted by user")
    except Exception as e:
        logger.error(f"❌ Simulation failed: {e}")
        raise
