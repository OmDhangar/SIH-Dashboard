"""
WebSocket Integration Module
Integrates the enhanced WebSocket + Redis system with the existing FastAPI application
"""

import asyncio
import logging
from typing import Dict, Any
from fastapi import FastAPI

# Import existing services
from enhanced_websocket_service import enhanced_websocket_manager
from redis_service import redis_service
from realtime_status_handler import realtime_status_handler
from websocket_endpoints import setup_websocket_routes, publish_simulation_update

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("websocket_integration")

class WebSocketIntegration:
    """
    Integration class to add WebSocket + Redis functionality to existing FastAPI app
    """
    
    def __init__(self, app: FastAPI):
        self.app = app
        self.initialized = False
    
    async def initialize(self):
        """Initialize WebSocket and Redis services"""
        try:
            # Connect to Redis
            redis_connected = await redis_service.connect()
            if not redis_connected:
                logger.error("Failed to connect to Redis")
                return False
            
            # Connect WebSocket manager to Redis
            websocket_connected = await enhanced_websocket_manager.connect_redis()
            if not websocket_connected:
                logger.error("Failed to connect WebSocket manager to Redis")
                return False
            
            # Setup WebSocket routes
            setup_websocket_routes(self.app)
            
            # Subscribe to manual override messages
            await self.setup_override_subscription()
            
            self.initialized = True
            logger.info("WebSocket integration initialized successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error initializing WebSocket integration: {e}")
            return False
    
    async def setup_override_subscription(self):
        """Setup Redis subscription for manual override messages"""
        try:
            # Subscribe to override messages for all intersections
            await redis_service.subscribe(
                "intersection_overrides:*", 
                self.handle_override_message
            )
            logger.info("Subscribed to manual override messages")
        except Exception as e:
            logger.error(f"Error setting up override subscription: {e}")
    
    async def handle_override_message(self, message: Dict[str, Any]):
        """
        Handle manual override messages from WebSocket clients
        
        Args:
            message: Override message from Redis
        """
        try:
            message_type = message.get("type")
            if message_type == "manual_override":
                intersection_id = message.get("intersection_id")
                direction = message.get("direction")
                signal_state = message.get("signal_state")
                duration = message.get("duration", 30)
                client_id = message.get("client_id")
                
                logger.info(f"Processing manual override: {intersection_id} - {direction} -> {signal_state}")
                
                # Here you would integrate with your ML model or simulation
                # For now, we'll create a mock response
                await self.apply_manual_override(intersection_id, direction, signal_state, duration)
                
                # Send confirmation back to the specific client
                confirmation = {
                    "type": "override_processed",
                    "intersection_id": intersection_id,
                    "direction": direction,
                    "signal_state": signal_state,
                    "duration": duration,
                    "status": "success"
                }
                
                await enhanced_websocket_manager.send_personal_message(
                    client_id, intersection_id, confirmation
                )
                
        except Exception as e:
            logger.error(f"Error handling override message: {e}")
    
    async def apply_manual_override(self, intersection_id: str, direction: str, 
                                  signal_state: str, duration: int):
        """
        Apply manual override to the traffic system
        
        Args:
            intersection_id: Intersection ID
            direction: Direction to override
            signal_state: New signal state
            duration: Override duration in seconds
        """
        try:
            # Create updated realtime status with override
            current_time = asyncio.get_event_loop().time()
            
            # Create new realtime status reflecting the override
            realtime_status = {
                "current_phase": {
                    "phase_id": 99,  # Special phase ID for manual override
                    "active_directions": [direction] if signal_state == "GREEN" else [],
                    "remaining_time": duration
                },
                "directions": {}
            }
            
            # Set signal states for all directions
            for dir_name in ["north", "south", "east", "west"]:
                if dir_name == direction:
                    realtime_status["directions"][dir_name] = {
                        "signal_status": signal_state,
                        "remaining_time": duration
                    }
                else:
                    # Other directions get opposite state
                    opposite_state = "RED" if signal_state == "GREEN" else "GREEN"
                    realtime_status["directions"][dir_name] = {
                        "signal_status": opposite_state,
                        "remaining_time": duration
                    }
            
            # Publish the override update
            await enhanced_websocket_manager.publish_realtime_update(intersection_id, realtime_status)
            
            logger.info(f"Applied manual override: {intersection_id} - {direction} -> {signal_state}")
            
        except Exception as e:
            logger.error(f"Error applying manual override: {e}")
    
    async def publish_existing_data_with_realtime_status(self, intersection_id: str, 
                                                        full_data: Dict[str, Any]):
        """
        Enhance existing traffic data with realtime status and publish via WebSocket
        
        Args:
            intersection_id: Intersection ID
            full_data: Existing full traffic data
        """
        try:
            # Add realtime status to existing data
            enhanced_data = realtime_status_handler.add_realtime_status_to_full_data(full_data)
            
            # Publish via WebSocket system
            await publish_simulation_update(intersection_id, enhanced_data)
            
            return enhanced_data
            
        except Exception as e:
            logger.error(f"Error publishing enhanced data: {e}")
            return full_data
    
    async def cleanup(self):
        """Clean up WebSocket integration resources"""
        try:
            await enhanced_websocket_manager.disconnect_redis()
            await redis_service.disconnect()
            logger.info("WebSocket integration cleaned up")
        except Exception as e:
            logger.error(f"Error during cleanup: {e}")
    
    def get_integration_status(self) -> Dict[str, Any]:
        """Get status of WebSocket integration"""
        return {
            "initialized": self.initialized,
            "redis_connected": redis_service.connected,
            "websocket_stats": enhanced_websocket_manager.get_connection_stats()
        }

# Helper functions for easy integration with existing code

async def enhance_and_publish_traffic_data(intersection_id: str, traffic_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Helper function to enhance existing traffic data with realtime status and publish it
    
    Args:
        intersection_id: Intersection ID
        traffic_data: Existing traffic data
        
    Returns:
        Enhanced traffic data with realtime_status block
    """
    try:
        # Add realtime status block
        enhanced_data = realtime_status_handler.add_realtime_status_to_full_data(traffic_data)
        
        # Publish to WebSocket clients
        await publish_simulation_update(intersection_id, enhanced_data)
        
        return enhanced_data
        
    except Exception as e:
        logger.error(f"Error enhancing and publishing traffic data: {e}")
        return traffic_data

async def publish_realtime_only(intersection_id: str, realtime_status: Dict[str, Any]):
    """
    Helper function to publish only realtime status updates
    
    Args:
        intersection_id: Intersection ID
        realtime_status: Minimal realtime status data
    """
    try:
        await enhanced_websocket_manager.publish_realtime_update(intersection_id, realtime_status)
    except Exception as e:
        logger.error(f"Error publishing realtime status: {e}")

def create_websocket_integration(app: FastAPI) -> WebSocketIntegration:
    """
    Factory function to create and return WebSocket integration instance
    
    Args:
        app: FastAPI application instance
        
    Returns:
        WebSocketIntegration instance
    """
    return WebSocketIntegration(app)

# Export key functions and classes
__all__ = [
    "WebSocketIntegration",
    "create_websocket_integration", 
    "enhance_and_publish_traffic_data",
    "publish_realtime_only"
]
