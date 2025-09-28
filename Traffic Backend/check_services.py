#!/usr/bin/env python3
"""
Service Health Check Script for SIH Traffic Dashboard Backend
This script checks the status of all required services and provides diagnostic information.
"""

import asyncio
import aiohttp
import json
import sys
from datetime import datetime
import subprocess
import socket

class ServiceChecker:
    def __init__(self):
        self.results = {}
        self.backend_url = "http://localhost:8000"
        self.websocket_url = "ws://localhost:8000"
        
    def check_port(self, host, port):
        """Check if a port is open"""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(3)
            result = sock.connect_ex((host, port))
            sock.close()
            return result == 0
        except:
            return False
    
    def check_redis(self):
        """Check Redis connection"""
        try:
            import redis
            r = redis.Redis(host='localhost', port=6379, decode_responses=True)
            r.ping()
            return {"status": "✅ Connected", "details": "Redis is running and accessible"}
        except ImportError:
            return {"status": "❌ Not Available", "details": "Redis package not installed"}
        except Exception as e:
            return {"status": "❌ Failed", "details": f"Redis connection failed: {str(e)}"}
    
    async def check_fastapi_health(self):
        """Check FastAPI health endpoint"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.backend_url}/health", timeout=5) as response:
                    if response.status == 200:
                        data = await response.json()
                        return {
                            "status": "✅ Healthy", 
                            "details": f"Database: {data.get('database', 'unknown')}, Using real DB: {data.get('using_real_db', False)}"
                        }
                    else:
                        return {"status": "❌ Unhealthy", "details": f"HTTP {response.status}"}
        except Exception as e:
            return {"status": "❌ Failed", "details": f"Connection failed: {str(e)}"}
    
    async def check_api_endpoints(self):
        """Check critical API endpoints"""
        endpoints = [
            "/api/v1/dashboard/live-metrics",
            "/api/v1/signals/timings?intersection_id=INT_001"
        ]
        
        results = {}
        try:
            async with aiohttp.ClientSession() as session:
                for endpoint in endpoints:
                    try:
                        async with session.get(f"{self.backend_url}{endpoint}", timeout=5) as response:
                            if response.status == 200:
                                data = await response.json()
                                results[endpoint] = {"status": "✅ Working", "details": f"Returned {len(str(data))} chars"}
                            else:
                                results[endpoint] = {"status": "❌ Error", "details": f"HTTP {response.status}"}
                    except Exception as e:
                        results[endpoint] = {"status": "❌ Failed", "details": str(e)}
        except Exception as e:
            return {"error": f"Session creation failed: {str(e)}"}
        
        return results
    
    async def check_websocket_endpoint(self):
        """Check WebSocket endpoint"""
        try:
            import websockets
            uri = f"{self.websocket_url.replace('http', 'ws')}/api/ws/intersection/INT_001"
            
            async with websockets.connect(uri, timeout=5) as websocket:
                # Send subscription message
                await websocket.send(json.dumps({"type": "subscribe_updates"}))
                
                # Wait for response
                response = await asyncio.wait_for(websocket.recv(), timeout=3)
                
                return {"status": "✅ Connected", "details": "WebSocket connection successful"}
                
        except ImportError:
            return {"status": "❌ Not Available", "details": "websockets package not installed"}
        except Exception as e:
            return {"status": "❌ Failed", "details": f"WebSocket connection failed: {str(e)}"}
    
    def check_process_running(self, process_name):
        """Check if a process is running"""
        try:
            if sys.platform == "win32":
                result = subprocess.run(['tasklist', '/FI', f'IMAGENAME eq {process_name}'], 
                                      capture_output=True, text=True)
                return process_name in result.stdout
            else:
                result = subprocess.run(['pgrep', '-f', process_name], 
                                      capture_output=True, text=True)
                return len(result.stdout.strip()) > 0
        except:
            return False
    
    async def run_all_checks(self):
        """Run all service checks"""
        print("🔍 SIH Traffic Dashboard - Service Health Check")
        print("=" * 50)
        print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print()
        
        # Check ports
        print("📡 Port Availability:")
        ports = {
            "FastAPI (8000)": self.check_port("localhost", 8000),
            "Redis (6379)": self.check_port("localhost", 6379),
            "Frontend (5173)": self.check_port("localhost", 5173)
        }
        
        for service, is_open in ports.items():
            status = "✅ Open" if is_open else "❌ Closed"
            print(f"  {service}: {status}")
        print()
        
        # Check Redis
        print("🔴 Redis Service:")
        redis_result = self.check_redis()
        print(f"  Status: {redis_result['status']}")
        print(f"  Details: {redis_result['details']}")
        print()
        
        # Check FastAPI health
        print("🚀 FastAPI Backend:")
        health_result = await self.check_fastapi_health()
        print(f"  Status: {health_result['status']}")
        print(f"  Details: {health_result['details']}")
        print()
        
        # Check API endpoints
        print("🌐 API Endpoints:")
        api_results = await self.check_api_endpoints()
        if "error" in api_results:
            print(f"  Error: {api_results['error']}")
        else:
            for endpoint, result in api_results.items():
                print(f"  {endpoint}: {result['status']}")
                print(f"    {result['details']}")
        print()
        
        # Check WebSocket
        print("🔌 WebSocket Service:")
        ws_result = await self.check_websocket_endpoint()
        print(f"  Status: {ws_result['status']}")
        print(f"  Details: {ws_result['details']}")
        print()
        
        # Check processes
        print("⚙️  Process Status:")
        processes = ["python", "uvicorn", "redis-server"]
        for process in processes:
            is_running = self.check_process_running(process)
            status = "✅ Running" if is_running else "❌ Not Found"
            print(f"  {process}: {status}")
        print()
        
        # Summary and recommendations
        print("📋 Recommendations:")
        
        if not ports["FastAPI (8000)"]:
            print("  • Start the FastAPI backend server:")
            print("    cd 'Traffic Backend'")
            print("    python fastapi_main.py")
            print()
        
        if not ports["Redis (6379)"]:
            print("  • Start Redis server:")
            print("    Windows: Download and run Redis from https://redis.io/download")
            print("    Linux/Mac: sudo systemctl start redis")
            print()
        
        if not ports["Frontend (5173)"]:
            print("  • Start the frontend development server:")
            print("    cd quantum-junction-gui-main")
            print("    npm run dev")
            print()
        
        if redis_result['status'].startswith("❌"):
            print("  • Install Redis Python package:")
            print("    pip install redis")
            print()
        
        if ws_result['status'].startswith("❌") and "not installed" in ws_result['details']:
            print("  • Install WebSocket package:")
            print("    pip install websockets")
            print()
        
        print("🔧 Troubleshooting Tips:")
        print("  • Check firewall settings if ports are blocked")
        print("  • Verify environment variables (VITE_API_URL in frontend)")
        print("  • Check backend logs for detailed error messages")
        print("  • Ensure all dependencies are installed (pip install -r requirements.txt)")

async def main():
    checker = ServiceChecker()
    await checker.run_all_checks()

if __name__ == "__main__":
    asyncio.run(main())
