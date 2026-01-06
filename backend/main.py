"""
Dashboard OBD2 - Audi A3 8V 1.6 TDI (2013)
Point d'entrée principal de l'application FastAPI
"""

import asyncio
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import SIMULATION_MODE, POLL_INTERVAL, VEHICLE_STRING
from .simulator import simulator
from .obd_reader import obd_reader, OBD_AVAILABLE
from .websocket_manager import manager
from .routes import router, update_latest_values

# ══════════════════════════════════════════════════════════════════════════════
# Configuration logging
# ══════════════════════════════════════════════════════════════════════════════

LOG = logging.getLogger("uvicorn")

# ══════════════════════════════════════════════════════════════════════════════
# Application FastAPI
# ══════════════════════════════════════════════════════════════════════════════

app = FastAPI(
    title="Dashboard OBD2",
    description=f"Interface de monitoring moteur pour {VEHICLE_STRING}",
    version="1.0.0",
)

# CORS pour permettre l'accès depuis n'importe quelle origine
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inclusion des routes
app.include_router(router)

# ══════════════════════════════════════════════════════════════════════════════
# Boucle principale de lecture des données
# ══════════════════════════════════════════════════════════════════════════════

async def main_loop():
    """Boucle principale qui lit les données (OBD ou simulation) et les diffuse."""
    
    use_simulation = SIMULATION_MODE or not OBD_AVAILABLE
    
    # Tentative de connexion OBD si pas en mode simulation
    if not use_simulation:
        if obd_reader.connect():
            LOG.info("🔌 Mode OBD LIVE activé")
        else:
            LOG.warning("❌ Connexion OBD échouée → Mode simulation")
            use_simulation = True
    
    if use_simulation:
        LOG.info("🎮 Mode SIMULATION activé")
    
    # Boucle de lecture
    while True:
        try:
            # Lecture des valeurs
            if use_simulation:
                simulator.step(POLL_INTERVAL)
                snapshot = simulator.get_values()
                dpf_regen = simulator.dpf_regen
            else:
                snapshot = await obd_reader.read_values()
                dpf_regen = False
            
            # Mise à jour du stockage global
            update_latest_values(snapshot)
            
            # Broadcast aux clients WebSocket
            await manager.broadcast({
                "type": "update",
                "values": snapshot,
                "ts": asyncio.get_event_loop().time(),
                "dpf_regen": dpf_regen,
            })
            
        except Exception as e:
            LOG.exception("Erreur dans la boucle principale: %s", e)
        
        await asyncio.sleep(POLL_INTERVAL)

# ══════════════════════════════════════════════════════════════════════════════
# Événements de cycle de vie
# ══════════════════════════════════════════════════════════════════════════════

@app.on_event("startup")
async def startup():
    """Démarrage de l'application."""
    LOG.info("=" * 60)
    LOG.info("🚗 Dashboard OBD2 - %s", VEHICLE_STRING)
    LOG.info("=" * 60)
    asyncio.create_task(main_loop())


@app.on_event("shutdown")
async def shutdown():
    """Arrêt de l'application."""
    LOG.info("Arrêt du dashboard...")
    obd_reader.disconnect()
