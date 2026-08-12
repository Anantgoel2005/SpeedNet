"""Flask API and local dashboard for the SpeedNet simulation."""

import os
import re
import threading
import time
from dataclasses import asdict, dataclass
from datetime import datetime, timezone

from flask import Flask, jsonify, render_template, request

from speed_logic import calculate_speed_decision

NODE_ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]{1,32}$")


@dataclass(frozen=True)
class SensorReading:
    node_id: str
    rain: int
    visibility: int
    traffic: int
    wind: int
    is_night: bool

    @classmethod
    def from_json(cls, data: object) -> "SensorReading":
        if not isinstance(data, dict):
            raise ValueError("request body must be a JSON object")
        node_id = data.get("id")
        if not isinstance(node_id, str) or not NODE_ID_PATTERN.fullmatch(node_id):
            raise ValueError("id must contain 1-32 letters, numbers, underscores, or hyphens")

        values = {}
        for field, source, minimum, maximum in (
            ("rain", "rain", 0, 1024),
            ("visibility", "vis", 0, 5000),
            ("traffic", "traffic", 0, 300),
            ("wind", "wind", 0, 250),
        ):
            value = data.get(source)
            if isinstance(value, bool) or not isinstance(value, int):
                raise ValueError(f"{source} must be an integer")
            if not minimum <= value <= maximum:
                raise ValueError(f"{source} must be between {minimum} and {maximum}")
            values[field] = value
        if not isinstance(data.get("is_night"), bool):
            raise ValueError("is_night must be a boolean")
        return cls(node_id=node_id, is_night=data["is_night"], **values)


class NodeRegistry:
    """Thread-safe in-memory registry with monotonic stale-node expiry."""

    def __init__(self, stale_after_seconds: float = 8.0, clock=time.monotonic):
        self.stale_after_seconds = stale_after_seconds
        self.clock = clock
        self._nodes: dict[str, dict] = {}
        self._lock = threading.Lock()

    def update(self, reading: SensorReading) -> dict:
        decision = calculate_speed_decision(
            reading.rain,
            reading.visibility,
            reading.traffic,
            reading.wind,
            reading.is_night,
        )
        node = {
            **asdict(reading),
            "id": reading.node_id,
            "vis": reading.visibility,
            "speed_limit": decision.speed_limit,
            "reasons": list(decision.reasons),
            "last_seen": datetime.now(timezone.utc).isoformat(),
            "_seen_monotonic": self.clock(),
        }
        with self._lock:
            self._nodes[reading.node_id] = node
        return self._public(node)

    def snapshot(self) -> dict[str, dict]:
        now = self.clock()
        with self._lock:
            stale = [
                node_id
                for node_id, node in self._nodes.items()
                if now - node["_seen_monotonic"] > self.stale_after_seconds
            ]
            for node_id in stale:
                del self._nodes[node_id]
            return {node_id: self._public(node) for node_id, node in sorted(self._nodes.items())}

    @staticmethod
    def _public(node: dict) -> dict:
        return {key: value for key, value in node.items() if not key.startswith("_")}


def create_app(registry: NodeRegistry | None = None) -> Flask:
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 16 * 1024
    app.config["REGISTRY"] = registry or NodeRegistry(
        stale_after_seconds=float(os.getenv("SPEEDNET_STALE_SECONDS", "8"))
    )

    @app.post("/api/update_sensor")
    def receive_data():
        try:
            reading = SensorReading.from_json(request.get_json(silent=True))
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400
        node = app.config["REGISTRY"].update(reading)
        return jsonify({"status": "success", "node": node}), 200

    @app.get("/api/status")
    def api_status():
        nodes = app.config["REGISTRY"].snapshot()
        zone_speed = min((node["speed_limit"] for node in nodes.values()), default=100)
        return jsonify({"zone_speed": zone_speed, "active_node_count": len(nodes), "nodes": nodes})

    @app.get("/")
    def dashboard():
        status = api_status().get_json()
        return render_template(
            "dashboard.html",
            nodes=status["nodes"],
            zone_speed=status["zone_speed"],
            active_node_count=status["active_node_count"],
        )

    return app


app = create_app()

if __name__ == "__main__":
    app.run(
        host=os.getenv("SPEEDNET_HOST", "127.0.0.1"),
        port=int(os.getenv("SPEEDNET_PORT", "5000")),
        debug=False,
    )
