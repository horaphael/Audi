"""
Simulateur moteur diesel turbo
Simule un comportement réaliste pour tests sans OBD
"""

import random
from typing import Dict

from .config import PARAMS


class DieselSimulator:
    """Simule un trajet réaliste avec un 1.6 TDI."""

    def __init__(self):
        self.t = 0.0
        self.phase = "cold_idle"  # cold_idle, warmup, idle, accel, cruise, decel
        self.phase_time = 0.0
        
        # État moteur
        self.rpm = 0
        self.speed = 0
        self.throttle = 0
        self.coolant = 15  # démarre à froid
        self.oil_temp = 12
        self.fuel_level = random.uniform(35, 85)
        self.engine_on = False
        self.dpf_regen = False
        
    def start_engine(self):
        """Démarre le moteur."""
        self.engine_on = True
        self.rpm = 1100  # démarrage diesel
        self.phase = "cold_idle"
        self.phase_time = 0

    def step(self, dt: float = 0.5):
        """Avance la simulation d'un pas de temps."""
        if not self.engine_on:
            if self.t > 2:
                self.start_engine()
            self.t += dt
            return

        self.t += dt
        self.phase_time += dt

        # Transitions de phase réalistes
        self._update_phase()
        
        # Évolution des paramètres
        self._update_engine_params(dt)
        
        # Températures
        self._update_temperatures(dt)
        
        # Régénération FAP aléatoire
        self._update_dpf()
        
        # Consommation carburant
        self._update_fuel()

    def _update_phase(self):
        """Gère les transitions entre phases de conduite."""
        if self.phase == "cold_idle":
            if self.coolant > 40:
                self.phase = "warmup"
                self.phase_time = 0
        elif self.phase == "warmup":
            if self.coolant > 70 and self.phase_time > 5:
                self.phase = "idle"
                self.phase_time = 0
        elif self.phase == "idle":
            if self.phase_time > random.uniform(3, 8):
                self.phase = "accel"
                self.phase_time = 0
        elif self.phase == "accel":
            if self.speed > random.uniform(40, 100):
                self.phase = "cruise"
                self.phase_time = 0
        elif self.phase == "cruise":
            if self.phase_time > random.uniform(8, 25):
                self.phase = random.choice(["decel", "accel"])
                self.phase_time = 0
        elif self.phase == "decel":
            if self.speed < 10:
                self.phase = "idle"
                self.phase_time = 0

    def _update_engine_params(self, dt: float):
        """Met à jour RPM, vitesse, accélérateur."""
        noise = lambda scale=1: random.gauss(0, scale)

        if self.phase in ("cold_idle", "idle"):
            target_rpm = 830 if self.coolant > 50 else 950
            self.rpm += (target_rpm - self.rpm) * 0.1 + noise(8)
            self.rpm = max(780, min(1050, self.rpm))
            self.speed = max(0, self.speed - 1.5)
            self.throttle = max(0, min(18, self.throttle * 0.9 + noise(2)))
            
        elif self.phase == "warmup":
            self.rpm = max(800, min(1200, self.rpm + noise(15)))
            self.speed = max(0, min(30, self.speed + noise(2)))
            self.throttle = max(10, min(30, self.throttle + noise(3)))
            
        elif self.phase == "accel":
            self.throttle = min(95, self.throttle + random.uniform(3, 12))
            target_rpm = min(4200, 1500 + self.speed * 25)
            self.rpm += (target_rpm - self.rpm) * 0.15 + random.uniform(30, 80)
            self.rpm = min(4500, self.rpm)
            self.speed = min(175, self.speed + random.uniform(1.5, 4))
            
        elif self.phase == "cruise":
            cruise_rpm = 1600 + (self.speed / 130) * 1200
            self.rpm += (cruise_rpm - self.rpm) * 0.1 + noise(20)
            self.speed += noise(1.5)
            self.speed = max(30, min(160, self.speed))
            self.throttle += (30 - self.throttle) * 0.1 + noise(2)
            self.throttle = max(15, min(50, self.throttle))
            
        elif self.phase == "decel":
            self.throttle = max(0, self.throttle - random.uniform(5, 15))
            self.rpm = max(850, self.rpm - random.uniform(40, 120))
            self.speed = max(0, self.speed - random.uniform(2, 5))

    def _update_temperatures(self, dt: float):
        """Met à jour les températures moteur."""
        noise = lambda scale=1: random.gauss(0, scale)
        
        if self.phase == "cold_idle":
            rate = 0.08
        elif self.phase in ("accel", "cruise"):
            rate = 0.15
        else:
            rate = 0.1
            
        target_coolant = 88 + (self.throttle / 100) * 8
        self.coolant += (target_coolant - self.coolant) * rate * dt + noise(0.2)
        self.coolant = max(-10, min(118, self.coolant))

        target_oil = 92 + (self.throttle / 100) * 15 + (self.rpm / 4500) * 10
        self.oil_temp += (target_oil - self.oil_temp) * 0.03 * dt + noise(0.15)
        self.oil_temp = max(-10, min(135, self.oil_temp))

    def _update_dpf(self):
        """Simule la régénération FAP."""
        if self.t > 300 and random.random() < 0.001:
            self.dpf_regen = True
        if self.dpf_regen and random.random() < 0.01:
            self.dpf_regen = False

    def _update_fuel(self):
        """Simule la consommation de carburant."""
        consumption = (self.throttle / 100) * 0.003 + (self.rpm / 4500) * 0.001
        self.fuel_level = max(0, self.fuel_level - consumption)

    def get_values(self) -> Dict[str, float]:
        """Retourne un snapshot de toutes les valeurs simulées."""
        if not self.engine_on:
            return {k: 0 if k != "fuel_level" else self.fuel_level for k in PARAMS}

        noise = lambda s=1: random.gauss(0, s)
        
        # Calculs dérivés
        load = (self.throttle / 100) * 0.6 + (self.rpm / 4500) * 0.4
        load = min(100, max(0, load * 100 + noise(2)))

        intake_kpa = 100 + (self.throttle / 100) * 150 * (self.rpm / 2500) + noise(3)
        intake_kpa = max(20, min(250, intake_kpa))
        
        boost_bar = max(0, (intake_kpa - 100) / 100)
        
        rail_pressure = 350 + (self.throttle / 100) * 1200 + (self.rpm / 4500) * 300 + noise(20)
        
        maf = 3 + (self.throttle / 100) * 80 + (self.rpm / 4500) * 40 + noise(2)
        
        intake_temp = 20 + (self.rpm / 4500) * 25 + (boost_bar) * 15 + noise(1)
        
        exhaust_temp = 120 + (self.rpm / 4500) * 350 + (self.throttle / 100) * 150 + noise(8)
        
        dpf_base = 180 + (self.rpm / 4500) * 250 + (self.throttle / 100) * 100
        dpf_temp = dpf_base + (350 if self.dpf_regen else 0) + noise(10)
        
        battery = 12.4 + (1.4 if self.rpm > 900 else 0) + noise(0.05)

        return {
            "rpm": round(self.rpm),
            "speed": round(self.speed),
            "engine_load": round(load, 1),
            "throttle_pos": round(self.throttle, 1),
            "coolant_temp": round(self.coolant, 1),
            "oil_temp": round(self.oil_temp, 1),
            "intake_temp": round(intake_temp, 1),
            "boost_pressure": round(boost_bar, 2),
            "intake_pressure": round(intake_kpa),
            "fuel_level": round(self.fuel_level, 1),
            "fuel_rail_pressure": round(rail_pressure),
            "exhaust_temp": round(exhaust_temp),
            "dpf_temp": round(dpf_temp),
            "maf": round(maf, 1),
            "battery_voltage": round(battery, 2),
        }


# Instance globale du simulateur
simulator = DieselSimulator()
