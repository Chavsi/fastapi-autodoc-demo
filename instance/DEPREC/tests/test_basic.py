from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_flow():
    # create user
    r = client.post("/users", json={"company_id":1,"name":"Ana","username":"ana1","email":"ana@acme.com"})
    assert r.status_code == 200, r.text
    uid = r.json()["id"]

    # create device
    r = client.post("/devices", json={"company_id":1,"code":"PC-001","kind":"PC","brand":"Dell","model":"Optiplex"})
    assert r.status_code == 200, r.text
    did = r.json()["id"]

    # assign
    r = client.post(f"/devices/{did}/assign", json={"asset_user_id": uid})
    assert r.status_code == 200, r.text
    assert r.json()["asset_user_id"] == uid

    # release
    r = client.post(f"/devices/{did}/release")
    assert r.status_code == 200, r.text
    assert r.json()["asset_user_id"] is None

    # logs
    r = client.get("/logs")
    assert r.status_code == 200
    logs = r.json()
    assert any(log["action"] == "assign" for log in logs)
    assert any(log["action"] == "release" for log in logs)
