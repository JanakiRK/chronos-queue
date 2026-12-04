import json
import time
from database import get_db_connection, init_db
from redis_client import get_redis_client


def update_task_state(task_id: str, status: str, retries: int = None):
    conn = get_db_connection()
    cursor = conn.cursor()
    if retries is not None:
        cursor.execute(
            "UPDATE tasks SET status = %s, retries = %s, updated_at = CURRENT_TIMESTAMP WHERE id = %s",
            (status, retries, task_id)
        )
    else:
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

    print(f"[Worker] Starting task {task_id} ('{task_name}')...")
    if task_id:
        update_task_state(task_id, "RUNNING")

    try:
        # Simulate work (let's pretend tasks with 'fail' in the name fail for testing)
        if "fail" in task_name:
            raise Exception("Simulated task failure!")

        time.sleep(2)
        if task_id:
            update_task_state(task_id, "COMPLETED")
        print(f"[Worker] Completed task {task_id}")

    except Exception as e:
        print(f"[Worker] Error in task {task_id}: {e}")
        handle_task_retry(task_data, str(e))


def handle_task_retry(task_data: dict, error_message: str):
    task_id = task_data.get("task_id")
    if not task_id:
        return

    # Fetch current retry count from DB
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT retries, max_retries FROM tasks WHERE id = %s", (task_id,))
    row = cursor.fetchone()
    cursor.close()
    conn.close()

    if row:
        current_retries = row["retries"]
        max_retries = row["max_retries"]

        if current_retries < max_retries:
            next_retry = current_retries + 1
            print(f"[Worker] Retrying task {task_id} (Attempt {next_retry} of {max_retries})...")
            update_task_state(task_id, "QUEUED", retries=next_retry)

            # Re-queue the task in Redis
            r = get_redis_client()
            r.rpush("task_queue", json.dumps(task_data))
        else:
            print(f"[Worker] Task {task_id} exceeded max retries. Marking as FAILED.")
            update_task_state(task_id, "FAILED")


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