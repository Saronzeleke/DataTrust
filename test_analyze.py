import pytest
from fastapi.testclient import TestClient
from backend.main import app
from backend.models import FileHash
from backend.database import SessionLocal
from backend.routes.analyze import generate_recommendations
from backend.utils import validate_file_size

client = TestClient(app)

def test_analyze_advanced():
    with open("test.csv", "rb") as f:
        response = client.post("/api/analyze/advanced", files={"file": ("test.csv", f, "text/csv")})
    assert response.status_code == 200
    assert "task_id" in response.json()

def test_file_size_limit():
    large_file = b"x" * (1024 * 1024 * 1024 + 1)  # 1GB + 1 byte
    try:
        validate_file_size(large_file)
        assert False, "Should raise HTTPException"
    except HTTPException as e:
        assert e.status_code == 400
        assert "1GB" in e.detail

def test_recommendations():
    metrics = {"missing_percent": 15.0, "duplicated_rows": 10, "anomalies": {"outliers": 5}, "drift_score": 0.6}
    recs = generate_recommendations(metrics)
    assert len(recs) > 0
    assert "missing" in recs[0].lower()

def test_visualization_missing():
    db = SessionLocal()
    try:
        record = FileHash(
            file_hash="a" * 64,
            filename="test.csv",
            analysis_summary='{"missing_percent": 10.0}',
            trust_score=90.0,
            quality_grade="A",
            owner_address="anonymous"
        )
        db.add(record)
        db.commit()
        response = client.get(f"/api/visualization/{record.file_hash}/missing")
        assert response.status_code == 200
        assert "data" in response.json()
    finally:
        db.close()