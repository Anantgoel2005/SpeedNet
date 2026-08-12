from server import NodeRegistry, create_app


def valid_payload(node_id="Node_01", **overrides):
    payload = {"id": node_id, "rain": 1024, "vis": 800, "traffic": 10, "wind": 5, "is_night": False}
    payload.update(overrides)
    return payload


def test_update_and_zone_status():
    client = create_app(NodeRegistry()).test_client()
    assert client.post("/api/update_sensor", json=valid_payload()).status_code == 200
    assert (
        client.post("/api/update_sensor", json=valid_payload("Node_02", wind=70)).status_code == 200
    )
    status = client.get("/api/status").get_json()
    assert status["active_node_count"] == 2
    assert status["zone_speed"] == 70


def test_invalid_payload_is_rejected_without_mutation():
    client = create_app(NodeRegistry()).test_client()
    response = client.post("/api/update_sensor", json=valid_payload(rain=5000))
    assert response.status_code == 400
    assert client.get("/api/status").get_json()["active_node_count"] == 0


def test_stale_nodes_expire():
    now = [0.0]
    registry = NodeRegistry(stale_after_seconds=5, clock=lambda: now[0])
    client = create_app(registry).test_client()
    client.post("/api/update_sensor", json=valid_payload())
    now[0] = 6.0
    assert client.get("/api/status").get_json() == {
        "active_node_count": 0,
        "nodes": {},
        "zone_speed": 100,
    }


def test_dashboard_has_no_external_runtime_dependency():
    client = create_app(NodeRegistry()).test_client()
    html = client.get("/").get_data(as_text=True)
    assert "https://" not in html
    assert "Waiting for sensor telemetry" in html
