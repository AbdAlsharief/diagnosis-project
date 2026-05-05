"""Unit tests for diagnosis service."""
import pytest
import json
from unittest.mock import Mock, AsyncMock, patch
from sqlalchemy.orm import Session
from fastapi import HTTPException

from backend.services.diagnosis_service import DiagnosisService
from backend.services.ollama_client import OllamaClient
from backend.models import Patient, Visit
from backend.schemas.visit import DiagnosisRequest, PossibleCondition, Message


@pytest.fixture
def mock_db():
    """Create a mock database session."""
    return Mock(spec=Session)


@pytest.fixture
def mock_ollama_client():
    """Create a mock Ollama client."""
    client = Mock(spec=OllamaClient)
    client.first_call_assessment = AsyncMock()
    client.second_call_json_conversion = AsyncMock()
    return client


@pytest.fixture
def diagnosis_service(mock_db, mock_ollama_client):
    """Create a diagnosis service instance with mocked dependencies."""
    return DiagnosisService(db=mock_db, ollama_client=mock_ollama_client)


@pytest.fixture
def sample_patient():
    """Create a sample patient object."""
    patient = Mock(spec=Patient)
    patient.id = 1
    patient.name = "John Doe"
    patient.age = 35
    patient.gender = "Male"
    patient.blood_type = "O+"
    patient.allergies = "Penicillin"
    patient.chronic_conditions = "Hypertension"
    return patient


@pytest.fixture
def sample_visits():
    """Create sample visit objects."""
    visit1 = Mock(spec=Visit)
    visit1.created_at = Mock()
    visit1.created_at.strftime = Mock(return_value="2024-01-15 10:30:00")
    visit1.symptoms = "Headache and fever"
    visit1.urgency = "schedule appointment"
    
    visit2 = Mock(spec=Visit)
    visit2.created_at = Mock()
    visit2.created_at.strftime = Mock(return_value="2024-01-10 14:20:00")
    visit2.symptoms = "Cough"
    visit2.urgency = "monitor at home"
    
    return [visit1, visit2]


class TestGetMedicalContext:
    """Tests for get_medical_context method."""
    
    def test_get_medical_context_success(self, diagnosis_service, mock_db, sample_patient, sample_visits):
        """Test successful retrieval of patient and history."""
        # Setup mock query chain
        mock_query = Mock()
        mock_filter = Mock()
        mock_order = Mock()
        
        mock_db.query.return_value = mock_query
        mock_query.filter.return_value = mock_filter
        mock_filter.first.return_value = sample_patient
        mock_filter.order_by.return_value = mock_order
        mock_order.all.return_value = sample_visits
        
        # Execute
        patient, visits = diagnosis_service.get_medical_context(patient_id=1)
        
        # Verify
        assert patient == sample_patient
        assert visits == sample_visits
        assert mock_db.query.call_count == 2  # Once for patient, once for visits
    
    def test_get_medical_context_patient_not_found(self, diagnosis_service, mock_db):
        """Test error when patient is not found."""
        # Setup mock to return None
        mock_query = Mock()
        mock_filter = Mock()
        mock_db.query.return_value = mock_query
        mock_query.filter.return_value = mock_filter
        mock_filter.first.return_value = None
        
        # Execute and verify exception
        with pytest.raises(HTTPException) as exc_info:
            diagnosis_service.get_medical_context(patient_id=999)
        
        assert exc_info.value.status_code == 404
        assert "not found" in exc_info.value.detail.lower()


class TestParseDignosisResponse:
    """Tests for parse_diagnosis_response method."""
    
    def test_parse_valid_response(self, diagnosis_service):
        """Test parsing a valid diagnosis response."""
        json_data = {
            "possible_conditions": [
                {
                    "condition": "Common Cold",
                    "likelihood": "high",
                    "explanation": "Symptoms match typical cold presentation"
                },
                {
                    "condition": "Flu",
                    "likelihood": "medium",
                    "explanation": "Could be influenza"
                }
            ],
            "red_flags": ["High fever over 103F"],
            "recommendation": "Rest and hydration",
            "urgency": "monitor at home"
        }
        
        # Execute
        result = diagnosis_service.parse_diagnosis_response(json_data)
        
        # Verify
        assert len(result["possible_conditions"]) == 2
        assert isinstance(result["possible_conditions"][0], PossibleCondition)
        assert result["possible_conditions"][0].condition == "Common Cold"
        assert result["red_flags"] == ["High fever over 103F"]
        assert result["recommendation"] == "Rest and hydration"
        assert result["urgency"] == "monitor at home"
    
    def test_parse_invalid_urgency(self, diagnosis_service):
        """Test parsing fails with invalid urgency value."""
        json_data = {
            "possible_conditions": [],
            "red_flags": [],
            "recommendation": "Test",
            "urgency": "invalid_urgency"
        }
        
        # Execute and verify exception
        with pytest.raises(HTTPException) as exc_info:
            diagnosis_service.parse_diagnosis_response(json_data)
        
        assert exc_info.value.status_code == 500
        assert "urgency" in exc_info.value.detail.lower()


