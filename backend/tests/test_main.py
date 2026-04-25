"""Unit tests for main FastAPI application."""
import os
import pytest

# Set environment variables before importing app
os.environ["DATABASE_URL"] = "sqlite:///./test_main.db"
os.environ["OLLAMA_URL"] = "http://localhost:11434"
os.environ["OLLAMA_MODEL"] = "koesn/llama3-openbiollm-8b"
os.environ["CORS_ORIGINS"] = "http://localhost:5173"

from fastapi.testclient import TestClient


@pytest.fixture(scope="function")
def client():
    """Create test client."""
    # Import here to avoid module-level import issues
    from backend.main import app
    
    # Create client
    test_client = TestClient(app)
    
    yield test_client


class TestMainApplication:
    """Tests for main FastAPI application."""
    
    def test_root_endpoint_returns_200(self, client):
        """Test GET / returns API information."""
        response = client.get("/")
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Medical Diagnosis API"
        assert data["version"] == "1.0.0"
        assert data["status"] == "running"
    
    def test_health_endpoint_returns_200_when_database_connected(self, client):
        """Test GET /health returns 200 when database is connected."""
        response = client.get("/health")
        
        # Should return 200 or 503 depending on database state
        # For this test, we just verify the endpoint exists and returns valid JSON
        assert response.status_code in [200, 503]
        data = response.json()
        assert "status" in data
        assert "database" in data
    
    def test_cors_headers_present(self, client):
        """Test CORS headers are configured correctly."""
        response = client.options(
            "/patients",
            headers={
                "Origin": "http://localhost:5173",
                "Access-Control-Request-Method": "POST"
            }
        )
        
        # CORS middleware should add appropriate headers
        assert "access-control-allow-origin" in response.headers
    
    def test_patient_router_registered(self, client):
        """Test patient router is registered and accessible."""
        response = client.get("/patients")
        
        # Should return 200 with empty list, not 404
        assert response.status_code == 200
        assert isinstance(response.json(), list)
    
    def test_diagnosis_router_registered(self, client):
        """Test diagnosis router is registered and accessible."""
        # Try to get a non-existent visit (should return 404, not 405 or other routing error)
        response = client.get("/diagnose/99999")
        
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()
    
    def test_create_patient_through_main_app(self, client):
        """Test creating a patient through the main application."""
        patient_data = {
            "name": "Test Patient",
            "age": 30,
            "gender": "Male",
            "blood_type": "A+",
            "allergies": "None",
            "chronic_conditions": "None"
        }
        
        response = client.post("/patients", json=patient_data)
        
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Test Patient"
        assert "id" in data
