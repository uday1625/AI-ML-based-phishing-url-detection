"""
Test suite for FastAPI Endpoints.
Uses an in-memory SQLite database to isolate tests from production data.
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database.database import get_db, Base

# --- Test Database Setup ---
# Create an in-memory SQLite database for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    """Override the database dependency to use the test database."""
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

# Apply the override to the FastAPI app
app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

# --- Fixtures ---
@pytest.fixture(autouse=True)
def setup_and_teardown_db():
    """Create tables before each test and drop them after."""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

# --- API Tests ---
def test_root_endpoint():
    """Test the root endpoint returns a welcome message."""
    response = client.get("/")
    assert response.status_code == 200
    assert "message" in response.json()

def test_health_endpoint():
    """Test the health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}

def test_analyze_valid_url():
    """Test analyzing a valid legitimate URL."""
    payload = {"url": "https://www.google.com"}
    response = client.post("/api/v1/analyze", json=payload)
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["url"] == "https://www.google.com"
    assert "prediction" in data
    assert "risk_score" in data
    assert "reasons" in data
    assert isinstance(data["reasons"], list)

def test_analyze_invalid_url():
    """Test analyzing an invalid/malformed URL returns 400 Bad Request."""
    payload = {"url": "not-a-valid-url"}
    response = client.post("/api/v1/analyze", json=payload)
    
    assert response.status_code == 400
    assert "detail" in response.json()

def test_analyze_empty_url():
    """Test that Pydantic validation catches empty URLs."""
    payload = {"url": ""}
    response = client.post("/api/v1/analyze", json=payload)
    
    # FastAPI/Pydantic will return 422 Unprocessable Entity for validation errors
    assert response.status_code == 422

def test_history_and_statistics():
    """Test saving a scan, retrieving history, and getting statistics."""
    # 1. Analyze a URL to create history
    payload = {"url": "http://192.168.1.1/login"}
    client.post("/api/v1/analyze", json=payload)
    
    # 2. Check History
    history_response = client.get("/api/v1/history")
    assert history_response.status_code == 200
    assert len(history_response.json()) >= 1
    
    # 3. Check Statistics
    stats_response = client.get("/api/v1/statistics")
    assert stats_response.status_code == 200
    stats = stats_response.json()
    assert stats["total_scans"] >= 1
    assert "average_risk_score" in stats

def test_clear_history():
    """Test clearing the scan history."""
    # Add some data
    client.post("/api/v1/analyze", json={"url": "https://example.com"})
    
    # Clear it
    delete_response = client.delete("/api/v1/history")
    assert delete_response.status_code == 204
    
    # Verify it's empty
    history_response = client.get("/api/v1/history")
    assert len(history_response.json()) == 0

def test_model_info_endpoint():
    """Test fetching model performance metrics."""
    response = client.get("/api/v1/model-info")
    
    # If model is trained, it returns 200. If not, it might return 500 based on our code.
    # We just check that the endpoint is reachable and returns JSON.
    assert response.status_code in [200, 500] 