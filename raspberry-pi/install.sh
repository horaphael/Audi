#!/bin/bash
# ═══════════════════════════════════════════════════════════════════════════════
# Installation Dashboard OBD2 sur Raspberry Pi
# Pour Audi A3 8V 1.6 TDI
# ═══════════════════════════════════════════════════════════════════════════════

set -e

echo "╔═══════════════════════════════════════════════════════════════╗"
echo "║     🚗 Installation Dashboard OBD2 - Audi A3 TDI              ║"
echo "╚═══════════════════════════════════════════════════════════════╝"

# Mise à jour système
echo "📦 Mise à jour du système..."
sudo apt update && sudo apt upgrade -y

# Installation des dépendances
echo "📦 Installation des dépendances..."
sudo apt install -y \
    python3 python3-pip python3-venv \
    chromium-browser \
    unclutter \
    git \
    bluetooth bluez bluez-tools \
    socat

# Création du dossier
echo "📁 Création du projet..."
mkdir -p ~/audi-dashboard
cd ~/audi-dashboard

# Copie des fichiers (à adapter selon ton transfert)
# Pour l'instant on clone depuis le dossier local ou tu copies manuellement

# Environnement Python
echo "🐍 Configuration Python..."
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install fastapi uvicorn python-dotenv obd

# Création du service systemd pour le backend
echo "⚙️ Configuration du service backend..."
sudo tee /etc/systemd/system/obd-dashboard.service > /dev/null << 'EOF'
[Unit]
Description=OBD2 Dashboard Backend
After=network.target bluetooth.target

[Service]
Type=simple
User=pi
WorkingDirectory=/home/pi/audi-dashboard
Environment="OBD_PORT=/dev/ttyUSB0"
Environment="SIMULATION=false"
Environment="POLL_INTERVAL=0.3"
ExecStart=/home/pi/audi-dashboard/.venv/bin/uvicorn backend.main:app --host 0.0.0.0 --port 8000
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

# Création du script de démarrage kiosk
echo "🖥️ Configuration du mode kiosk..."
mkdir -p ~/.config/autostart

tee ~/.config/autostart/dashboard-kiosk.desktop > /dev/null << 'EOF'
[Desktop Entry]
Type=Application
Name=OBD Dashboard Kiosk
Exec=/home/pi/audi-dashboard/start-kiosk.sh
X-GNOME-Autostart-enabled=true
EOF

# Script de démarrage kiosk
tee ~/audi-dashboard/start-kiosk.sh > /dev/null << 'EOF'
#!/bin/bash
# Attendre que le backend soit prêt
sleep 5

# Désactiver l'écran de veille
xset s off
xset -dpms
xset s noblank

# Cacher le curseur
unclutter -idle 0.5 -root &

# Lancer Chromium en mode kiosk
chromium-browser \
    --kiosk \
    --noerrdialogs \
    --disable-infobars \
    --disable-session-crashed-bubble \
    --disable-restore-session-state \
    --no-first-run \
    --start-fullscreen \
    --autoplay-policy=no-user-gesture-required \
    http://localhost:8000/dashboard
EOF

chmod +x ~/audi-dashboard/start-kiosk.sh

# Activer le service
echo "🚀 Activation du service..."
sudo systemctl daemon-reload
sudo systemctl enable obd-dashboard.service

# Configuration pour démarrage automatique sans login
echo "🔐 Configuration du démarrage automatique..."
sudo raspi-config nonint do_boot_behaviour B4  # Auto-login desktop

echo ""
echo "╔═══════════════════════════════════════════════════════════════╗"
echo "║                    ✅ Installation terminée !                  ║"
echo "╠═══════════════════════════════════════════════════════════════╣"
echo "║                                                               ║"
echo "║  Prochaines étapes :                                          ║"
echo "║                                                               ║"
echo "║  1. Copie tes fichiers backend/ et frontend/ dans :          ║"
echo "║     ~/audi-dashboard/                                         ║"
echo "║                                                               ║"
echo "║  2. Branche ton ELM327 USB sur le Raspberry Pi                ║"
echo "║                                                               ║"
echo "║  3. Redémarre : sudo reboot                                   ║"
echo "║                                                               ║"
echo "║  Le dashboard démarrera automatiquement en plein écran !      ║"
echo "║                                                               ║"
echo "╚═══════════════════════════════════════════════════════════════╝"
