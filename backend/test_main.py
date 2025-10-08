import pytest
from fastapi.testclient import TestClient
from backend.main import app, get_db
from backend.database import SessionLocal, Base, engine
from backend.models import FileHash
import os

@pytest.fixture
def client():
    Base.metadata.create_all(bind=engine)
    yield TestClient(app)
    Base.metadata.drop_all(bind=engine)

@pytest.fixture
def db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_analyze_advanced_csv(client, tmp_path):
    csv_content = "name,age\nAlice,25\nBob,30\n"
    file_path = tmp_path / "test.csv"
    file_path.write_text(csv_content)
    
    with open(file_path, "rb") as f:
        response = client.post("/analyze_advanced/", files={"file": ("test.csv", f, "text/csv")})
    
    assert response.status_code == 200
    assert response.json()["status"] == "analyzed"
    assert "file_hash" in response.json()
    assert "trust_score" in response.json()

def test_verify_nonexistent_hash(client):
    response = client.get("/verify/1234567890abcdef")
    assert response.status_code == 200
    assert response.json()["verified"] is False