# 🚦 SpeedNet — Fog-Computing Dynamic Speed Limit System

SpeedNet is a simulated **fog-computing IoT system** that dynamically adjusts highway speed limits in real time based on live environmental sensor data. Multiple distributed sensor nodes report conditions independently to a central server, which computes safe speed limits per node and enforces a zone-wide limit across the network.

![Dashboard Preview](https://img.shields.io/badge/dashboard-live-brightgreen) ![Python](https://img.shields.io/badge/python-3.10%2B-blue) ![Flask](https://img.shields.io/badge/flask-3.0-lightgrey) ![License](https://img.shields.io/badge/license-MIT-green)

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    DIRECTOR (director.py)                │
│         Writes global world state to JSON file          │
│    (clear day → gale-force night → monsoon, repeat)     │
└──────────────────────┬──────────────────────────────────┘
                       │ shared world_state.json
         ┌─────────────┼─────────────┐
         ▼             ▼             ▼
    [Node_01]     [Node_02]  ...  [Node_20]       ← node_sim.py (×N)
  reads state   reads state       reads state
  adds noise    adds noise        adds noise
         │             │             │
         └─────────────┼─────────────┘
                       │ HTTP POST /api/update_sensor
                       ▼
            ┌──────────────────┐
            │   SERVER         │  ← server.py (Flask)
            │  speed_logic.py  │
            │  computes limit  │
            │  stores per node │
            └────────┬─────────┘
                     │
                     ▼
            http://localhost:5000
            Live Dashboard (auto-refreshes every 2s)
```

**Zone speed** = `min(speed_limit across all active nodes)` — the most constrained node sets the limit for the whole zone.

---

## ⚙️ Speed Limit Algorithm

The algorithm in `speed_logic.py` fuses 5 sensor inputs and applies cascading penalties:

| Factor | Condition | Penalty |
|---|---|---|
| **Time of day** | Night | Base speed 80 km/h (vs 100 daytime) |
| **Wind** | > 60 km/h (gale) | −30 km/h |
| **Wind** | > 30 km/h (strong) | −10 km/h |
| **Rain** | < 300 (heavy) | −30 km/h |
| **Rain** | < 700 (light) | −10 km/h |
| **Visibility** | < 50 m (fog) | −40 km/h |
| **Visibility** | < 200 m (mist) | −20 km/h |
| **Traffic** | > 50 vehicles/min | Hard cap: 40 km/h |
| **Traffic** | > 30 vehicles/min | Cap: 60 km/h |
| **Safety floor** | Always | Min 20 km/h |

---

## 🚀 Getting Started

### Prerequisites
- Python 3.10+
- pip

### Installation

```bash
git clone https://github.com/Anantgoel2005/SpeedNet.git
cd SpeedNet
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate

pip install -r requirements.txt
```

### Running the System

You need **three terminal windows** (or use the provided `.bat` files on Windows):

**Terminal 1 — Start the server:**
```bash
python server.py
```
The dashboard will be live at [http://localhost:5000](http://localhost:5000)

**Terminal 2 — Start the scenario director:**
```bash
python director.py
```
This cycles through weather scenarios every 10 seconds (clear day → gale-force night → monsoon).

**Terminal 3 — Launch sensor nodes:**

*Windows (launches 20 nodes minimised):*
```bash
launch_nodes.bat
```

*Any OS (manually launch N nodes):*
```bash
python node_sim.py Node_01
python node_sim.py Node_02
# ... repeat for as many nodes as you want
```

**To stop all nodes (Windows):**
```bash
kill_nodes.bat
```

---

## 📁 Project Structure

```
SpeedNet/
├── server.py          # Flask REST API + dashboard route
├── speed_logic.py     # Multi-factor speed limit algorithm
├── node_sim.py        # Sensor node simulator (run multiple instances)
├── director.py        # Scenario scripting — controls global world state
├── launch_nodes.bat   # Windows: launches 20 nodes in minimised windows
├── kill_nodes.bat     # Windows: kills all node processes
├── requirements.txt   # Python dependencies
└── templates/
    └── dashboard.html # Live web dashboard (auto-refreshes every 2s)
```

---

## 🌐 API Reference

### `POST /api/update_sensor`

Called by each sensor node every 2 seconds.

**Request body (JSON):**
```json
{
  "id": "Node_01",
  "rain": 850,
  "vis": 750,
  "traffic": 12,
  "wind": 15,
  "is_night": false
}
```

| Field | Type | Description |
|---|---|---|
| `id` | string | Unique node identifier |
| `rain` | int | 0 (soaking wet) → 1024 (bone dry) |
| `vis` | int | Visibility in metres |
| `traffic` | int | Vehicles per minute |
| `wind` | int | Wind speed in km/h |
| `is_night` | bool | `true` if night-time conditions |

**Response:**
```json
{ "status": "success", "new_limit": 90 }
```

### `GET /`
Returns the live dashboard showing all active nodes and the current zone speed limit.

---

## 💡 How to Add a Real Sensor Node

The node API is intentionally simple — any device that can make HTTP POST requests can join the network. For example, on an **ESP32** or **Raspberry Pi**:

```python
import urequests  # MicroPython (ESP32)
import ujson

payload = {
    "id": "ESP32_Node_01",
    "rain": read_rain_sensor(),
    "vis": read_visibility_sensor(),
    "traffic": count_vehicles(),
    "wind": read_anemometer(),
    "is_night": check_ldr()
}
urequests.post("http://<server-ip>:5000/api/update_sensor",
               json=payload)
```

---

## 📄 License

MIT License — free to use, modify, and distribute.
