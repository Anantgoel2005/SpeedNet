from simulation import SCENARIOS, generate_payloads


def test_payload_generation_is_bounded_and_deterministic():
    first = generate_payloads(SCENARIOS[2], 20, seed=7)
    assert first == generate_payloads(SCENARIOS[2], 20, seed=7)
    assert len(first) == 20
    assert len({payload["id"] for payload in first}) == 20
    assert all(0 <= payload["rain"] <= 1024 for payload in first)
    assert all(payload["vis"] >= 0 for payload in first)
