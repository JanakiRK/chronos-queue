# Chronos Queue

A lightweight distributed task queue built with Python, FastAPI, Redis, and PostgreSQL.

## Features
- **Task Submission (`POST /tasks`):** Enqueues jobs into Redis and persists initial metadata in PostgreSQL.
- **Status Tracking (`GET /tasks`):** Query tasks and filter by status (`QUEUED`, `RUNNING`, `COMPLETED`, `FAILED`).
- **Worker & Retries (`worker.py`):** Consumes tasks asynchronously with automatic retry handling up to `max_retries`.
- **Testing:** Basic API test suite with `pytest`.

## Quick Start
1. Copy `.env.example` to `.env` and configure your database/Redis credentials.
2. Start infrastructure: `docker compose up -d`
3. Install dependencies: `pip install fastapi pydantic psycopg2-binary redis pytest httpx uvicorn`
4. Run API: `uvicorn main:app --reload`
5. Run Worker: `python worker.py`
2. Commit and push to close it out
Run these three commands in your terminal: