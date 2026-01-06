"""
Backend Dashboard OBD2
Audi A3 8V 1.6 TDI
"""

from .main import app
from .config import PARAMS, VEHICLE, VEHICLE_STRING
from .simulator import simulator, DieselSimulator
from .obd_reader import obd_reader, OBDReader
from .websocket_manager import manager, ConnectionManager

__all__ = [
    "app",
    "PARAMS",
    "VEHICLE",
    "VEHICLE_STRING",
    "simulator",
    "DieselSimulator",
    "obd_reader",
    "OBDReader",
    "manager",
    "ConnectionManager",
]
