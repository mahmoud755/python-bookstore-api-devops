import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.db.database import SessionLocal, Base, engine

# Create test database
Base.metadata.create_all(bind=engine)

client = TestClient(app)

def test_read_root():
    response = client.get("/")
    assert response.status_code == 200
    assert "app" in response.json()

def test_health_liveness():
    response = client.get("/health/live")
    assert response.status_code == 200
    assert response.json()["status"] == "alive"

def test_create_author():
    response = client.post(
        "/api/v1/authors",
        json={
            "name": "Test Author",
            "biography": "A test author",
            "birth_year": 1980
        }
    )
    assert response.status_code == 201
    assert response.json()["name"] == "Test Author"
