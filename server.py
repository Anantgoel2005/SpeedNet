from flask import Flask, request, jsonify, render_template
from speed_logic import calculate_safe_speed
import datetime

app = Flask(__name__)
node_store = {}

@app.route('/api/update_sensor', methods=['POST'])
def receive_data():
    try:
        data = request.json
        
        # Calculate speed with NEW parameters
        safe_speed = calculate_safe_speed(
            rain=data.get('rain'), 
            visibility=data.get('vis'), 
            traffic=data.get('traffic'),
            wind_speed=data.get('wind', 0),       # New
            is_night=data.get('is_night', False)  # New
        )
        
        node_store[data.get('id')] = {
            "speed_limit": safe_speed,
            "rain": data.get('rain'),
            "vis": data.get('vis'),
            "traffic": data.get('traffic'),
            "wind": data.get('wind', 0),          # Store Wind
            "is_night": data.get('is_night', False), # Store Time
            "last_seen": datetime.datetime.now().strftime("%H:%M:%S")
        }
        return jsonify({"status": "success", "new_limit": safe_speed}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route('/')
def dashboard():
    sorted_nodes = dict(sorted(node_store.items()))
    if len(node_store) > 0:
        final_zone_speed = min([d['speed_limit'] for d in node_store.values()])
    else:
        final_zone_speed = 100
    return render_template('dashboard.html', nodes=sorted_nodes, zone_speed=final_zone_speed)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)