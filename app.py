import os
import time
import json
import requests
from flask import Flask, request, jsonify, render_template
from threading import Lock

app = Flask(__name__)
# Allow selecting default template via env var (for Render/Heroku)
app.config["TEMPLATE_ID"] = os.getenv("TEMPLATE_ID", "1")

log_lock = Lock()
LOG_FILE = "logs/locations.json"

os.makedirs("logs", exist_ok=True)
if not os.path.exists(LOG_FILE):
    with open(LOG_FILE, "w") as f:
        json.dump([], f)

def save_to_log(data):
    with log_lock:
        with open(LOG_FILE, "r+") as f:
            logs = json.load(f)
            logs.append(data)
            f.seek(0)
            json.dump(logs, f, indent=4)

@app.route("/")
def index():
    template_id = app.config.get("TEMPLATE_ID", "1")
    return render_template(f"template{template_id}.html")

@app.route("/save_location", methods=["POST"])
def save_location():
    data = request.get_json()
    location_type = data.get("type")
    client_ip = request.remote_addr

    if location_type == "geo":
        latitude = data.get("latitude")
        longitude = data.get("longitude")
        if latitude and longitude:
            location_data = {
                "type": "geo",
                "latitude": latitude,
                "longitude": longitude,
                "ip": client_ip,
                "timestamp": time.ctime()
            }
            save_to_log(location_data)
            return jsonify({"message": "Geo-based location saved"}), 200

    elif location_type == "ip":
        try:
            response = requests.get(f"http://ip-api.com/json/{client_ip}", timeout=5)
            ip_data = response.json()
            if ip_data["status"] == "success":
                location_data = {
                    "type": "ip",
                    "latitude": ip_data.get("lat"),
                    "longitude": ip_data.get("lon"),
                    "city": ip_data.get("city", "Unknown"),
                    "country": ip_data.get("country", "Unknown"),
                    "ip": client_ip,
                    "timestamp": time.ctime()
                }
                save_to_log(location_data)
                return jsonify({"message": "IP-based location saved"}), 200
        except Exception as e:
            return jsonify({"message": f"Error fetching IP geolocation: {str(e)}"}), 500

    return jsonify({"message": "Invalid data"}), 400
