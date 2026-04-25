"""Unit tests for API routers."""
import pytest
from fastapi.testclient import TestClient
from fastapi import FastAPI
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.database import Base, get_db
from backend.routers.patients import router as patients_router
from backend.routers.diagnoses import router as diagnoses_router


# Create test database
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    """Override database dependency for testing."""
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


@pytest.fixture(scope="function")
def test_app():
    """Create test FastAPI app with routers."""
    # Create tables
    Base.metadata.create_all(bind=engine)
    
    # Create app
    app = FastAPI()
    app.include_router(patients_router)
    app.include_router(diagnoses_router)
    
    # Override dependency
    app.dependency_overrides[get_db] = override_get_db
    
    yield app
    
    # Drop tables
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client(test_app):
    """Create test client."""
    return TestClient(test_app)


class TestPatientRouter:
    """Tests for patient router endpoints."""
    
    def test_create_patient_returns_201(self, client):
        """Test POST /patients returns 201 with patient data."""
        patient_data = {
            "name": "John Doe",
            "age": 35,
            "gender": "Male",
            "blood_type": "A+",
            "allergies": "Peanuts",
            "chronic_conditions": "Hypertension"
        }
        
        response = client.post("/patients", json=patient_data)
        
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "John Doe"
        assert data["age"] == 35
        assert data["gender"] == "Male"
        assert data["blood_type"] == "A+"
        assert "id" in data
        assert "created_at" in data
    
    def test_list_patients_returns_200(self, client):
        """Test GET /patients returns list of patients."""
        # Create a patient first
        patient_data = {
            "name": "Jane Smith",
            "age": 28,
            "gender": "Female",
            "blood_type": "O-",
            "allergies": "",
            "chronic_conditions": ""
        }
        client.post("/patients", json=patient_data)
        
        response = client.get("/patients")
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1
        assert data[0]["name"] == "Jane Smith"
    
    def test_get_patient_returns_200(self, client):
        """Test GET /patients/{id} returns patient details."""
        # Create a patient first
        patient_data = {
            "name": "Bob Johnson",
            "age": 45,
            "gender": "Male",
            "blood_type": "B+",
            "allergies": "Shellfish",
            "chronic_conditions": "Diabetes"
        }
        create_response = client.post("/patients", json=patient_data)
        patient_id = create_response.json()["id"]
        
        response = client.get(f"/patients/{patient_id}")
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == patient_id
        assert data["name"] == "Bob Johnson"
        assert data["allergies"] == "Shellfish"
    
    def test_get_patient_invalid_id_returns_404(self, client):
        """Test GET /patients/{id} with invalid ID returns 404."""
        response = client.get("/patients/99999")
        
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()
    
    def test_get_patient_history_returns_200(self, client):
        """Test GET /patients/{id}/history returns empty list for new patient."""
        # Create a patient first
        patient_data = {
            "name": "Alice Brown",
            "age": 30,
            "gender": "Female",
            "blood_type": "AB+",
            "allergies": "",
            "chronic_conditions": ""
        }
        create_response = client.post("/patients", json=patient_data)
        patient_id = create_response.json()["id"]
        
        response = client.get(f"/patients/{patient_id}/history")
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) == 0  # New patient has no history


class TestDiagnosisRouter:
    """Tests for diagnosis router endpoints."""
    
    def test_get_visit_invalid_id_returns_404(self, client):
        """Test GET /diagnose/{visit_id} with invalid ID returns 404."""
        response = client.get("/diagnose/99999")
        
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()
    
    def test_generate_diagnosis_invalid_patient_returns_404(self, client):
        """Test POST /diagnose with invalid patient ID returns 404."""
        diagnosis_request = {
            "patient_id": 99999,
            "symptoms": "Headache and fever"
        }
        
        response = client.post("/diagnose", json=diagnosis_request)
        
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()
    
    def test_generate_diagnosis_empty_symptoms_returns_422(self, client):
        """Test POST /diagnose with empty symptoms returns 422."""
        diagnosis_request = {
            "patient_id": 1,
            "symptoms": ""
        }
        
        response = client.post("/diagnose", json=diagnosis_request)
        
        assert response.status_code == 422
