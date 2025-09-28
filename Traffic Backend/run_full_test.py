#!/usr/bin/env python3
"""
Full System Test Runner
Starts the complete system and runs realistic traffic simulation
"""

import asyncio
import subprocess
import sys
import time
import logging
import requests
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("test_runner")

class FullSystemTester:
    def __init__(self):
        self.backend_dir = Path(__file__).parent
        self.frontend_dir = self.backend_dir.parent / "quantum-junction-gui-main"
        self.processes = []
        
    def check_redis(self):
        """Check if Redis is running"""
        try:
            import redis
            r = redis.Redis(host='localhost', port=6379, db=0)
            r.ping()
            logger.info("✅ Redis is running")
            return True
        except Exception as e:
            logger.error(f"❌ Redis not available: {e}")
            return False
    
    def check_backend(self):
        """Check if backend is running"""
        try:
            response = requests.get("http://localhost:8000/health", timeout=5)
            if response.status_code == 200:
                logger.info("✅ Backend is running")
                return True
        except Exception as e:
            logger.error(f"❌ Backend not available: {e}")
            return False
        return False
    
    def check_websocket(self):
        """Check if WebSocket endpoint is available"""
        try:
            response = requests.get("http://localhost:8000/api/ws/status", timeout=5)
            if response.status_code == 200:
                data = response.json()
                logger.info(f"✅ WebSocket service: {data.get('status', 'unknown')}")
                return True
        except Exception as e:
            logger.error(f"❌ WebSocket endpoint not available: {e}")
            return False
        return False
    
    async def run_simulation(self, duration_minutes=10):
        """Run the realistic traffic simulation"""
        logger.info(f"🚀 Starting {duration_minutes}-minute traffic simulation...")
        
        try:
            # Import and run the simulator
            from realistic_traffic_simulator import RealisticTrafficSimulator
            
            simulator = RealisticTrafficSimulator()
            await simulator.run_simulation(duration_minutes=duration_minutes)
            
        except Exception as e:
            logger.error(f"❌ Simulation failed: {e}")
            return False
        
        return True
    
    def print_test_instructions(self):
        """Print instructions for testing"""
        print("\n" + "="*60)
        print("🧪 FULL SYSTEM TEST INSTRUCTIONS")
        print("="*60)
        print("\n1. 🖥️  BACKEND TESTING:")
        print("   • API Docs: http://localhost:8000/docs")
        print("   • Health Check: http://localhost:8000/health")
        print("   • WebSocket Status: http://localhost:8000/api/ws/status")
        print("   • Live Metrics: http://localhost:8000/api/v1/dashboard/live-metrics")
        
        print("\n2. 🌐 FRONTEND TESTING:")
        print("   • Main Dashboard: http://localhost:5173")
        print("   • WebSocket Test: http://localhost:5173/test-websocket-realtime")
        print("   • Check browser console for WebSocket messages")
        
        print("\n3. 🔧 WEBSOCKET TESTING:")
        print("   • Use browser dev tools -> Network -> WS tab")
        print("   • Connect to: ws://localhost:8000/api/ws/intersection/INT_001")
        print("   • Should see real-time traffic updates every 2 seconds")
        
        print("\n4. 📊 REDIS MONITORING:")
        print("   • Monitor Redis: docker exec redis-traffic redis-cli monitor")
        print("   • Check pub/sub: docker exec redis-traffic redis-cli")
        print("     Then run: SUBSCRIBE intersection_updates:INT_001")
        
        print("\n5. 🚨 EMERGENCY TESTING:")
        print("   • Emergency scenarios trigger randomly (~2% chance per cycle)")
        print("   • Watch for 🚨 EMERGENCY messages in simulation output")
        print("   • Frontend should show emergency status")
        
        print("\n6. 📈 PERFORMANCE MONITORING:")
        print("   • Watch simulation output for cycle completion")
        print("   • Monitor vehicle queues and processing")
        print("   • Check fuel/CO2 savings calculations")
        
        print("\n" + "="*60)
    
    async def run_full_test(self):
        """Run the complete system test"""
        print("🚀 STARTING FULL SYSTEM TEST")
        print("="*50)
        
        # Check prerequisites
        print("\n🔍 Checking system status...")
        
        redis_ok = self.check_redis()
        backend_ok = self.check_backend()
        websocket_ok = self.check_websocket()
        
        if not redis_ok:
            print("\n❌ Redis is not running. Please start Redis first:")
            print("   docker run -d --name redis-traffic -p 6379:6379 redis:latest")
            return False
        
        if not backend_ok:
            print("\n❌ Backend is not running. Please start the backend first:")
            print("   python start_complete_system.py")
            return False
        
        if not websocket_ok:
            print("\n⚠️ WebSocket service may not be fully ready")
        
        # Print test instructions
        self.print_test_instructions()
        
        # Ask user if they want to run simulation
        print("\n" + "="*60)
        run_sim = input("🤖 Run realistic traffic simulation? (Y/n): ").lower()
        
        if run_sim != 'n':
            duration = input("⏱️  Duration in minutes (default: 10): ").strip()
            try:
                duration = int(duration) if duration else 10
            except ValueError:
                duration = 10
            
            print(f"\n🚦 Starting {duration}-minute realistic traffic simulation...")
            print("💡 Open the frontend to see real-time updates!")
            print("🔗 Frontend: http://localhost:5173")
            print("🧪 WebSocket Test: http://localhost:5173/test-websocket-realtime")
            
            # Wait a moment for user to open frontend
            print("\n⏳ Starting simulation in 5 seconds...")
            for i in range(5, 0, -1):
                print(f"   {i}...")
                time.sleep(1)
            
            # Run simulation
            success = await self.run_simulation(duration)
            
            if success:
                print("\n✅ Simulation completed successfully!")
            else:
                print("\n❌ Simulation failed!")
        
        print("\n🎉 Full system test completed!")
        print("Check the frontend and logs for real-time data updates.")
        
        return True

async def main():
    """Main test function"""
    tester = FullSystemTester()
    
    try:
        await tester.run_full_test()
    except KeyboardInterrupt:
        print("\n🛑 Test interrupted by user")
    except Exception as e:
        logger.error(f"❌ Test failed: {e}")
        raise

if __name__ == "__main__":
    asyncio.run(main())
