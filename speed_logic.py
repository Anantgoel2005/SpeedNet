"""Deterministic advisory speed policy for the SpeedNet simulation."""

from dataclasses import dataclass


@dataclass(frozen=True)
class SpeedDecision:
    """Calculated advisory limit and the factors that constrained it."""

    speed_limit: int
    reasons: tuple[str, ...]


def calculate_speed_decision(
    rain: int,
    visibility: int,
    traffic: int,
    wind_speed: int,
    is_night: bool,
) -> SpeedDecision:
    """Calculate a bounded advisory speed from validated sensor values."""
    speed = 80 if is_night else 100
    reasons: list[str] = ["night base limit"] if is_night else []

    if wind_speed > 60:
        speed -= 30
        reasons.append("gale-force wind")
    elif wind_speed > 30:
        speed -= 10
        reasons.append("strong wind")

    if rain < 300:
        speed -= 30
        reasons.append("heavy rain")
    elif rain < 700:
        speed -= 10
        reasons.append("wet road")

    if visibility < 50:
        speed -= 40
        reasons.append("dense fog")
    elif visibility < 200:
        speed -= 20
        reasons.append("limited visibility")

    if traffic > 50:
        speed = min(speed, 40)
        reasons.append("heavy traffic cap")
    elif traffic > 30:
        speed = min(speed, 60)
        reasons.append("traffic cap")

    speed = max(speed, 20)
    return SpeedDecision(speed, tuple(reasons or ["normal conditions"]))


def calculate_safe_speed(rain, visibility, traffic, wind_speed, is_night):
    """Backward-compatible integer result used by existing node clients."""
    return calculate_speed_decision(rain, visibility, traffic, wind_speed, is_night).speed_limit
