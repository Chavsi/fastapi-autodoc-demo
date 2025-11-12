import os
os.environ['DATABASE_URL'] = 'sqlite:///test_assetkit.db'  # aislado
from fastapi.testclient import TestClient
from app.main import app

c = TestClient(app)

def test_full_flow():
    # crear user
    u = c.post('/asset-users', json={'company_id':1,'name':'Alice','username':'alice','email':'a@x.com'}).json()
    # crear device
    d = c.post('/devices', json={'company_id':1,'kind':'PC','code':'PC-001','brand':'Dell','model':'Opti','label':'🖥️ PC-001'}).json()
    # assign
    d2 = c.post(f"/assignments/{d['id']}/assign", json={'company_id':1,'asset_user_id':u['id']}).json()
    assert d2['assigned_user_id'] == u['id']
    # release
    d3 = c.post(f"/assignments/{d['id']}/release", json={'company_id':1}).json()
    assert d3['assigned_user_id'] is None
    # logs
    logs = c.get('/assignments/logs', params={'company_id':1,'device_id':d['id']}).json()
    assert len(logs) == 2
