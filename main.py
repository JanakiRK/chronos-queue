import json
import uuid
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from database import get_db_connection, init_db
from redis_client import get_redis_client
from typing import Optional

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

app = FastAPI(title="Chronos Task Queue", version="0.1.0", lifespan=lifespan)

class TaskCreate(BaseModel):
    task_name: str
    payload: dict = {}

@app.get("/")
def read_root():
    return {"message": "Welcome to Chronos Task Queue (Python Edition)"}

@app.get("/health/db")
def check_db():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT version();")
        db_version = cursor.fetchone()
        cursor.close()
        conn.close()
        return {"status": "success", "postgresql_version": db_version["version"]}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health/redis")
def check_redis():
    try:
        r = get_redis_client()
        if r.ping():
            return {"status": "success", "message": "Redis is connected and responding!"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/tasks")
def create_task(task: TaskCreate):
    task_id = str(uuid.uuid4())
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO tasks (id, task_name, payload, status) VALUES (%s, %s, %s, %s)",
            (task_id, task.task_name, json.dumps(task.payload), "QUEUED")
        )
        conn.commit()
        cursor.close()
        conn.close()

        r = get_redis_client()
        task_data = json.dumps({"task_id": task_id, "task_name": task.task_name, "payload": task.payload})
        r.rpush("task_queue", task_data)

        return {"task_id": task_id, "status": "QUEUED", "task_name": task.task_name}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/tasks/{task_id}")
def get_task_status(task_id: str):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, task_name, payload, status, created_at, updated_at FROM tasks WHERE id = %s", (task_id,))
        row = cursor.fetchone()
        cursor.close()
        conn.close()
        if not row:
            raise HTTPException(status_code=404, detail="Task not found")
        return row
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/tasks")
def list_tasks(status: Optional[str] = None, limit: int = 50):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        if status:
            cursor.execute(
                "SELECT id, task_name, payload, status, retries, max_retries, created_at, updated_at FROM tasks WHERE status = %s ORDER BY created_at DESC LIMIT %s",
                (status.upper(), limit)
            )
        else:
            cursor.execute(
                "SELECT id, task_name, payload, status, retries, max_retries, created_at, updated_at FROM tasks ORDER BY created_at DESC LIMIT %s",
                (limit,)
            )

        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        return {"tasks": rows}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))