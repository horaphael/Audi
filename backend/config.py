"""
Configuration et paramètres moteur
Audi A3 8V 1.6 TDI (2013)
"""

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# ══════════════════════════════════════════════════════════════════════════════
# Chemins
# ══════════════════════════════════════════════════════════════════════════════

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"

# ══════════════════════════════════════════════════════════════════════════════
# Configuration OBD
# ══════════════════════════════════════════════════════════════════════════════

OBD_PORT = os.getenv("OBD_PORT") or None
POLL_INTERVAL = float(os.getenv("POLL_INTERVAL", "0.5"))
SIMULATION_MODE = os.getenv("SIMULATION", "true").lower() in ("1", "true", "yes")

# ══════════════════════════════════════════════════════════════════════════════
# Véhicule
# ══════════════════════════════════════════════════════════════════════════════

VEHICLE = {
    "make": "Audi",
    "model": "A3",
    "variant": "8V",
    "engine": "1.6 TDI",
    "trim": "S-Line",
    "year": 2013,
    "engine_code": "EA288",
}

VEHICLE_STRING = f"{VEHICLE['make']} {VEHICLE['model']} {VEHICLE['variant']} {VEHICLE['engine']} ({VEHICLE['year']})"

# ══════════════════════════════════════════════════════════════════════════════
# Paramètres moteur (PIDs OBD2)
# ══════════════════════════════════════════════════════════════════════════════

PARAMS = {
    # --- Paramètres principaux ---
    "rpm": {
        "label": "Régime moteur",
        "unit": "tr/min",
        "min": 0, "max": 5500,
        "obd_cmd": "RPM",
        "category": "engine",
        "icon": "🔄",
    },
    "speed": {
        "label": "Vitesse",
        "unit": "km/h",
        "min": 0, "max": 220,
        "obd_cmd": "SPEED",
        "category": "vehicle",
        "icon": "🚗",
    },
    "engine_load": {
        "label": "Charge moteur",
        "unit": "%",
        "min": 0, "max": 100,
        "obd_cmd": "ENGINE_LOAD",
        "category": "engine",
        "icon": "📊",
    },
    "throttle_pos": {
        "label": "Position accélérateur",
        "unit": "%",
        "min": 0, "max": 100,
        "obd_cmd": "THROTTLE_POS",
        "category": "engine",
        "icon": "🦶",
    },

    # --- Températures ---
    "coolant_temp": {
        "label": "Temp. liquide refroid.",
        "unit": "°C",
        "min": -40, "max": 130,
        "obd_cmd": "COOLANT_TEMP",
        "category": "temp",
        "icon": "🌡️",
        "warning": 105,
        "critical": 115,
    },
    "oil_temp": {
        "label": "Temp. huile moteur",
        "unit": "°C",
        "min": -40, "max": 160,
        "obd_cmd": "OIL_TEMP",
        "category": "temp",
        "icon": "🛢️",
        "warning": 120,
        "critical": 140,
    },
    "intake_temp": {
        "label": "Temp. air admission",
        "unit": "°C",
        "min": -40, "max": 80,
        "obd_cmd": "INTAKE_TEMP",
        "category": "temp",
        "icon": "💨",
    },

    # --- Pressions (Turbo / Admission) ---
    "boost_pressure": {
        "label": "Pression Turbo",
        "unit": "bar",
        "min": 0, "max": 2.5,
        "obd_cmd": "INTAKE_PRESSURE",
        "category": "turbo",
        "icon": "🌀",
        "transform": "boost",
    },
    "intake_pressure": {
        "label": "Pression admission (MAP)",
        "unit": "kPa",
        "min": 0, "max": 255,
        "obd_cmd": "INTAKE_PRESSURE",
        "category": "turbo",
        "icon": "📈",
    },

    # --- Carburant ---
    "fuel_level": {
        "label": "Niveau carburant",
        "unit": "%",
        "min": 0, "max": 100,
        "obd_cmd": "FUEL_LEVEL",
        "category": "fuel",
        "icon": "⛽",
        "warning": 15,
    },
    "fuel_rail_pressure": {
        "label": "Pression rampe",
        "unit": "bar",
        "min": 0, "max": 2000,
        "obd_cmd": "FUEL_RAIL_PRESSURE_DIRECT",
        "category": "fuel",
        "icon": "💉",
        "transform": "kpa_to_bar",
    },

    # --- Diesel / FAP ---
    "exhaust_temp": {
        "label": "Temp. échappement",
        "unit": "°C",
        "min": 0, "max": 900,
        "obd_cmd": None,  # propriétaire VAG
        "category": "exhaust",
        "icon": "🔥",
    },
    "dpf_temp": {
        "label": "Temp. FAP",
        "unit": "°C",
        "min": 0, "max": 700,
        "obd_cmd": None,  # propriétaire VAG
        "category": "exhaust",
        "icon": "🧱",
        "note": "Régénération active si > 550°C",
    },

    # --- Air ---
    "maf": {
        "label": "Débit air (MAF)",
        "unit": "g/s",
        "min": 0, "max": 200,
        "obd_cmd": "MAF",
        "category": "air",
        "icon": "🌬️",
    },

    # --- Électrique ---
    "battery_voltage": {
        "label": "Tension batterie",
        "unit": "V",
        "min": 10, "max": 15,
        "obd_cmd": "ELM_VOLTAGE",
        "category": "electrical",
        "icon": "🔋",
        "warning_low": 11.5,
    },
}
