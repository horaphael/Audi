# Configuration Raspberry Pi pour Dashboard OBD2 Audi

## Matériel recommandé

### Raspberry Pi
- **Raspberry Pi 4 Model B (2GB)** - ~45€
- **Raspberry Pi 5 (4GB)** - ~70€ (plus rapide, recommandé)

### Écran tactile
- **Officiel Raspberry Pi 7"** - ~70€ (qualité, intégration parfaite)
- **Waveshare 7" HDMI** - ~50€ (bon rapport qualité/prix)
- **Waveshare 10.1" HDMI** - ~80€ (plus grand, meilleure visibilité)

### Alimentation voiture
- **Convertisseur DC-DC 12V → 5V 3A USB-C** - ~15€
  - Exemple: "Buck Converter 12V to 5V USB-C 3A"
- **Avec protection allumage** (coupe quand voiture éteinte) - ~25€

### Câblage
```
Batterie 12V ──► Convertisseur 12V→5V ──► Raspberry Pi (USB-C)
                       │
                       └──► Écran (si alimentation séparée)

Prise OBD2 ──► ELM327 USB ──► Raspberry Pi (USB-A)
```

## Installation

### 1. Préparer la carte SD
```bash
# Télécharge Raspberry Pi Imager
# Choisis: Raspberry Pi OS (64-bit) Desktop
# Configure: 
#   - Hostname: audi-dashboard
#   - Username: pi
#   - Password: (ton choix)
#   - WiFi: (ton réseau pour config initiale)
#   - SSH: Activé
```

### 2. Premier démarrage
```bash
# Connecte-toi en SSH ou directement
ssh pi@audi-dashboard.local

# Clone ou copie le projet
git clone https://github.com/ton-repo/audi-dashboard.git ~/audi-dashboard
# OU copie depuis ton PC:
scp -r /home/raphael/audi/* pi@audi-dashboard.local:~/audi-dashboard/
```

### 3. Lance l'installation
```bash
cd ~/audi-dashboard/raspberry-pi
chmod +x install.sh
./install.sh
```

### 4. Redémarre
```bash
sudo reboot
```

## Montage dans la voiture

### Emplacement recommandé pour A3 8V

```
┌─────────────────────────────────────────────────────────────┐
│                    TABLEAU DE BORD                          │
│                                                             │
│   ┌─────────┐          ┌───────────────────┐               │
│   │ Compteur│          │   Écran MMI       │               │
│   │  (OEM)  │          │   (existant)      │               │
│   └─────────┘          └───────────────────┘               │
│                                                             │
│              ┌─────────────────────────┐                    │
│              │  📱 ÉCRAN DASHBOARD     │ ← Support ventouse │
│              │     (Raspberry Pi)      │   ou tableau bord  │
│              └─────────────────────────┘                    │
│                                                             │
│   ┌──────────────────────────────────────────────────────┐ │
│   │                   Console centrale                    │ │
│   └──────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘

SOUS LE SIÈGE CONDUCTEUR:
┌─────────────────────────────┐
│  🍓 Raspberry Pi            │
│  🔌 Convertisseur 12V→5V    │
│  🔌 ELM327 USB              │
└─────────────────────────────┘
```

### Options de montage écran

1. **Support ventouse** (~15€) - Amovible, pas de modification
2. **Support grille aération** (~10€) - Discret
3. **Intégration tableau de bord** - Nécessite découpe, plus pro
4. **Remplacement écran MMI** - Complexe mais intégré

## Démarrage automatique avec la voiture

### Option 1: Alimentation permanente (simple)
- Branche sur prise 12V toujours alimentée
- Le Pi démarre quand tu mets le contact
- ⚠️ Peut vider la batterie si voiture stationnée longtemps

### Option 2: Avec détection contact (recommandé)
```
ACC (12V quand contact) ──► Relay ──► Convertisseur ──► Raspberry Pi
```
- Le Pi démarre uniquement quand le contact est mis
- S'éteint proprement quand tu coupes le contact

### Option 3: UPS pour Pi (pro)
- **PiJuice** ou **UPS HAT** (~30-50€)
- Permet un arrêt propre du système
- Évite corruption carte SD

## Dépannage

### Le dashboard ne démarre pas
```bash
# Vérifie le service backend
sudo systemctl status obd-dashboard.service
sudo journalctl -u obd-dashboard.service -f

# Vérifie que l'ELM327 est détecté
ls /dev/ttyUSB*
```

### Pas de données OBD
```bash
# Test manuel de connexion OBD
source ~/audi-dashboard/.venv/bin/activate
python -c "import obd; c = obd.OBD('/dev/ttyUSB0'); print(c.status())"
```

### Écran noir
```bash
# Vérifie Chromium
DISPLAY=:0 chromium-browser --kiosk http://localhost:8000/dashboard
```
