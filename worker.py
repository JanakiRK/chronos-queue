import json
import time
from redis_client import get_redis_client


def process_task(task_data: dict):
    """Simulates executing a background job."""
    task_name = task_data.get("task_name", "unknown")
    payload = task_data.get("payload", {})
    print(f"[Worker] Picked up task: '{task_name}' with payload: {payload}")

    # Simulate work taking 2 seconds
    time.sleep(2)
    print(f"[Worker] Finished task: '{task_name}'")


def run_worker():
    r = get_redis_client()
    print("[Worker] Listening for tasks on 'task_queue'...")

    while True:
        # blpop blocks until an item is available in 'task_queue'
        _, raw_task = r.blpop("task_queue", timeout=0)
        try:
            task_data = json.loads(raw_task)
            process_task(task_data)
        except json.JSONDecodeError:
            print(f"[Worker] Skipping invalid task format: {raw_task}")


if __name__ == "__main__":
    run_worker()