"""
Routes API FastAPI
"""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse, FileResponse

from .config import PARAMS, VEHICLE_STRING, FRONTEND_DIR, SIMULATION_MODE
from .websocket_manager import manager
from .obd_reader import obd_reader, OBD_AVAILABLE

router = APIRouter()

# Stockage des dernières valeurs
latest_values = {}


def update_latest_values(values: dict):
    """Met à jour les dernières valeurs (appelé depuis main_loop)."""
    global latest_values
    latest_values = values


def get_latest_values() -> dict:
    """Retourne les dernières valeurs."""
    return latest_values


# ══════════════════════════════════════════════════════════════════════════════
# Routes HTTP
# ══════════════════════════════════════════════════════════════════════════════

@router.get("/")
async def root():
    """Page d'accueil du backend."""
    return HTMLResponse(f"""
<!DOCTYPE html>
<html>
<head>
    <title>OBD2 Dashboard - Backend</title>
    <style>
        body {{
            font-family: system-ui, sans-serif;
            padding: 2rem;
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            color: #eee;
            min-height: 100vh;
        }}
        .container {{ max-width: 600px; margin: 0 auto; }}
        h1 {{ color: #00d4ff; }}
        a {{ color: #00d4ff; text-decoration: none; }}
        a:hover {{ text-decoration: underline; }}
        .card {{
            background: rgba(255,255,255,0.05);
            border: 1px solid rgba(255,255,255,0.1);
            border-radius: 12px;
            padding: 1.5rem;
            margin: 1rem 0;
        }}
        code {{
            background: rgba(0,212,255,0.1);
            padding: 0.2rem 0.5rem;
            border-radius: 4px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>🚗 Dashboard OBD2</h1>
        <h2>{VEHICLE_STRING}</h2>
        
        <div class="card">
            <h3>👉 Accéder au Dashboard</h3>
            <p><a href="/dashboard" style="font-size: 1.3em;"><strong>Ouvrir le Dashboard</strong></a></p>
        </div>
        
        <div class="card">
            <h3>📡 API</h3>
            <p>WebSocket: <code>ws://localhost:8000/ws</code></p>
            <p>
                <a href="/health">/health</a> | 
                <a href="/params">/params</a> |
                <a href="/status">/status</a>
            </p>
        </div>
        
        <div class="card">
            <h3>ℹ️ Mode</h3>
            <p>{"🎮 Simulation" if SIMULATION_MODE or not OBD_AVAILABLE else "🔌 OBD Live"}</p>
        </div>
    </div>
</body>
</html>
    """)


@router.get("/dashboard")
async def dashboard():
    """Sert le frontend directement."""
    index_file = FRONTEND_DIR / "index.html"
    if index_file.exists():
        return FileResponse(index_file, media_type="text/html")
    return HTMLResponse(
        "<h1>Frontend non trouvé</h1><p>Placez index.html dans /frontend/</p>",
        status_code=404
    )


@router.get("/dtc")
async def dtc_page():
    """Page des codes défaut."""
    dtc_file = FRONTEND_DIR / "dtc.html"
    if dtc_file.exists():
        return FileResponse(dtc_file, media_type="text/html")
    return HTMLResponse(
        "<h1>Page non trouvée</h1>",
        status_code=404
    )


@router.get("/health")
async def health():
    """État de santé du backend."""
    return {
        "status": "ok",
        "simulation": SIMULATION_MODE or not OBD_AVAILABLE,
        "vehicle": VEHICLE_STRING,
        "clients": manager.count,
    }


@router.get("/params")
async def get_params():
    """Retourne la configuration des paramètres."""
    return PARAMS


@router.get("/status")
async def status():
    """État détaillé du système."""
    return {
        "obd": obd_reader.get_status(),
        "simulation": SIMULATION_MODE or not OBD_AVAILABLE,
        "vehicle": VEHICLE_STRING,
        "clients": manager.count,
        "latest_values": latest_values,
    }


# ══════════════════════════════════════════════════════════════════════════════
# WebSocket
# ══════════════════════════════════════════════════════════════════════════════
# Routes Codes Défaut (DTC)
# ══════════════════════════════════════════════════════════════════════════════

@router.get("/api/dtc")
async def get_dtc():
    """Lit les codes défaut du véhicule."""
    if SIMULATION_MODE or not OBD_AVAILABLE:
        # Mode simulation : retourner des données de test
        return {
            "simulation": True,
            "mil_on": True,
            "dtc_count": 2,
            "codes": [
                {"code": "P0401", "description": "EGR - débit insuffisant", "severity": "high"},
                {"code": "P2463", "description": "Filtre à particules (FAP) - accumulation de suie", "severity": "medium"}
            ],
            "pending_codes": [
                {"code": "P0171", "description": "Mélange trop pauvre (banc 1)", "severity": "medium"}
            ]
        }
    
    return await obd_reader.get_dtc()


@router.post("/api/dtc/clear")
async def clear_dtc():
    """Efface les codes défaut et réinitialise le voyant moteur."""
    if SIMULATION_MODE or not OBD_AVAILABLE:
        return {"success": True, "message": "Codes effacés (simulation)", "simulation": True}
    
    return await obd_reader.clear_dtc()


# ══════════════════════════════════════════════════════════════════════════════
# WebSocket
# ══════════════════════════════════════════════════════════════════════════════

@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """Endpoint WebSocket pour les données en temps réel."""
    await manager.connect(websocket)
    
    try:
        # Envoi initial
        await manager.send_personal(websocket, {
            "type": "init",
            "params": PARAMS,
            "values": latest_values,
            "simulation": SIMULATION_MODE or not OBD_AVAILABLE,
            "vehicle": VEHICLE_STRING,
        })
        
        # Maintien de la connexion
        while True:
            # On peut recevoir des commandes du client ici si besoin
            try:
                data = await websocket.receive_text()
                # Traitement des commandes client (futur)
            except:
                await asyncio.sleep(30)
                
    except WebSocketDisconnect:
        manager.disconnect(websocket)


import asyncio  # Import nécessaire pour le websocket
