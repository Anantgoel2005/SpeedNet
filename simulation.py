"""Deterministic multi-node simulator for the SpeedNet local dashboard."""

import argparse
import itertools
import random
import time

import requests

SCENARIOS = (
    {"name": "Clear day", "rain": 1024, "vis": 800, "traffic": 10, "wind": 5, "is_night": False},
    {"name": "Windy night", "rain": 900, "vis": 600, "traffic": 15, "wind": 65, "is_night": True},
    {"name": "Monsoon", "rain": 200, "vis": 100, "traffic": 25, "wind": 40, "is_night": False},
)


def generate_payloads(scenario: dict, node_count: int, seed: int) -> list[dict]:
    # Determinism is intentional for reproducible simulation data; no secrets are generated.
    rng = random.Random(seed)  # nosec B311
    payloads = []
    for index in range(1, node_count + 1):
        payloads.append(
            {
                "id": f"Node_{index:02d}",
                "rain": max(0, min(1024, scenario["rain"] + rng.randint(-35, 35))),
                "vis": max(0, scenario["vis"] + rng.randint(-20, 20)),
                "traffic": max(0, scenario["traffic"] + rng.randint(-2, 2)),
                "wind": max(0, scenario["wind"] + rng.randint(-4, 4)),
                "is_night": scenario["is_night"],
            }
        )
    return payloads


def run(server_url: str, nodes: int, interval: float, cycles: int | None) -> None:
    scenarios = itertools.cycle(enumerate(SCENARIOS))
    completed = 0
    with requests.Session() as session:
        while cycles is None or completed < cycles:
            scenario_index, scenario = next(scenarios)
            for payload in generate_payloads(scenario, nodes, seed=completed + scenario_index):
                response = session.post(
                    f"{server_url.rstrip('/')}/api/update_sensor", json=payload, timeout=3
                )
                response.raise_for_status()
            status = session.get(f"{server_url.rstrip('/')}/api/status", timeout=3).json()
            print(
                f"{scenario['name']}: {status['active_node_count']} nodes, "
                f"zone limit {status['zone_speed']} km/h"
            )
            completed += 1
            if cycles is None or completed < cycles:
                time.sleep(interval)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--server", default="http://127.0.0.1:5000")
    parser.add_argument("--nodes", type=int, default=20)
    parser.add_argument("--interval", type=float, default=3.0)
    parser.add_argument("--cycles", type=int)
    args = parser.parse_args()
    if not 1 <= args.nodes <= 100:
        parser.error("--nodes must be between 1 and 100")
    run(args.server, args.nodes, args.interval, args.cycles)


if __name__ == "__main__":
    main()
