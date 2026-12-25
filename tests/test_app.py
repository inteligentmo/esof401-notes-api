from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    r = client.get("/health")
    assert r.status_code == 200 and r.json()["student_id"] == "20222022655"

def test_crud():
    r = client.post("/notes", json={"title": "t", "content": "c"})
    assert r.status_code == 201
    nid = r.json()["id"]
    assert client.delete(f"/notes/{nid}").status_code == 200
    assert client.delete(f"/notes/{nid}").status_code == 404
