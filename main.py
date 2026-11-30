import json
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from database import get_db_connection
from redis_client import get_redis_client

app = FastAPI(title="Chronos Task Queue", version="0.1.0")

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
    try:
        r = get_redis_client()
        task_data = json.dumps({"task_name": task.task_name, "payload": task.payload})
        r.rpush("task_queue", task_data)
        return {"status": "queued", "task_name": task.task_name, "payload": task.payload}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))