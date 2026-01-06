"""
Lecteur OBD2
Gère la connexion et la lecture des données via ELM327
"""

import asyncio
import logging
from typing import Dict, Any, Optional

from .config import PARAMS, OBD_PORT

LOG = logging.getLogger("uvicorn")

# Import conditionnel de python-obd
try:
    import obd
    from obd import commands
    OBD_AVAILABLE = True
except Exception as e:
    LOG.warning("python-obd non disponible: %s", e)
    obd = None
    commands = None
    OBD_AVAILABLE = False


class OBDReader:
    """Gère la connexion OBD2 et la lecture des paramètres."""
    
    def __init__(self, port: Optional[str] = None):
        self.port = port or OBD_PORT
        self.connection = None
        self.connected = False
    
    def connect(self) -> bool:
        """Établit la connexion avec l'interface OBD."""
        if not OBD_AVAILABLE:
            LOG.warning("python-obd non disponible")
            return False
            
        try:
            if self.port:
                LOG.info("Connexion OBD sur %s", self.port)
                self.connection = obd.OBD(self.port, fast=False)
            else:
                LOG.info("Auto-détection OBD...")
                self.connection = obd.OBD(fast=False)
            
            if self.connection.is_connected():
                self.connected = True
                LOG.info("✅ Connexion OBD établie")
                return True
            else:
                LOG.warning("❌ Connexion OBD échouée")
                return False
                
        except Exception as e:
            LOG.exception("Erreur connexion OBD: %s", e)
            return False
    
    def disconnect(self):
        """Ferme la connexion OBD."""
        if self.connection:
            try:
                self.connection.close()
            except:
                pass
        self.connection = None
        self.connected = False
    
    async def read_values(self) -> Dict[str, Any]:
        """Lit toutes les valeurs des paramètres configurés."""
        if not self.connected or not self.connection:
            return {k: None for k in PARAMS}
        
        snapshot = {}
        
        for key, cfg in PARAMS.items():
            cmd_name = cfg.get("obd_cmd")
            
            if cmd_name is None:
                snapshot[key] = None
                continue
            
            cmd = getattr(commands, cmd_name, None)
            if cmd is None:
                snapshot[key] = None
                continue
            
            try:
                resp = await asyncio.to_thread(self.connection.query, cmd)
                
                if resp is None or resp.value is None:
                    val = None
                else:
                    # Extraction de la valeur numérique
                    try:
                        val = float(resp.value.magnitude)
                    except:
                        try:
                            val = float(resp.value)
                        except:
                            val = None
                    
                    # Transformations spécifiques
                    if val is not None:
                        transform = cfg.get("transform")
                        if transform == "boost":
                            val = max(0, (val - 100) / 100)  # kPa → bar relatif
                        elif transform == "kpa_to_bar":
                            val = val / 100
                        
                        val = round(val, 2)
                
                snapshot[key] = val
                
            except Exception as e:
                LOG.debug("Erreur lecture %s: %s", key, e)
                snapshot[key] = None
        
        return snapshot
    
    def get_status(self) -> Dict[str, Any]:
        """Retourne le statut de la connexion."""
        return {
            "available": OBD_AVAILABLE,
            "connected": self.connected,
            "port": self.port,
            "protocol": self.connection.protocol_name() if self.connected else None,
        }

    async def get_dtc(self) -> Dict[str, Any]:
        """Lit les codes défaut (DTC) du véhicule."""
        if not self.connected or not self.connection:
            return {"error": "Non connecté", "codes": []}
        
        result = {
            "mil_on": False,  # Voyant moteur
            "dtc_count": 0,
            "codes": [],
            "pending_codes": [],
            "freeze_frame": None
        }
        
        try:
            # Vérifier le statut du voyant moteur (MIL)
            status_cmd = getattr(commands, "STATUS", None)
            if status_cmd:
                resp = await asyncio.to_thread(self.connection.query, status_cmd)
                if resp and resp.value:
                    result["mil_on"] = getattr(resp.value, "MIL", False)
                    result["dtc_count"] = getattr(resp.value, "DTC_count", 0)
            
            # Lire les codes défaut confirmés
            dtc_cmd = getattr(commands, "GET_DTC", None)
            if dtc_cmd:
                resp = await asyncio.to_thread(self.connection.query, dtc_cmd)
                if resp and resp.value:
                    for code, desc in resp.value:
                        result["codes"].append({
                            "code": code,
                            "description": desc or self._get_dtc_description(code),
                            "severity": self._get_dtc_severity(code)
                        })
            
            # Lire les codes en attente (intermittents)
            pending_cmd = getattr(commands, "GET_CURRENT_DTC", None)
            if pending_cmd:
                resp = await asyncio.to_thread(self.connection.query, pending_cmd)
                if resp and resp.value:
                    for code, desc in resp.value:
                        result["pending_codes"].append({
                            "code": code,
                            "description": desc or self._get_dtc_description(code),
                            "severity": self._get_dtc_severity(code)
                        })
            
            LOG.info("🔍 Codes défaut lus: %d confirmés, %d en attente", 
                     len(result["codes"]), len(result["pending_codes"]))
            
        except Exception as e:
            LOG.exception("Erreur lecture DTC: %s", e)
            result["error"] = str(e)
        
        return result

    async def clear_dtc(self) -> Dict[str, Any]:
        """Efface les codes défaut et réinitialise le voyant moteur."""
        if not self.connected or not self.connection:
            return {"success": False, "error": "Non connecté"}
        
        try:
            clear_cmd = getattr(commands, "CLEAR_DTC", None)
            if clear_cmd:
                resp = await asyncio.to_thread(self.connection.query, clear_cmd)
                LOG.info("🗑️ Codes défaut effacés")
                return {"success": True, "message": "Codes défaut effacés"}
            else:
                return {"success": False, "error": "Commande non supportée"}
        except Exception as e:
            LOG.exception("Erreur effacement DTC: %s", e)
            return {"success": False, "error": str(e)}

    def _get_dtc_severity(self, code: str) -> str:
        """Détermine la sévérité d'un code défaut."""
        if not code:
            return "unknown"
        prefix = code[0].upper()
        if prefix == "P":
            # P0xxx = générique, P1xxx = constructeur
            if code[1] == "0":
                return "high"  # Code générique = souvent important
            return "medium"
        elif prefix == "C":
            return "medium"  # Châssis
        elif prefix == "B":
            return "low"  # Carrosserie
        elif prefix == "U":
            return "medium"  # Réseau
        return "unknown"

    def _get_dtc_description(self, code: str) -> str:
        """Descriptions des codes défaut courants."""
        dtc_descriptions = {
            # Moteur / Injection
            "P0100": "Capteur débit air (MAF) - dysfonctionnement",
            "P0101": "Capteur débit air (MAF) - plage/performance",
            "P0102": "Capteur débit air (MAF) - signal bas",
            "P0103": "Capteur débit air (MAF) - signal haut",
            "P0110": "Capteur température air admission - dysfonctionnement",
            "P0115": "Capteur température liquide refroidissement - dysfonctionnement",
            "P0120": "Capteur position papillon - dysfonctionnement",
            "P0130": "Sonde lambda (banc 1 capteur 1) - dysfonctionnement",
            "P0171": "Mélange trop pauvre (banc 1)",
            "P0172": "Mélange trop riche (banc 1)",
            "P0300": "Ratés d'allumage aléatoires détectés",
            "P0301": "Raté d'allumage cylindre 1",
            "P0302": "Raté d'allumage cylindre 2",
            "P0303": "Raté d'allumage cylindre 3",
            "P0304": "Raté d'allumage cylindre 4",
            "P0400": "Système EGR - dysfonctionnement",
            "P0401": "EGR - débit insuffisant",
            "P0402": "EGR - débit excessif",
            "P0420": "Catalyseur (banc 1) - efficacité insuffisante",
            "P0500": "Capteur vitesse véhicule - dysfonctionnement",
            # Diesel / Turbo
            "P0234": "Turbo - suralimentation excessive",
            "P0235": "Capteur pression turbo - dysfonctionnement",
            "P0299": "Turbo - sous-alimentation",
            "P2002": "Filtre à particules (FAP) - efficacité insuffisante",
            "P2463": "Filtre à particules (FAP) - accumulation de suie",
            # Injecteurs
            "P0200": "Circuit injecteur - dysfonctionnement",
            "P0201": "Injecteur cylindre 1 - circuit ouvert",
            "P0202": "Injecteur cylindre 2 - circuit ouvert",
            "P0203": "Injecteur cylindre 3 - circuit ouvert",
            "P0204": "Injecteur cylindre 4 - circuit ouvert",
        }
        return dtc_descriptions.get(code, "Description non disponible")


# Instance globale
obd_reader = OBDReader()
