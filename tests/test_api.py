from fastapi.testclient import TestClient
from app.main import app,CLIENT_SECRET
c=TestClient(app)
def auth(agent):
    t=c.post("/api/token",json={"agent":agent,"secret":CLIENT_SECRET}).json()["access_token"]
    return {"Authorization":"Bearer "+t}
def test_permissions():
    h=auth("reader")
    assert c.post("/api/tools",json={"tool":"read"},headers=h).json()["decision"]=="allow"
    assert c.post("/api/tools",json={"tool":"payment"},headers=h).status_code==403
    assert c.post("/api/tools",json={"tool":"read"}).status_code==401
def test_revoke():
    h=auth("operator")
    assert c.post("/api/tools",json={"tool":"payment"},headers=h).json()["decision"]=="review"
    assert c.post("/api/revoke",headers=h).status_code==200
    assert c.get("/api/audit",headers=h).status_code==401

def test_dashboard():
    assert c.get('/').status_code==200
