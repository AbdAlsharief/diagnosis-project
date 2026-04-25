"""Manual test script for patient service - can be run without pytest."""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import Mock
from services.patient_service import PatientService
from schemas.patient import PatientCreate
from models import Patient
from datetime import datetime


def test_create_patient():
    """Test patient creation."""
    print("Testing patient creation...")
    
    # Setup
    mock_db = Mock()
    service = PatientService(mock_db)
    
    patient_data = PatientCreate(
        name="John Doe",
        age=35,
        gender="Male",
        blood_type="A+",
        allergies="Peanuts",
        chronic_conditions="Diabetes"
    )
    
    # Mock the database operations
    def mock_refresh(patient):
        patient.id = 1
        patient.created_at = datetime.now()
    
    mock_db.add = Mock()
    mock_db.commit = Mock()
    mock_db.refresh = Mock(side_effect=mock_refresh)
    
    # Execute
    result = service.create_patient(patient_data)
    
    # Verify
    assert result.name == "John Doe", f"Expected name 'John Doe', got '{result.name}'"
    assert result.age == 35, f"Expected age 35, got {result.age}"
    assert result.blood_type == "A+", f"Expected blood type 'A+', got '{result.blood_type}'"
    assert mock_db.add.called, "Database add should be called"
    assert mock_db.commit.called, "Database commit should be called"
    
    print("✓ Patient creation test passed")


def test_get_patient():
    """Test patient retrieval."""
    print("Testing patient retrieval...")
    
    # Setup
    mock_db = Mock()
    service = PatientService(mock_db)
    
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
    mock_db.query.return_value = mock_query
    
    # Execute
    result = service.get_patient(1)
    
    # Verify
    assert result.id == 1, f"Expected id 1, got {result.id}"
    assert result.name == "Jane Smith", f"Expected name 'Jane Smith', got '{result.name}'"
    
    print("✓ Patient retrieval test passed")


def test_list_patients():
    """Test listing patients."""
    print("Testing patient listing...")
    
    # Setup
    mock_db = Mock()
    service = PatientService(mock_db)
    
    mock_patients = [
        Patient(id=1, name="Patient 1", age=30, gender="Male", blood_type="A+", 
               allergies="", chronic_conditions="", created_at=datetime.now()),
        Patient(id=2, name="Patient 2", age=25, gender="Female", blood_type="B+",
               allergies="", chronic_conditions="", created_at=datetime.now())
    ]
    
    mock_query = Mock()
    mock_query.all.return_value = mock_patients
    mock_db.query.return_value = mock_query
    
    # Execute
    result = service.list_patients()
    
    # Verify
    assert len(result) == 2, f"Expected 2 patients, got {len(result)}"
    assert result[0].name == "Patient 1", f"Expected first patient name 'Patient 1', got '{result[0].name}'"
    assert result[1].name == "Patient 2", f"Expected second patient name 'Patient 2', got '{result[1].name}'"
    
    print("✓ Patient listing test passed")


def test_get_patient_not_found():
    """Test patient retrieval with invalid ID."""
    print("Testing patient not found...")
    
    # Setup
    mock_db = Mock()
    service = PatientService(mock_db)
    
    mock_query = Mock()
    mock_query.filter.return_value.first.return_value = None
    mock_db.query.return_value = mock_query
    
    # Execute and verify
    try:
        service.get_patient(999)
        assert False, "Should have raised HTTPException"
    except Exception as e:
        assert hasattr(e, 'status_code'), "Should be HTTPException"
        assert e.status_code == 404, f"Expected status 404, got {e.status_code}"
        assert "999" in e.detail, f"Error message should contain patient ID"
    
    print("✓ Patient not found test passed")


if __name__ == "__main__":
    print("Running manual tests for PatientService...\n")
    
    try:
        test_create_patient()
        test_get_patient()
        test_list_patients()
        test_get_patient_not_found()
        
        print("\n✅ All tests passed!")
    except AssertionError as e:
        print(f"\n❌ Test failed: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
