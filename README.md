# Dashboard OBD2 (prototype)

Ce petit prototype permet de visualiser des paramètres moteur via une interface OBD-II (ELM327).

But
- Lire des PIDs OBD-II (RPM, vitesse, température, pression d'admission...) et pousser les valeurs en temps réel au navigateur.

Stack
- Backend : FastAPI (WebSocket) + python-obd
- Frontend : page HTML/JS simple (WebSocket + affichage)

Prérequis
- Interface OBD (ELM327) connectée au PC (USB / Bluetooth / WiFi) et exposant un device série (ex: `/dev/ttyUSB0`, `/dev/rfcomm0`) ou mappée en tty via socat.
- Python 3.10+ recommandé

Installation

1. Créez un environnement virtuel et installez les dépendances :

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Configurez le port de l'OBD (exemple) :

```bash
export OBD_PORT=/dev/ttyUSB0
```

Lancement

```bash
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

Ouvrez ensuite `frontend/index.html` (double-cliquez ou servez-la via un serveur statique) et elle se connectera automatiquement à `ws://localhost:8000/ws`.

Notes / astuces
- Si vous avez un ELM327 WiFi, vous pouvez utiliser `socat` pour créer un port série local pointant vers le socket TCP de l'appareil, ex :
  `socat -d -d pty,raw,echo=0,link=/tmp/elm0 TCP:192.168.0.10:35000`
  puis `export OBD_PORT=/tmp/elm0`.
- Certaines valeurs (température d'huile, pression turbo) ne sont pas des PIDs OBD standard universels; elles peuvent être disponibles via constructeurs (mode 01 PID spécifiques) ou via adaptateurs propriétaires. Le prototype est configurable pour ajouter des PIDs personnalisés.

Prochaines étapes recommandées
- Ajouter gestion des PIDs personnalisés
- Historique et graphiques
- Support Bluetooth direct et app mobile

