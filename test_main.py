from fastapi.testclient import TestClient
from main import app

client = TestClient(app)
HEADERS = {"X-API-Key": "super-secret-dev-key"}

def test_health_check():
    res = client.get("/")
    assert res.status_code == 200
    assert res.json() == {"status": "running"}

def test_create_and_read_task():
    res = client.post("/tasks", json={"title": "Learn FastAPI"}, headers=HEADERS)
    assert res.status_code == 201
    task_id = res.json()["id"]

    get_res = client.get(f"/tasks/{task_id}", headers=HEADERS)
    assert get_res.status_code == 200
    assert get_res.json()["title"] == "Learn FastAPI"

def test_unauthorized_access():
    res = client.get("/tasks", headers={"X-API-Key": "wrong-key"})
    assert res.status_code == 401