class TestStoreVisit:
    """Tests for store_visit method."""
    
    def test_store_visit_success(self, diagnosis_service, mock_db):
        """Test successful visit storage."""
        # Setup
        conditions = [
            PossibleCondition(
                condition="Common Cold",
                likelihood="high",
                explanation="Typical symptoms"
            )
        ]
        red_flags = ["High fever"]
        
        # Mock the visit creation
        mock_visit = Mock()
        mock_visit.id = 123
        mock_db.add = Mock()
        mock_db.commit = Mock()
        mock_db.refresh = Mock(side_effect=lambda v: setattr(v, 'id', 123))
        
        # Execute
        with patch('backend.services.diagnosis_service.Visit') as MockVisit:
            MockVisit.return_value = mock_visit
            visit_id = diagnosis_service.store_visit(
                patient_id=1,
                symptoms="Cough and fever",
                raw_assessment="Patient presents with...",
                possible_conditions=conditions,
                red_flags=red_flags,
                recommendation="Rest",
                urgency="monitor at home"
            )
        
        # Verify
        assert visit_id == 123
        mock_db.add.assert_called_once()
        mock_db.commit.assert_called_once()
    
    def test_store_visit_database_error(self, diagnosis_service, mock_db):
        """Test error handling when database operation fails."""
        # Setup mock to raise exception
        mock_db.add = Mock(side_effect=Exception("Database error"))
        mock_db.rollback = Mock()
        
        conditions = [
            PossibleCondition(
                condition="Test",
                likelihood="high",
                explanation="Test"
            )
        ]
        
        # Execute and verify exception
        with pytest.raises(HTTPException) as exc_info:
            diagnosis_service.store_visit(
                patient_id=1,
                symptoms="Test",
                raw_assessment="Test",
                possible_conditions=conditions,
                red_flags=[],
                recommendation="Test",
                urgency="monitor at home"
            )
        
        assert exc_info.value.status_code == 500
        mock_db.rollback.assert_called_once()


@pytest.mark.asyncio
class TestGenerateDiagnosis:
    """Tests for generate_diagnosis method."""
    
    async def test_generate_diagnosis_success(
        self,
        diagnosis_service,
        mock_db,
        mock_ollama_client,
        sample_patient,
        sample_visits
    ):
        """Test successful diagnosis generation."""
        # Setup mocks
        mock_query = Mock()
        mock_filter = Mock()
        mock_order = Mock()
        
        mock_db.query.return_value = mock_query
        mock_query.filter.return_value = mock_filter
        mock_filter.first.return_value = sample_patient
        mock_filter.order_by.return_value = mock_order
        mock_order.all.return_value = sample_visits
        
        # Mock Ollama responses
        mock_ollama_client.first_call_assessment.return_value = "Raw assessment text"
        mock_ollama_client.second_call_json_conversion.return_value = {
            "possible_conditions": [
                {
                    "condition": "Common Cold",
                    "likelihood": "high",
                    "explanation": "Typical symptoms"
                }
            ],
            "red_flags": [],
            "recommendation": "Rest and hydration",
            "urgency": "monitor at home"
        }
        
        # Mock visit creation
        mock_visit = Mock()
        mock_visit.id = 456
        mock_db.add = Mock()
        mock_db.commit = Mock()
        mock_db.refresh = Mock(side_effect=lambda v: setattr(v, 'id', 456))
        
        # Execute
        request = DiagnosisRequest(patient_id=1, messages=[Message(role="user", content="Cough and fever")])
        
        with patch('backend.services.diagnosis_service.Visit') as MockVisit:
            MockVisit.return_value = mock_visit
            response = await diagnosis_service.generate_diagnosis(request)
        
        # Verify
        assert response.visit_id == 456
        assert len(response.possible_conditions) == 1
        assert response.urgency == "monitor at home"
        assert response.raw_assessment == "Raw assessment text"
        mock_ollama_client.first_call_assessment.assert_called_once()
        mock_ollama_client.second_call_json_conversion.assert_called_once()
    
    async def test_generate_diagnosis_patient_not_found(
        self,
        diagnosis_service,
        mock_db,
        mock_ollama_client
    ):
        """Test diagnosis fails when patient not found."""
        # Setup mock to return None
        mock_query = Mock()
        mock_filter = Mock()
        mock_db.query.return_value = mock_query
        mock_query.filter.return_value = mock_filter
        mock_filter.first.return_value = None
        
        # Execute and verify exception
        request = DiagnosisRequest(patient_id=999, messages=[Message(role="user", content="Test")])
        
        with pytest.raises(HTTPException) as exc_info:
            await diagnosis_service.generate_diagnosis(request)
        
        assert exc_info.value.status_code == 404
    
    async def test_generate_diagnosis_ai_service_error(
        self,
        diagnosis_service,
        mock_db,
        mock_ollama_client,
        sample_patient,
        sample_visits
    ):
        """Test diagnosis fails when AI service is unavailable."""
        # Setup mocks
        mock_query = Mock()
        mock_filter = Mock()
        mock_order = Mock()
        
        mock_db.query.return_value = mock_query
        mock_query.filter.return_value = mock_filter
        mock_filter.first.return_value = sample_patient
        mock_filter.order_by.return_value = mock_order
        mock_order.all.return_value = sample_visits
        
        # Mock Ollama to raise ConnectionError
        mock_ollama_client.first_call_assessment.side_effect = ConnectionError("Service unavailable")
        
        # Execute and verify exception
        request = DiagnosisRequest(patient_id=1, messages=[Message(role="user", content="Test")])
        
        with pytest.raises(HTTPException) as exc_info:
            await diagnosis_service.generate_diagnosis(request)
        
        assert exc_info.value.status_code == 503
        assert "unavailable" in exc_info.value.detail.lower()
