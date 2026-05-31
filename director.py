import json
import time
import os

STATE_FILE = "world_state.json"

def set_highway_conditions(rain, vis, traffic, wind, is_night, description):
    state = {
        "global_rain": rain,
        "global_vis": vis,
        "base_traffic": traffic,
        "global_wind": wind,
        "is_night": is_night,
        "scenario": description
    }
    
    with open(STATE_FILE + ".tmp", "w") as f:
        json.dump(state, f)
    os.replace(STATE_FILE + ".tmp", STATE_FILE)
    
    print(f"🎬 SCENE: {description}")

def run_simulation_script():
    print("--- 🚦 SpeedNet Director Started ---")
    while True:
        # Scene 1: Clear Day
        set_highway_conditions(rain=1024, vis=800, traffic=10, wind=5, is_night=False, description="Clear Sunny Day")
        time.sleep(10)

        # Scene 2: Windy Night (New!)
        set_highway_conditions(rain=900, vis=600, traffic=15, wind=65, is_night=True, description="Gale Force Winds (Night)")
        time.sleep(10)

        # Scene 3: The Monsoon
        set_highway_conditions(rain=200, vis=100, traffic=25, wind=40, is_night=False, description="Heavy Monsoon Storm")
        time.sleep(10)

if __name__ == "__main__":
    run_simulation_script()