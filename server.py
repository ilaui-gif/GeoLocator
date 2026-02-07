from flask import Flask, jsonify, request
from flask_socketio import SocketIO
import requests
import os
from datetime import datetime

app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*")

# DEIN PASSWORT (ändere es hier, wenn du magst)
ACCESS_KEY = "meinadmin123"

def get_location(ip):
    try:
        # Nutzt eine kostenlose API für die Standortbestimmung
        response = requests.get(f"http://ip-api.com/json/{ip}").json()
        if response.get("status") == "success":
            return f"{response.get('city')}, {response.get('country')}"
        return "Unbekannter Standort"
    except:
        return "Standort-Fehler"

@app.route("/api/getip")
def get_ip():
    # Passwort-Check: Nur wenn ?key=meinadmin123 in der URL steht
    user_key = request.args.get('key')
    
    visitor_ip = request.headers.get('X-Forwarded-For', request.remote_addr)
    if visitor_ip and ',' in visitor_ip:
        visitor_ip = visitor_ip.split(',')[0].strip()

    if user_key != ACCESS_KEY:
        # Wenn das Passwort falsch ist, wird nichts ans Terminal gesendet
        return "Zugriff verweigert: Falscher Key.", 403

    # Standort abfragen
    location = get_location(visitor_ip)
    now = datetime.now().strftime("%H:%M:%S")

    # Daten ans Terminal senden
    socketio.emit('update_terminal', {
        'visitor': visitor_ip,
        'location': location,
        'time': now
    })

    return jsonify({
        "status": "Erkannt",
        "ip": visitor_ip,
        "ort": location
    })

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    socketio.run(app, host="0.0.0.0", port=port)