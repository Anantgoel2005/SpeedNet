<p align="center">
  <img src="docs/hero.svg" alt="SpeedNet — deterministic fog-edge highway advisory simulation" width="100%">
</p>

<p align="center">
  <a href="https://github.com/Anantgoel2005/SpeedNet/actions/workflows/ci.yml"><img src="https://github.com/Anantgoel2005/SpeedNet/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/Flask-3.x-111827?logo=flask" alt="Flask 3.x">
  <img src="https://img.shields.io/badge/license-MIT-22c55e" alt="MIT license">
</p>

SpeedNet is a deterministic fog-edge simulation for exploring dynamic highway speed advisories. Distributed virtual sensor nodes report rain, visibility, traffic, wind, and day/night conditions; the server calculates a transparent per-node recommendation and applies the most restrictive active recommendation across the zone.

This is an engineering simulation, not a certified traffic-control system.

<p align="center">
  <img src="docs/dashboard.png" alt="SpeedNet dashboard showing 20 active nodes and a 40 km/h monsoon advisory" width="100%">
</p>

## What it demonstrates

- Deterministic multi-node telemetry with reproducible scenario noise
- A transparent rule engine that returns both an advisory limit and its reasons
- Validated JSON ingestion with bounded sensor ranges and node identifiers
- Thread-safe node state with automatic stale-node expiry
- A machine-readable `/api/status` endpoint and dependency-free local dashboard
- Loopback-only server defaults and a simulator that stops cleanly with `Ctrl+C`
- Tests and CI across Python 3.10 and 3.12

## Architecture

```mermaid
flowchart LR
    S[Scenario cycle] --> N[Virtual sensor nodes]
    N -->|validated telemetry| A[Flask ingestion API]
    A --> P[Advisory policy]
    P --> R[Active-node registry]
    R --> Z[Most restrictive zone advisory]
    R --> D[Dashboard and status API]
```

The simulation models edge nodes producing localized observations while the fog layer validates readings, evaluates policy, expires stale devices, and aggregates the zone result.

## Quick start

```bash
git clone https://github.com/Anantgoel2005/SpeedNet.git
cd SpeedNet
python -m venv .venv
```

Activate the environment and install the project:

```bash
python -m pip install -e .
```

Start the local server:

```bash
python server.py
```

In a second terminal, run a finite deterministic demonstration:

```bash
python simulation.py --nodes 20 --cycles 3 --interval 1
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000) for the dashboard, or inspect [http://127.0.0.1:5000/api/status](http://127.0.0.1:5000/api/status) as JSON.

Omit `--cycles` to continue cycling until `Ctrl+C`.

## Advisory policy

| Factor | Condition | Effect |
|---|---|---|
| Day/night | Night | 80 km/h base instead of 100 |
| Wind | Above 30 / 60 km/h | Reduce by 10 / 30 |
| Rain sensor | Below 700 / 300 | Reduce by 10 / 30 |
| Visibility | Below 200 / 50 m | Reduce by 20 / 40 |
| Traffic | Above 30 / 50 vehicles/min | Cap at 60 / 40 |
| Safety floor | Any combination | Never below 20 |

Every node response includes a `reasons` list so the recommendation can be inspected rather than treated as a black box.

## API

### `POST /api/update_sensor`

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

Ranges are validated before state changes: rain `0–1024`, visibility `0–5000 m`, traffic `0–300/min`, and wind `0–250 km/h`.

### `GET /api/status`

Returns active nodes, their decisions and reasons, the active-node count, and the current zone advisory. Nodes expire after eight seconds by default so a disconnected device cannot constrain the zone forever. Configure this with `SPEEDNET_STALE_SECONDS`.

## Development

```bash
python -m pip install -e ".[dev]"
python -m ruff check .
python -m pytest
python -m pip_audit -r requirements.txt
```

## Limitations

- Sensor data and network conditions are simulated
- The policy thresholds are illustrative and not derived from a jurisdictional standard
- State is in memory and resets when the server restarts
- There is no device authentication, message signing, persistence, or high-availability layer
- Real deployment would require calibrated hardware, secure enrollment, resilient transport, formal safety analysis, and regulatory approval

Released under the [MIT License](LICENSE).
