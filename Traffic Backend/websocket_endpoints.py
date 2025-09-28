from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Depends
from fastapi.responses import JSONResponse
import asyncio
import json
import logging
from typing import Dict, Any, Optional
from datetime import datetime

# Import our enhanced services
from enhanced_websocket_service import enhanced_websocket_manager
from realtime_status_handler import realtime_status_handler
from redis_service import redis_service

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("websocket_endpoints")

def setup_websocket_routes(app: FastAPI):
    """
    Setup WebSocket routes and endpoints for the FastAPI application.
    
    Args:
        app: FastAPI application instance
    """
    
    @app.websocket("/api/ws/intersection/{intersection_id}")
    async def websocket_intersection_endpoint(websocket: WebSocket, intersection_id: str):
        """
        WebSocket endpoint for real-time intersection data.
        Clients connect to specific intersections and receive minimal realtime updates.
        
        Args:
            websocket: WebSocket connection
            intersection_id: The intersection ID to monitor (e.g., "INT_001")
        """
        # Generate a unique client ID
        client_id = f"client_{datetime.now().timestamp()}_{id(websocket)}"
        
        try:
            # Connect to WebSocket manager
            await enhanced_websocket_manager.connect_websocket(websocket, client_id, intersection_id)
            logger.info(f"WebSocket client {client_id} connected to intersection {intersection_id}")
            
            # Send initial connection confirmation
            await websocket.send_json({
                "type": "connection_established",
                "client_id": client_id,
                "intersection_id": intersection_id,
                "timestamp": datetime.utcnow().isoformat(),
                "message": f"Connected to intersection {intersection_id}"
            })
            
            # Keep connection alive and handle client messages
            while True:
                try:
                    # Wait for client messages with timeout
                    data = await asyncio.wait_for(websocket.receive_text(), timeout=30.0)
                    
                    try:
                        client_message = json.loads(data)
                        await handle_client_message(client_id, intersection_id, client_message, websocket)
                    except json.JSONDecodeError:
                        await websocket.send_json({
                            "type": "error",
                            "message": "Invalid JSON format",
                            "timestamp": datetime.utcnow().isoformat()
                        })
                        
                except asyncio.TimeoutError:
                    # Send ping to keep connection alive
                    await websocket.send_json({
                        "type": "ping",
                        "timestamp": datetime.utcnow().isoformat()
                    })
                    
        except WebSocketDisconnect:
            logger.info(f"WebSocket client {client_id} disconnected from intersection {intersection_id}")
        except Exception as e:
            logger.error(f"WebSocket error for client {client_id}: {e}")
        finally:
            # Clean up connection
            await enhanced_websocket_manager.disconnect_websocket(client_id, intersection_id)
    
    async def handle_client_message(client_id: str, intersection_id: str, message: Dict[str, Any], websocket: WebSocket):
        """
        Handle messages received from WebSocket clients.
        
        Args:
            client_id: Unique client identifier
            intersection_id: Intersection ID
            message: Parsed client message
            websocket: WebSocket connection
        """
        try:
            message_type = message.get("type", "unknown")
            
            if message_type == "pong":
                # Client responding to ping
                logger.debug(f"Received pong from client {client_id}")
                
            elif message_type == "subscribe_updates":
                # Client requesting to subscribe to updates
                await websocket.send_json({
                    "type": "subscription_confirmed",
                    "intersection_id": intersection_id,
                    "timestamp": datetime.utcnow().isoformat()
                })
                
            elif message_type == "request_current_status":
                # Client requesting current status
                if intersection_id in enhanced_websocket_manager.cached_realtime_status:
                    await websocket.send_json({
                        "type": "current_status",
                        "intersection_id": intersection_id,
                        "data": enhanced_websocket_manager.cached_realtime_status[intersection_id],
                        "timestamp": datetime.utcnow().isoformat()
                    })
                else:
                    await websocket.send_json({
                        "type": "status_unavailable",
                        "intersection_id": intersection_id,
                        "message": "No cached status available",
                        "timestamp": datetime.utcnow().isoformat()
                    })
                    
            elif message_type == "manual_override":
                # Handle manual signal override (if authorized)
                await handle_manual_override(client_id, intersection_id, message, websocket)
                
            else:
                await websocket.send_json({
                    "type": "error",
                    "message": f"Unknown message type: {message_type}",
                    "timestamp": datetime.utcnow().isoformat()
                })
                
        except Exception as e:
            logger.error(f"Error handling client message: {e}")
            await websocket.send_json({
                "type": "error",
                "message": "Error processing message",
                "timestamp": datetime.utcnow().isoformat()
            })
    
    async def handle_manual_override(client_id: str, intersection_id: str, message: Dict[str, Any], websocket: WebSocket):
        """
        Handle manual signal override requests from clients.
        
        Args:
            client_id: Unique client identifier
            intersection_id: Intersection ID
            message: Override message
            websocket: WebSocket connection
        """
        try:
            # Extract override parameters
            direction = message.get("direction")
            signal_state = message.get("signal_state")
            duration = message.get("duration", 30)
            
            if not direction or not signal_state:
                await websocket.send_json({
                    "type": "override_error",
                    "message": "Missing direction or signal_state",
                    "timestamp": datetime.utcnow().isoformat()
                })
                return
            
            # Validate signal state
            valid_states = ["GREEN", "RED", "YELLOW"]
            if signal_state not in valid_states:
                await websocket.send_json({
                    "type": "override_error",
                    "message": f"Invalid signal state. Must be one of: {valid_states}",
                    "timestamp": datetime.utcnow().isoformat()
                })
                return
            
            # Create override message for Redis
            override_message = {
                "type": "manual_override",
                "intersection_id": intersection_id,
                "direction": direction,
                "signal_state": signal_state,
                "duration": duration,
                "client_id": client_id,
                "timestamp": datetime.utcnow().isoformat()
            }
            
            # Publish override to Redis (for ML model or simulation to process)
            await redis_service.publish(f"intersection_overrides:{intersection_id}", override_message)
            
            # Send confirmation to client
            await websocket.send_json({
                "type": "override_confirmed",
                "intersection_id": intersection_id,
                "direction": direction,
                "signal_state": signal_state,
                "duration": duration,
                "timestamp": datetime.utcnow().isoformat()
            })
            
            logger.info(f"Manual override processed: {direction} -> {signal_state} for {duration}s")
            
        except Exception as e:
            logger.error(f"Error handling manual override: {e}")
            await websocket.send_json({
                "type": "override_error",
                "message": "Error processing override request",
                "timestamp": datetime.utcnow().isoformat()
            })
    
    @app.get("/api/ws/status")
    async def websocket_status():
        """
        Get WebSocket service status and statistics.
        
        Returns:
            WebSocket service status information
        """
        try:
            stats = enhanced_websocket_manager.get_connection_stats()
            health = await enhanced_websocket_manager.health_check()
            
            return {
                "status": "operational",
                "connections": stats,
                "health": health,
                "timestamp": datetime.utcnow().isoformat()
            }
        except Exception as e:
            logger.error(f"Error getting WebSocket status: {e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.post("/api/ws/publish/{intersection_id}")
    async def publish_realtime_update(intersection_id: str, update_data: Dict[str, Any]):
        """
        Manually publish a realtime update for testing purposes.
        
        Args:
            intersection_id: The intersection ID
            update_data: The update data to publish
            
        Returns:
            Publication status
        """
        try:
            # Validate the update data
            if "realtime_status" in update_data:
                realtime_status = update_data["realtime_status"]
            else:
                # Extract realtime status from full data
                realtime_status = realtime_status_handler.extract_realtime_status_from_full_data(update_data)
            
            # Validate the realtime status
            if not realtime_status_handler.validate_realtime_status(realtime_status):
                raise HTTPException(status_code=400, detail="Invalid realtime status format")
            
            # Publish the update
            success = await enhanced_websocket_manager.publish_realtime_update(intersection_id, realtime_status)
            
            if success:
                return {
                    "status": "published",
                    "intersection_id": intersection_id,
                    "timestamp": datetime.utcnow().isoformat()
                }
            else:
                raise HTTPException(status_code=500, detail="Failed to publish update")
                
        except Exception as e:
            logger.error(f"Error publishing realtime update: {e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.get("/api/ws/intersections/{intersection_id}/status")
    async def get_intersection_realtime_status(intersection_id: str):
        """
        Get the current cached realtime status for an intersection.
        
        Args:
            intersection_id: The intersection ID
            
        Returns:
            Current realtime status or error
        """
        try:
            if intersection_id in enhanced_websocket_manager.cached_realtime_status:
                return {
                    "intersection_id": intersection_id,
                    "realtime_status": enhanced_websocket_manager.cached_realtime_status[intersection_id],
                    "timestamp": datetime.utcnow().isoformat(),
                    "cached": True
                }
            else:
                return {
                    "intersection_id": intersection_id,
                    "realtime_status": None,
                    "message": "No cached status available",
                    "timestamp": datetime.utcnow().isoformat(),
                    "cached": False
                }
        except Exception as e:
            logger.error(f"Error getting intersection status: {e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    # Startup event to initialize WebSocket services
    @app.on_event("startup")
    async def startup_websocket_services():
        """Initialize WebSocket and Redis services on startup."""
        try:
            # Connect to Redis
            await enhanced_websocket_manager.connect_redis()
            await redis_service.connect()
            logger.info("WebSocket services initialized successfully")
        except Exception as e:
            logger.error(f"Error initializing WebSocket services: {e}")
    
    # Shutdown event to clean up WebSocket services
    @app.on_event("shutdown")
    async def shutdown_websocket_services():
        """Clean up WebSocket and Redis services on shutdown."""
        try:
            await enhanced_websocket_manager.disconnect_redis()
            await redis_service.disconnect()
            logger.info("WebSocket services shut down successfully")
        except Exception as e:
            logger.error(f"Error shutting down WebSocket services: {e}")

# Utility function to integrate with existing simulation
async def publish_simulation_update(intersection_id: str, full_simulation_data: Dict[str, Any]):
    """
    Utility function to publish simulation updates to WebSocket clients.
    This should be called from your existing simulation or ML model.
    
    Args:
        intersection_id: The intersection ID
        full_simulation_data: Complete simulation data
    """
    try:
        # Extract realtime status from full data
        realtime_status = realtime_status_handler.extract_realtime_status_from_full_data(full_simulation_data)
        
        # Publish to WebSocket clients via Redis
        await enhanced_websocket_manager.publish_realtime_update(intersection_id, realtime_status)
        
        logger.debug(f"Published simulation update for intersection {intersection_id}")
        
    except Exception as e:
        logger.error(f"Error publishing simulation update: {e}")

# Export the setup function and utility
__all__ = ["setup_websocket_routes", "publish_simulation_update"]
