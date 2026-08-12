import pytest

from speed_logic import calculate_safe_speed, calculate_speed_decision


@pytest.mark.parametrize(
    ("reading", "expected"),
    [
        ((1024, 800, 10, 5, False), 100),
        ((900, 600, 15, 65, True), 50),
        ((200, 100, 25, 40, False), 40),
        ((200, 20, 60, 80, True), 20),
    ],
)
def test_advisory_policy(reading, expected):
    assert calculate_safe_speed(*reading) == expected


def test_decision_explains_constraints():
    decision = calculate_speed_decision(200, 100, 25, 40, False)
    assert decision.speed_limit == 40
    assert decision.reasons == ("strong wind", "heavy rain", "limited visibility")
