from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_read_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Welcome to Chronos Task Queue (Python Edition)"}

def test_create_task_validation():
    # Test submitting a task without a payload (should default to empty dict)
    response = client.post("/tasks", json={"task_name": "test_job"})
    assert response.status_code == 200
    data = response.json()
    assert data["task_name"] == "test_job"
    assert data["status"] == "QUEUED"
    assert "task_id" in data