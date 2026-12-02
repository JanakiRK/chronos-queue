# Chronos Task Queue

A distributed background task queue built with Python, FastAPI, Redis, and PostgreSQL.

## Architecture
- **Producer (`main.py`)**: FastAPI service accepting task payloads via REST and persisting metadata in PostgreSQL.
- **Broker (Redis)**: In-memory queue decoupling task submission from execution.
- **Consumer (`worker.py`)**: Standalone background worker processing jobs and updating lifecycle states (`QUEUED` → `RUNNING` → `COMPLETED` / `FAILED`).