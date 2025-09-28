#!/usr/bin/env python3
"""
Complete System Startup Script
Starts Redis, FastAPI Backend with WebSocket support, and Enhanced Simulation
"""

import os
import sys
import time
import subprocess
import asyncio
import signal
import logging
from pathlib import Path
from typing import List, Optional

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("system_startup")

class SystemManager:
    def __init__(self):
        self.processes: List[subprocess.Popen] = []
        self.redis_process: Optional[subprocess.Popen] = None
        self.backend_process: Optional[subprocess.Popen] = None
        self.simulation_process: Optional[subprocess.Popen] = None
        
        # Paths
        self.backend_dir = Path(__file__).parent
        self.frontend_dir = self.backend_dir.parent / "quantum-junction-gui-main"
        
        # Configuration
        self.redis_port = 6379
        self.backend_port = 8000
        self.frontend_port = 5173
    
    def check_redis_installed(self) -> bool:
        """Check if Redis is available"""
        try:
            # Try Docker first
            result = subprocess.run(['docker', '--version'], 
                                  capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                logger.info("Docker found - will use Redis container")
                return True
        except (subprocess.TimeoutExpired, FileNotFoundError):
            pass
        
        try:
            # Try local Redis
            result = subprocess.run(['redis-server', '--version'], 
                                  capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                logger.info("Local Redis found")
                return True
        except (subprocess.TimeoutExpired, FileNotFoundError):
            pass
        
        return False
    
    def start_redis(self) -> bool:
        """Start Redis server"""
        logger.info("Starting Redis server...")
        
        try:
            # Try Docker Redis first
            logger.info("Attempting to start Redis via Docker...")
            
            # Stop existing container if running
            subprocess.run(['docker', 'stop', 'redis-traffic'], 
                         capture_output=True, timeout=10)
            subprocess.run(['docker', 'rm', 'redis-traffic'], 
                         capture_output=True, timeout=10)
            
            # Start new Redis container
            self.redis_process = subprocess.Popen([
                'docker', 'run', '--name', 'redis-traffic',
                '-p', f'{self.redis_port}:6379',
                '-d', 'redis:latest'
            ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            
            # Wait for container to start
            time.sleep(3)
            
            # Test Redis connection
            test_result = subprocess.run([
                'docker', 'exec', 'redis-traffic', 'redis-cli', 'ping'
            ], capture_output=True, text=True, timeout=5)
            
            if test_result.returncode == 0 and 'PONG' in test_result.stdout:
                logger.info("✅ Redis started successfully via Docker")
                return True
            
        except Exception as e:
            logger.warning(f"Docker Redis failed: {e}")
        
        try:
            # Try local Redis
            logger.info("Attempting to start local Redis...")
            self.redis_process = subprocess.Popen([
                'redis-server', '--port', str(self.redis_port)
            ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            
            time.sleep(2)
            
            # Test connection
            test_result = subprocess.run([
                'redis-cli', '-p', str(self.redis_port), 'ping'
            ], capture_output=True, text=True, timeout=5)
            
            if test_result.returncode == 0 and 'PONG' in test_result.stdout:
                logger.info("✅ Redis started successfully (local)")
                return True
                
        except Exception as e:
            logger.error(f"Local Redis failed: {e}")
        
        logger.error("❌ Failed to start Redis server")
        return False
    
    def start_backend(self) -> bool:
        """Start FastAPI backend with WebSocket support"""
        logger.info("Starting FastAPI backend with WebSocket support...")
        
        try:
            # Change to backend directory
            os.chdir(self.backend_dir)
            
            # Start FastAPI with uvicorn
            self.backend_process = subprocess.Popen([
                sys.executable, '-m', 'uvicorn', 
                'fastapi_main:app',
                '--host', '0.0.0.0',
                '--port', str(self.backend_port),
                '--reload'
            ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            
            # Wait for backend to start
            time.sleep(5)
            
            # Test backend health
            import requests
            try:
                response = requests.get(f'http://localhost:{self.backend_port}/health', timeout=5)
                if response.status_code == 200:
                    logger.info("✅ FastAPI backend started successfully")
                    return True
            except requests.RequestException:
                pass
            
            # Test WebSocket endpoint
            try:
                response = requests.get(f'http://localhost:{self.backend_port}/api/ws/status', timeout=5)
                if response.status_code == 200:
                    logger.info("✅ WebSocket endpoints are available")
                else:
                    logger.warning("⚠️ WebSocket endpoints may not be fully ready")
            except requests.RequestException:
                logger.warning("⚠️ Could not verify WebSocket endpoints")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to start backend: {e}")
            return False
    
    def start_simulation(self) -> bool:
        """Start enhanced simulation service"""
        logger.info("Starting enhanced simulation service...")
        
        try:
            # Start simulation in background
            self.simulation_process = subprocess.Popen([
                sys.executable, 'enhanced_simulation_service.py'
            ], stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=self.backend_dir)
            
            time.sleep(3)
            
            # Check if process is still running
            if self.simulation_process.poll() is None:
                logger.info("✅ Enhanced simulation service started successfully")
                return True
            else:
                logger.error("❌ Simulation service failed to start")
                return False
                
        except Exception as e:
            logger.error(f"❌ Failed to start simulation: {e}")
            return False
    
    def check_frontend_ready(self) -> bool:
        """Check if frontend directory exists and has dependencies"""
        if not self.frontend_dir.exists():
            logger.error(f"❌ Frontend directory not found: {self.frontend_dir}")
            return False
        
        package_json = self.frontend_dir / "package.json"
        if not package_json.exists():
            logger.error("❌ Frontend package.json not found")
            return False
        
        node_modules = self.frontend_dir / "node_modules"
        if not node_modules.exists():
            logger.warning("⚠️ Frontend dependencies not installed")
            logger.info("Run 'npm install' in the frontend directory")
            return False
        
        logger.info("✅ Frontend appears ready")
        return True
    
    def print_status(self):
        """Print system status"""
        print("\n" + "="*60)
        print("🚦 TRAFFIC MANAGEMENT SYSTEM STATUS")
        print("="*60)
        
        # Redis status
        redis_status = "🟢 Running" if self.redis_process and self.redis_process.poll() is None else "🔴 Stopped"
        print(f"Redis Server:        {redis_status}")
        
        # Backend status
        backend_status = "🟢 Running" if self.backend_process and self.backend_process.poll() is None else "🔴 Stopped"
        print(f"FastAPI Backend:     {backend_status}")
        
        # Simulation status
        sim_status = "🟢 Running" if self.simulation_process and self.simulation_process.poll() is None else "🔴 Stopped"
        print(f"Simulation Service:  {sim_status}")
        
        # Frontend status
        frontend_ready = "✅ Ready" if self.check_frontend_ready() else "❌ Not Ready"
        print(f"Frontend:            {frontend_ready}")
        
        print("\n📡 ENDPOINTS:")
        print(f"Backend API:         http://localhost:{self.backend_port}")
        print(f"API Documentation:   http://localhost:{self.backend_port}/docs")
        print(f"WebSocket Status:    http://localhost:{self.backend_port}/api/ws/status")
        print(f"WebSocket Endpoint:  ws://localhost:{self.backend_port}/api/ws/intersection/INT_001")
        
        print("\n🎯 NEXT STEPS:")
        if self.check_frontend_ready():
            print(f"1. Start frontend: cd '{self.frontend_dir}' && npm run dev")
            print(f"2. Open browser: http://localhost:{self.frontend_port}")
        else:
            print(f"1. Install frontend deps: cd '{self.frontend_dir}' && npm install")
            print(f"2. Start frontend: npm run dev")
            print(f"3. Open browser: http://localhost:{self.frontend_port}")
        
        print("\n🔧 TESTING:")
        print("- Test WebSocket: Use browser dev tools or wscat")
        print("- Monitor Redis: docker exec redis-traffic redis-cli monitor")
        print("- View logs: Check terminal outputs")
        print("="*60)
    
    def cleanup(self):
        """Clean up all processes"""
        logger.info("Shutting down system...")
        
        processes = [
            ("Simulation", self.simulation_process),
            ("Backend", self.backend_process),
            ("Redis", self.redis_process)
        ]
        
        for name, process in processes:
            if process and process.poll() is None:
                logger.info(f"Stopping {name}...")
                try:
                    process.terminate()
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    logger.warning(f"Force killing {name}...")
                    process.kill()
                except Exception as e:
                    logger.error(f"Error stopping {name}: {e}")
        
        # Clean up Docker Redis if used
        try:
            subprocess.run(['docker', 'stop', 'redis-traffic'], 
                         capture_output=True, timeout=10)
            subprocess.run(['docker', 'rm', 'redis-traffic'], 
                         capture_output=True, timeout=10)
        except:
            pass
        
        logger.info("✅ System shutdown complete")
    
    def start_system(self):
        """Start the complete system"""
        print("🚀 Starting Traffic Management System...")
        print("Press Ctrl+C to stop all services\n")
        
        try:
            # Check prerequisites
            if not self.check_redis_installed():
                logger.error("❌ Redis not available. Please install Redis or Docker.")
                return False
            
            # Start services in order
            if not self.start_redis():
                return False
            
            if not self.start_backend():
                self.cleanup()
                return False
            
            if not self.start_simulation():
                logger.warning("⚠️ Simulation service failed, but continuing...")
            
            # Print status
            self.print_status()
            
            # Keep running
            logger.info("\n✅ System started successfully!")
            logger.info("Press Ctrl+C to stop all services...")
            
            try:
                while True:
                    time.sleep(1)
                    
                    # Check if critical processes are still running
                    if self.backend_process and self.backend_process.poll() is not None:
                        logger.error("❌ Backend process died!")
                        break
                    
                    if self.redis_process and self.redis_process.poll() is not None:
                        logger.error("❌ Redis process died!")
                        break
                        
            except KeyboardInterrupt:
                logger.info("\n🛑 Shutdown requested by user")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ System startup failed: {e}")
            return False
        finally:
            self.cleanup()

def main():
    """Main entry point"""
    manager = SystemManager()
    
    # Handle Ctrl+C gracefully
    def signal_handler(signum, frame):
        logger.info("\n🛑 Received interrupt signal")
        manager.cleanup()
        sys.exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
    
    # Start system
    success = manager.start_system()
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
