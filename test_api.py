import os
os.environ["DATABASE_URL"]="sqlite:///./test_gramgrid.db"
os.environ["SECRET_KEY"]="test-secret-key-not-for-production"
from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine
Base.metadata.drop_all(bind=engine); Base.metadata.create_all(bind=engine)
client=TestClient(app)
def token(email,password):
    r=client.post("/api/auth/login",json={"email":email,"password":password})
    return r.json()["access_token"]
def test_register_and_complaint_flow():
    r=client.post("/api/auth/register",json={"name":"Test Citizen","email":"citizen@example.com","password":"StrongPass123!","role":"VILLAGER"})
    assert r.status_code==200
    h={"Authorization":"Bearer "+r.json()["access_token"]}
    c=client.post("/api/complaints",headers=h,json={"title":"Blocked drain","description":"Drain is blocked near school","category":"DRAINAGE","location_text":"Test street"})
    assert c.status_code==200 and c.json()["status"]=="NEW"
def test_health_and_integrations():
    assert client.get("/api/health").status_code==200
    data=client.get("/api/integrations/health").json()
    assert data["gemini"]["status"] in ("NOT CONFIGURED","CONFIGURED_NOT_VERIFIED")
