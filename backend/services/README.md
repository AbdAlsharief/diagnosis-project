# Services

This directory contains business logic services for the medical diagnosis application.

## PatientService

The `PatientService` class provides methods for managing patient operations:

### Methods

#### `create_patient(patient_data: PatientCreate) -> PatientResponse`
Creates a new patient with validation. The name validation (non-empty) is handled by the `PatientCreate` schema.

**Parameters:**
- `patient_data`: PatientCreate schema with name, age, gender, blood_type, allergies, chronic_conditions

**Returns:**
- PatientResponse with patient ID and all patient data

**Raises:**
- HTTPException 500: If database error occurs

#### `get_patient(patient_id: int) -> PatientResponse`
Retrieves a patient by ID.

**Parameters:**
- `patient_id`: Unique patient identifier

**Returns:**
- PatientResponse with complete medical profile

**Raises:**
- HTTPException 404: If patient not found

#### `list_patients() -> List[PatientResponse]`
Returns all registered patients.

**Returns:**
- List of PatientResponse objects

#### `get_patient_history(patient_id: int) -> List[VisitResponse]`
Retrieves all visit records for a patient, ordered by date descending (most recent first).

**Parameters:**
- `patient_id`: Unique patient identifier

**Returns:**
- List of VisitResponse objects ordered by created_at DESC

**Raises:**
- HTTPException 404: If patient not found

### Usage Example

```python
from sqlalchemy.orm import Session
from services.patient_service import PatientService
from schemas.patient import PatientCreate

# Initialize service with database session
service = PatientService(db)

# Create a patient
patient_data = PatientCreate(
    name="John Doe",
    age=35,
    gender="Male",
    blood_type="A+",
    allergies="Peanuts",
    chronic_conditions="Diabetes"
)
patient = service.create_patient(patient_data)

# Get patient by ID
patient = service.get_patient(patient.id)

# List all patients
patients = service.list_patients()

# Get patient history
history = service.get_patient_history(patient.id)
```

## OllamaClient

The `OllamaClient` class handles AI diagnosis generation using a two-call strategy. See `ollama_client.py` for details.
