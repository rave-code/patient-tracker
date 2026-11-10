# Patient Tracker: IoT Vitals Monitoring Pipeline

A simulated patient-monitoring pipeline: a Python simulator generates vital
signs, TimescaleDB stores them, and Grafana displays them in live dashboards.
Everything runs in Docker with a single command.

## Architecture

```mermaid
flowchart LR
    A[Python simulator<br/>heart rate, SpO2, temperature] --> B[(TimescaleDB<br/>vitals + alerts tables)]
    B --> C[Grafana<br/>live dashboards]
```

## Tech stack
- **Python**: simulator generating patient vitals
- **TimescaleDB** (PostgreSQL): time-series storage using a hypertable
- **Grafana**: dashboards loaded automatically via provisioning
- **Docker Compose**: orchestration of the three services

## Database
- `vitals`: time, patient_id, hr, spo2, temp
- `alerts`: time, patient_id, level, message

## Run it
1. Copy `.env.example` to `.env` and fill in the values
2. Start everything:
   ```
   docker compose up -d --build
   ```
3. Open Grafana at http://localhost:3000

To stop: `docker compose down`

## What I learned
- Designing a time-series database schema with TimescaleDB hypertables
- Containerizing services and persisting data with Docker volumes
- Orchestrating multiple services with Docker Compose, including healthchecks
- Provisioning Grafana dashboards as code
- Simulating IoT sensor data with Python