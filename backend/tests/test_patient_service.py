"""Unit tests for patient service."""
import pytest
from unittest.mock import Mock, MagicMock
from fastapi import HTTPException
from backend.services.patient_service import PatientService
from backend.schemas.patient import PatientCreate, PatientResponse
from backend.models import Patient, Visit
from datetime import datetime


class TestPatientService:
    """Test suite for PatientService class."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.mock_db = Mock()
        self.service = PatientService(self.mock_db)
    
    def test_create_patient_success(self):
        """Test successful patient creation."""
        # Arrange
        patient_data = PatientCreate(
            name="John Doe",
            age=35,
            gender="Male",
            blood_type="A+",
            allergies="Peanuts",
            chronic_conditions="Diabetes"
        )
        
        mock_patient = Patient(
            id=1,
            name="John Doe",
            age=35,
            gender="Male",
            blood_type="A+",
            allergies="Peanuts",
            chronic_conditions="Diabetes",
            created_at=datetime.now()
        )
        
        self.mock_db.add = Mock()
        self.mock_db.commit = Mock()
        self.mock_db.refresh = Mock(side_effect=lambda p: setattr(p, 'id', 1) or setattr(p, 'created_at', datetime.now()))
        
        # Act
        result = self.service.create_patient(patient_data)
        
        # Assert
        assert self.mock_db.add.called
        assert self.mock_db.commit.called
        assert result.name == "John Doe"
        assert result.age == 35
    
    def test_create_patient_database_error(self):
        """Test patient creation with database error."""
        # Arrange
        patient_data = PatientCreate(
            name="John Doe",
            age=35,
            gender="Male",
            blood_type="A+",
            allergies="",
            chronic_conditions=""
        )
        
        self.mock_db.add = Mock()
        self.mock_db.commit = Mock(side_effect=Exception("Database error"))
        self.mock_db.rollback = Mock()
        
        # Act & Assert
        with pytest.raises(HTTPException) as exc_info:
            self.service.create_patient(patient_data)
        
        assert exc_info.value.status_code == 500
        assert "Failed to create patient" in exc_info.value.detail
        assert self.mock_db.rollback.called
    
    def test_get_patient_success(self):
        """Test successful patient retrieval."""
        # Arrange
        mock_patient = Patient(
            id=1,
            name="Jane Smith",
            age=28,
            gender="Female",
            blood_type="O-",
            allergies="None",
            chronic_conditions="None",
            created_at=datetime.now()
        )
        
        mock_query = Mock()
        mock_query.filter.return_value.first.return_value = mock_patient
        self.mock_db.query.return_value = mock_query
        
        # Act
        result = self.service.get_patient(1)
        
        # Assert
        assert result.id == 1
        assert result.name == "Jane Smith"
        assert result.age == 28
    
    def test_get_patient_not_found(self):
        """Test patient retrieval with invalid ID."""
        # Arrange
        mock_query = Mock()
        mock_query.filter.return_value.first.return_value = None
        self.mock_db.query.return_value = mock_query
        
        # Act & Assert
        with pytest.raises(HTTPException) as exc_info:
            self.service.get_patient(999)
        
        assert exc_info.value.status_code == 404
        assert "Patient with ID 999 not found" in exc_info.value.detail
    
    def test_list_patients_empty(self):
        """Test listing patients when database is empty."""
        # Arrange
        mock_query = Mock()
        mock_query.all.return_value = []
        self.mock_db.query.return_value = mock_query
        
        # Act
        result = self.service.list_patients()
        
        # Assert
        assert result == []
    
    def test_list_patients_multiple(self):
        """Test listing multiple patients."""
        # Arrange
        mock_patients = [
            Patient(id=1, name="Patient 1", age=30, gender="Male", blood_type="A+", 
                   allergies="", chronic_conditions="", created_at=datetime.now()),
            Patient(id=2, name="Patient 2", age=25, gender="Female", blood_type="B+",
                   allergies="", chronic_conditions="", created_at=datetime.now())
        ]
        
        mock_query = Mock()
        mock_query.all.return_value = mock_patients
        self.mock_db.query.return_value = mock_query
        
        # Act
        result = self.service.list_patients()
        
        # Assert
        assert len(result) == 2
        assert result[0].name == "Patient 1"
        assert result[1].name == "Patient 2"
    
    def test_get_patient_history_success(self):
        """Test successful patient history retrieval."""
        # Arrange
        mock_patient = Patient(id=1, name="Test Patient", age=30, gender="Male",
                              blood_type="A+", allergies="", chronic_conditions="",
                              created_at=datetime.now())
        
        mock_visits = [
            Visit(id=1, patient_id=1, symptoms="Headache", raw_assessment="Assessment 1",
                 possible_conditions='[]', red_flags='[]', recommendation="Rest",
                 urgency="monitor at home", created_at=datetime.now()),
            Visit(id=2, patient_id=1, symptoms="Fever", raw_assessment="Assessment 2",
                 possible_conditions='[]', red_flags='[]', recommendation="See doctor",
                 urgency="within 24h", created_at=datetime.now())
        ]
        
        # Mock patient query
        mock_patient_query = Mock()
        mock_patient_query.filter.return_value.first.return_value = mock_patient
        
        # Mock visits query
        mock_visits_query = Mock()
        mock_visits_filter = Mock()
        mock_visits_order = Mock()
        mock_visits_order.all.return_value = mock_visits
        mock_visits_filter.order_by.return_value = mock_visits_order
        mock_visits_query.filter.return_value = mock_visits_filter
        
        # Set up query to return different mocks based on model
        def query_side_effect(model):
            if model == Patient:
                return mock_patient_query
            elif model == Visit:
                return mock_visits_query
        
        self.mock_db.query.side_effect = query_side_effect
        
        # Act
        result = self.service.get_patient_history(1)
        
        # Assert
        assert len(result) == 2
        assert result[0].symptoms == "Headache"
        assert result[1].symptoms == "Fever"
    
    def test_get_patient_history_patient_not_found(self):
        """Test patient history retrieval with invalid patient ID."""
        # Arrange
        mock_query = Mock()
        mock_query.filter.return_value.first.return_value = None
        self.mock_db.query.return_value = mock_query
        
        # Act & Assert
        with pytest.raises(HTTPException) as exc_info:
            self.service.get_patient_history(999)
        
        assert exc_info.value.status_code == 404
        assert "Patient with ID 999 not found" in exc_info.value.detail
    
    def test_get_patient_history_no_visits(self):
        """Test patient history retrieval when patient has no visits."""
        # Arrange
        mock_patient = Patient(id=1, name="Test Patient", age=30, gender="Male",
                              blood_type="A+", allergies="", chronic_conditions="",
                              created_at=datetime.now())
        
        # Mock patient query
        mock_patient_query = Mock()
        mock_patient_query.filter.return_value.first.return_value = mock_patient
        
        # Mock visits query
        mock_visits_query = Mock()
        mock_visits_filter = Mock()
        mock_visits_order = Mock()
        mock_visits_order.all.return_value = []
        mock_visits_filter.order_by.return_value = mock_visits_order
        mock_visits_query.filter.return_value = mock_visits_filter
        
        # Set up query to return different mocks based on model
        def query_side_effect(model):
            if model == Patient:
                return mock_patient_query
            elif model == Visit:
                return mock_visits_query
        
        self.mock_db.query.side_effect = query_side_effect
        
        # Act
        result = self.service.get_patient_history(1)
        
        # Assert
        assert result == []
