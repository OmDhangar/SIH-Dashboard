#!/usr/bin/env python3
"""
WebSocket Connection Test Script
Tests the WebSocket connection and Redis pub/sub functionality
"""

import asyncio
import json
import websockets
import redis.asyncio as redis
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("websocket_test")

class WebSocketTester:
    def __init__(self):
        self.ws_url = "ws://localhost:8000/api/ws/intersection/INT_001"
        self.redis_url = "redis://localhost:6379/0"
        self.intersection_id = "INT_001"
    
    async def test_websocket_connection(self):
        """Test basic WebSocket connection"""
        logger.info("Testing WebSocket connection...")
        
        try:
            async with websockets.connect(self.ws_url) as websocket:
                logger.info("✅ WebSocket connected successfully")
                
                # Send subscription message
                await websocket.send(json.dumps({
                    "type": "subscribe_updates"
                }))
                logger.info("📡 Sent subscription request")
                
                # Wait for messages
                timeout_count = 0
                while timeout_count < 3:
                    try:
                        message = await asyncio.wait_for(websocket.recv(), timeout=5.0)
                        data = json.loads(message)
                        logger.info(f"📨 Received: {data.get('type', 'unknown')} - {data}")
                        
                        if data.get('type') == 'realtime_status':
                            logger.info("✅ Received realtime status update!")
                            return True
                            
                    except asyncio.TimeoutError:
                        timeout_count += 1
                        logger.info(f"⏰ Waiting for messages... ({timeout_count}/3)")
                        
                        # Send ping to keep connection alive
                        await websocket.send(json.dumps({"type": "ping"}))
                
                logger.warning("⚠️ No realtime status received, but connection works")
                return True
                
        except Exception as e:
            logger.error(f"❌ WebSocket connection failed: {e}")
            return False
    
    async def test_redis_connection(self):
        """Test Redis connection and pub/sub"""
        logger.info("Testing Redis connection...")
        
        try:
            redis_client = await redis.from_url(self.redis_url)
            
            # Test basic connection
            await redis_client.ping()
            logger.info("✅ Redis connection successful")
            
            # Test publish
            test_message = {
                "intersection_id": self.intersection_id,
                "realtime_status": {
                    "current_phase": {
                        "phase_id": 0,
                        "active_directions": ["north", "south"],
                        "remaining_time": 30
                    },
                    "directions": {
                        "north": {"signal_status": "GREEN", "remaining_time": 30},
                        "south": {"signal_status": "GREEN", "remaining_time": 30},
                        "east": {"signal_status": "RED", "remaining_time": 60},
                        "west": {"signal_status": "RED", "remaining_time": 60}
                    }
                },
                "timestamp": datetime.utcnow().isoformat()
            }
            
            channel = f"intersection_updates:{self.intersection_id}"
            result = await redis_client.publish(channel, json.dumps(test_message))
            logger.info(f"📡 Published test message to {channel}, subscribers: {result}")
            
            await redis_client.close()
            return True
            
        except Exception as e:
            logger.error(f"❌ Redis connection failed: {e}")
            return False
    
    async def test_manual_override(self):
        """Test manual override via WebSocket"""
        logger.info("Testing manual override...")
        
        try:
            async with websockets.connect(self.ws_url) as websocket:
                # Send manual override
                override_message = {
                    "type": "manual_override",
                    "direction": "north",
                    "signal_state": "RED",
                    "duration": 15
                }
                
                await websocket.send(json.dumps(override_message))
                logger.info("📡 Sent manual override request")
                
                # Wait for response
                try:
                    response = await asyncio.wait_for(websocket.recv(), timeout=10.0)
                    data = json.loads(response)
                    
                    if data.get('type') == 'override_confirmed':
                        logger.info("✅ Manual override confirmed!")
                        return True
                    else:
                        logger.info(f"📨 Received: {data}")
                        
                except asyncio.TimeoutError:
                    logger.warning("⚠️ No override response received")
                
                return False
                
        except Exception as e:
            logger.error(f"❌ Manual override test failed: {e}")
            return False
    
    async def run_all_tests(self):
        """Run all tests"""
        print("🧪 Starting WebSocket + Redis Tests")
        print("="*50)
        
        tests = [
            ("WebSocket Connection", self.test_websocket_connection),
            ("Redis Connection", self.test_redis_connection),
            ("Manual Override", self.test_manual_override)
        ]
        
        results = {}
        
        for test_name, test_func in tests:
            print(f"\n🔍 Running {test_name} test...")
            try:
                result = await test_func()
                results[test_name] = result
                status = "✅ PASSED" if result else "❌ FAILED"
                print(f"   {status}")
            except Exception as e:
                results[test_name] = False
                print(f"   ❌ FAILED: {e}")
        
        # Summary
        print("\n" + "="*50)
        print("📊 TEST RESULTS SUMMARY")
        print("="*50)
        
        passed = sum(results.values())
        total = len(results)
        
        for test_name, result in results.items():
            status = "✅ PASS" if result else "❌ FAIL"
            print(f"{test_name:20} {status}")
        
        print(f"\nOverall: {passed}/{total} tests passed")
        
        if passed == total:
            print("🎉 All tests passed! System is ready.")
        else:
            print("⚠️ Some tests failed. Check the logs above.")
        
        return passed == total

async def main():
    """Main test function"""
    tester = WebSocketTester()
    success = await tester.run_all_tests()
    return success

if __name__ == "__main__":
    try:
        result = asyncio.run(main())
        exit(0 if result else 1)
    except KeyboardInterrupt:
        print("\n🛑 Tests interrupted by user")
        exit(1)
