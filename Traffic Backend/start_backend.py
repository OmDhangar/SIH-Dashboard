#!/usr/bin/env python3
"""
Backend Startup Script for SIH Traffic Dashboard
This script starts the FastAPI backend with proper configuration and WebSocket support.
"""

import uvicorn
import asyncio
import logging
import sys
import os
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("backend_startup")

def check_dependencies():
    """Check if all required dependencies are available"""
    required_packages = [
        'fastapi',
        'uvicorn',
        'redis',
        'websockets',
        'pydantic'
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        logger.error(f"Missing required packages: {', '.join(missing_packages)}")
        logger.info("Install them with: pip install " + " ".join(missing_packages))
        return False
    
    return True

def check_redis_connection():
    """Check if Redis is available"""
    try:
        import redis
        r = redis.Redis(host='localhost', port=6379, decode_responses=True)
        r.ping()
        logger.info("✅ Redis connection successful")
        return True
    except Exception as e:
        logger.warning(f"⚠️  Redis connection failed: {e}")
        logger.info("WebSocket features will be limited without Redis")
        return False

async def start_backend():
    """Start the FastAPI backend server"""
    logger.info("🚀 Starting SIH Traffic Dashboard Backend")
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    # Check Redis (optional but recommended)
    redis_available = check_redis_connection()
    
    # Set environment variables
    os.environ.setdefault('USE_REAL_DB', 'False')  # Use mock data by default
    os.environ.setdefault('WEBSOCKET_ENABLED', str(redis_available))
    
    logger.info("📋 Configuration:")
    logger.info(f"  • Real Database: {os.environ.get('USE_REAL_DB', 'False')}")
    logger.info(f"  • WebSocket Enabled: {os.environ.get('WEBSOCKET_ENABLED', 'False')}")
    logger.info(f"  • Redis Available: {redis_available}")
    
    # Start the server
    try:
        config = uvicorn.Config(
            "fastapi_main:app",
            host="0.0.0.0",
            port=8000,
            reload=True,
            log_level="info",
            access_log=True
        )
        
        server = uvicorn.Server(config)
        
        logger.info("🌐 Backend server starting on http://localhost:8000")
        logger.info("📚 API Documentation available at http://localhost:8000/docs")
        logger.info("🔌 WebSocket endpoint: ws://localhost:8000/api/ws/intersection/{id}")
        logger.info("⏹️  Press Ctrl+C to stop the server")
        
        await server.serve()
        
    except KeyboardInterrupt:
        logger.info("🛑 Server stopped by user")
    except Exception as e:
        logger.error(f"❌ Server startup failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(start_backend())
