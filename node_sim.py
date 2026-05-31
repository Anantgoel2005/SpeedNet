import requests
import time
import random
import sys
import json
import os

node_id = sys.argv[1] if len(sys.argv) > 1 else "Node_01"
url = "http://127.0.0.1:5000/api/update_sensor"
STATE_FILE = "world_state.json"
bias_rain = random.randint(-50, 50)

print(f"--- {node_id} Online ---")

while True:
    try:
        if os.path.exists(STATE_FILE):
            with open(STATE_FILE, "r") as f:
                world = json.load(f)
        else:
            world = {"global_rain": 1024, "global_vis": 800, "base_traffic": 10, "global_wind": 0, "is_night": False}
    except: pass

    # Apply some noise to make it realistic
    payload = {
        "id": node_id,
        "rain": max(0, min(1024, world.get("global_rain", 1024) + bias_rain + random.randint(-10, 10))),
        "vis": world.get("global_vis", 800) + random.randint(-20, 20),
        "traffic": max(0, world.get("base_traffic", 10) + random.randint(-2, 2)),
        "wind": world.get("global_wind", 0) + random.randint(-5, 5),
        "is_night": world.get("is_night", False)
    }

    try:
        requests.post(url, json=payload)
    except: pass
    time.sleep(2)