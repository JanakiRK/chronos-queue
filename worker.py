import json
import time
from database import get_db_connection, init_db
from redis_client import get_redis_client

def update_status(task_id: str, status: str):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE tasks SET status = %s, updated_at = CURRENT_TIMESTAMP WHERE id = %s",
        (status, task_id)
    )
    conn.commit()
    cursor.close()
    conn.close()

def process_task(task_data: dict):
    task_id = task_data.get("task_id")
    task_name = task_data.get("task_name", "unknown")
    payload = task_data.get("payload", {})

    print(f"[Worker] Starting {task_id} ('{task_name}') with payload: {payload}")
    if task_id:
        update_status(task_id, "RUNNING")

    try:
        time.sleep(3)
        if task_id:
            update_status(task_id, "COMPLETED")
        print(f"[Worker] Completed {task_id}")
    except Exception as e:
        if task_id:
            update_status(task_id, "FAILED")
        print(f"[Worker] Failed {task_id}: {e}")

def run_worker():
    init_db()
    r = get_redis_client()
    print("[Worker] Listening for tasks on 'task_queue'...")

    while True:
        _, raw_task = r.blpop("task_queue", timeout=0)
        try:
            task_data = json.loads(raw_task)
            process_task(task_data)
        except json.JSONDecodeError:
            print(f"[Worker] Skipping invalid task format: {raw_task}")

if __name__ == "__main__":
    run_worker()