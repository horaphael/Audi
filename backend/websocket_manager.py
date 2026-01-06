"""
Gestionnaire WebSocket
Gère les connexions clients et le broadcast des données
"""

import json
import asyncio
import logging
from typing import List, Dict, Any

from fastapi import WebSocket

LOG = logging.getLogger("uvicorn")


class ConnectionManager:
    """Gère les connexions WebSocket."""
    
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self.client_count = 0
    
    async def connect(self, websocket: WebSocket):
        """Accepte une nouvelle connexion."""
        await websocket.accept()
        self.active_connections.append(websocket)
        self.client_count += 1
        LOG.info("🔌 Client connecté (total: %d)", len(self.active_connections))
    
    def disconnect(self, websocket: WebSocket):
        """Retire une connexion."""
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
            LOG.info("🔌 Client déconnecté (restant: %d)", len(self.active_connections))
    
    async def send_personal(self, websocket: WebSocket, data: Dict[str, Any]):
        """Envoie un message à un client spécifique."""
        try:
            await websocket.send_text(json.dumps(data))
        except Exception as e:
            LOG.debug("Erreur envoi: %s", e)
            self.disconnect(websocket)
    
    async def broadcast(self, data: Dict[str, Any]):
        """Envoie un message à tous les clients connectés."""
        if not self.active_connections:
            return
        
        message = json.dumps(data)
        dead_connections = []
        
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except Exception:
                dead_connections.append(connection)
        
        # Nettoyage des connexions mortes
        for dead in dead_connections:
            self.disconnect(dead)
    
    @property
    def count(self) -> int:
        """Nombre de clients connectés."""
        return len(self.active_connections)


# Instance globale
manager = ConnectionManager()
