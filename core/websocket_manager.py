from typing import Dict, List, Optional
from fastapi import WebSocket
import json
import logging
from datetime import datetime  # <--- Add this line

logger = logging.getLogger(__name__)

class ConnectionManager:
    """Manage WebSocket connections."""
    
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self.connection_data: Dict[str, Dict] = {}
    
    async def connect(self, websocket: WebSocket, client_id: str, user_data: Optional[Dict] = None):
        """Accept and store a new WebSocket connection."""
        await websocket.accept()
        self.active_connections[client_id] = websocket
        self.connection_data[client_id] = {
            "user_data": user_data,
            "connected_at": datetime.utcnow()
        }
        logger.info(f"Client {client_id} connected")
    
    def disconnect(self, client_id: str):
        """Remove a disconnected client."""
        if client_id in self.active_connections:
            del self.active_connections[client_id]
        if client_id in self.connection_data:
            del self.connection_data[client_id]
        logger.info(f"Client {client_id} disconnected")
    
    async def send_message(self, client_id: str, message: dict):
        """Send a message to a specific client."""
        if client_id in self.active_connections:
            try:
                await self.active_connections[client_id].send_json(message)
            except Exception as e:
                logger.error(f"Error sending message to {client_id}: {e}")
                self.disconnect(client_id)
    
    async def broadcast(self, message: dict, exclude: Optional[List[str]] = None):
        """Broadcast a message to all connected clients."""
        exclude = exclude or []
        for client_id, connection in self.active_connections.items():
            if client_id not in exclude:
                try:
                    await connection.send_json(message)
                except Exception as e:
                    logger.error(f"Error broadcasting to {client_id}: {e}")
    
    async def broadcast_to_role(self, message: dict, role: str):
        """Broadcast to clients with a specific role."""
        for client_id, data in self.connection_data.items():
            if data.get("user_data", {}).get("role") == role:
                await self.send_message(client_id, message)
    
    async def close_all(self):
        """Close all connections."""
        for client_id in list(self.active_connections.keys()):
            try:
                await self.active_connections[client_id].close()
            except:
                pass
        self.active_connections.clear()
        self.connection_data.clear()
        logger.info("All WebSocket connections closed")

# Global instance
manager = ConnectionManager()