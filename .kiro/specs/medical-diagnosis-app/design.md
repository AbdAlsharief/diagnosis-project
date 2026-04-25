# Design Document: Medical Diagnosis Application

## Overview

The medical diagnosis application is a full-stack web system that enables patients to receive AI-powered diagnostic assessments based on their symptoms and comprehensive medical history. The system consists of three primary components:

1. **Backend API**: FastAPI-based REST service managing patient data, diagnosis requests, and database operations
2. **Frontend Application**: React-based web interface providing patient registration, symptom input, and diagnosis viewing
3. **AI Integration**: Ollama local API integration using the OpenBioLLM-8B model with a two-call strategy for generating structured medical assessments

The system maintains complete medical histories for all patients and references this context in every diagnosis to provide personalized medical insights. The architecture prioritizes reliability through connection pooling, comprehensive error handling, and a robust two-call AI strategy that separates free-text assessment generation from JSON structuring.

## Architecture

### System Architecture

The application follows a three-tier architecture:

```
┌─────────────────────────────────────────────────────────────┐
│                      Frontend (React)                        │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │  Login   │  │ Register │  │ Symptoms │  │  Result  │   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
│                                                              │
│                    HTTP/REST (Axios)                         │
└──────────────────────────┬───────────────────────────────────┘
                           │
┌──────────────────────────▼───────────────────────────────────┐
│                   Backend API (FastAPI)                       │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │   Routers    │  │   Services   │  │  Middleware  │      │
│  │ (Endpoints)  │  │  (Business)  │  │   (Errors)   │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
│                                                              │
│         ┌────────────────┬────────────────┐                 │
│         │                │                │                 │
└─────────┼────────────────┼────────────────┼─────────────────┘
          │                │                │
┌─────────▼─────┐  ┌───────▼──────┐  ┌─────▼──────┐
│   Database    │  │  AI Service  │  │   Config   │
│    (MySQL)    │  │   (Ollama)   │  │   (.env)   │
└───────────────┘  └──────────────┘  └────────────┘
```

### Technology Stack

**Backend:**
- Python 3.12
- FastAPI (web framework)
- SQLAlchemy (ORM)
- Pydantic v2 (data validation)
- PyMySQL (MySQL driver)
- python-dotenv (configuration)

**Frontend:**
- React 18
- Vite (build tool)
- React Router v6 (navigation)
- Axios (HTTP client)

**Database:**
- MySQL 8.0+
- utf8mb4 character set

**AI:**
- Ollama (local LLM server)
- koesn/llama3-openbiollm-8b model

### Deployment Configuration

- Backend port: 8000
- Frontend dev server: 5173
- Ollama API: http://localhost:11434
- Database: diagnosis_db
- CORS origin: http://localhost:5173

## Components and Interfaces

### Backend Components

#### 1. Main Application (`main.py`)

Entry point for the FastAPI application. Configures CORS, registers routers, and initializes middleware.

```python
# Key responsibilities:
# - Initialize FastAPI app
# - Configure CORS middleware
# - Register API routers
# - Initialize database tables
# - Provide health check endpoint
```

#### 2. Database Layer (`database.py`, `models.py`)

**database.py**: Manages SQLAlchemy engine and session creation with connection pooling.

```python
# Configuration:
# - pool_pre_ping=True (connection validation)
# - PyMySQL driver
# - utf8mb4 character set
```

**models.py**: Defines SQLAlchemy ORM models for database tables.

```python
class Patient:
    id: int (primary key)
    name: str
    age: int
    gender: str
    blood_type: str
    allergies: text
    chronic_conditions: text
    created_at: datetime

class Visit:
    id: int (primary key)
    patient_id: int (foreign key)
    symptoms: text
    raw_assessment: longtext
    possible_conditions: text (JSON)
    red_flags: text (JSON)
    recommendation: text
    urgency: str
    created_at: datetime
```

#### 3. Schemas (`schemas/`)

Pydantic models for request/response validation.

**patient.py**:
```python
class PatientCreate:
    name: str
    age: int
    gender: str
    blood_type: str
    allergies: str
    chronic_conditions: str

class PatientResponse:
    id: int
    name: str
    age: int
    gender: str
    blood_type: str
    allergies: str
    chronic_conditions: str
    created_at: datetime
```

**visit.py**:
```python
class DiagnosisRequest:
    patient_id: int
    symptoms: str

class DiagnosisResponse:
    visit_id: int
    possible_conditions: list[dict]
    red_flags: list[str]
    recommendation: str
    urgency: str
    raw_assessment: str
```

#### 4. Routers (`routers/`)

**patients.py**: Patient management endpoints
- POST /patients - Create new patient
- GET /patients - List all patients
- GET /patients/{id} - Get patient details
- GET /patients/{id}/history - Get visit history

**diagnoses.py**: Diagnosis endpoints
- POST /diagnose - Submit symptoms and get diagnosis
- GET /diagnose/{visit_id} - Get specific visit details

#### 5. Services (`services/`)

**patient_service.py**: Business logic for patient operations
- Create patient with validation
- Retrieve patient by ID
- List all patients
- Get patient visit history

**diagnosis_service.py**: Business logic for diagnosis operations
- Orchestrate diagnosis workflow
- Retrieve medical history context
- Store visit records
- Parse AI responses

**ollama_client.py**: AI service integration
- Implement two-call strategy
- First call: Generate free-text assessment
- Second call: Convert to structured JSON
- Handle timeouts and errors
- Configure temperature settings (0.2 for assessment, 0.1 for JSON)

#### 6. Prompt Builder (`prompt_builder.py`)

Constructs prompts for Ollama calls including patient context.

```python
def build_assessment_prompt(patient, history, symptoms):
    # Include patient demographics
    # Include allergies and chronic conditions
    # Include past visit summaries
    # Include current symptoms
    # Return formatted prompt string

def build_json_conversion_prompt(raw_assessment):
    # Provide JSON schema
    # Include raw assessment text
    # Request structured output
```

#### 7. Middleware (`middleware/`)

**error_handler.py**: Global exception handling
- Catch database errors
- Catch AI service errors
- Catch validation errors
- Return appropriate HTTP status codes and messages

#### 8. Configuration (`core/config.py`)

Environment-based configuration management.

```python
class Settings:
    DATABASE_URL: str
    OLLAMA_URL: str
    OLLAMA_MODEL: str
    CORS_ORIGINS: list[str]
    API_TIMEOUT: int = 120
```

### Frontend Components

#### 1. Pages

**Login.jsx**: Patient selection interface
- Display list of registered patients
- Patient card selection
- Store selected patient in localStorage
- Navigate to symptoms page

**Register.jsx**: New patient registration form
- Input fields for all medical profile data
- Blood type dropdown
- Form validation
- Submit to backend API

**Symptoms.jsx**: Symptom input interface
- Check patient authentication
- Text area for symptom description
- Submit button with validation
- Loading indicator during processing
- Navigate to result page on completion

**Result.jsx**: Diagnosis display
- Show possible conditions with likelihood
- Display red flags prominently
- Show recommendations
- Display urgency level
- Show medical disclaimer
- Option to view full raw assessment

**History.jsx**: Visit history viewer
- List all past visits
- Display date, symptoms, urgency
- Expandable cards for full details
- Navigate to specific visit results

#### 2. Components

**PatientCard.jsx**: Reusable patient display card
- Show patient name, age, gender
- Show blood type
- Clickable for selection

**DiagnosisCard.jsx**: Reusable diagnosis display
- Show possible conditions
- Show urgency badge
- Show timestamp

**RedFlagAlert.jsx**: Prominent red flag display
- Alert styling
- List of red flag symptoms
- Urgent action message

**Disclaimer.jsx**: Medical disclaimer component
- Standard disclaimer text
- Displayed on all diagnosis results

#### 3. Services

**api.js**: Axios-based API client
- Configure base URL
- Define all API endpoints
- Handle request/response interceptors
- Error handling

```javascript
const api = {
  createPatient: (data) => axios.post('/patients', data),
  getPatients: () => axios.get('/patients'),
  getPatient: (id) => axios.get(`/patients/${id}`),
  getHistory: (id) => axios.get(`/patients/${id}/history`),
  submitDiagnosis: (data) => axios.post('/diagnose', data),
  getVisit: (id) => axios.get(`/diagnose/${id}`)
}
```

### API Interface Specification

#### Patient Endpoints

**POST /patients**
```json
Request:
{
  "name": "string",
  "age": integer,
  "gender": "string",
  "blood_type": "string",
  "allergies": "string",
  "chronic_conditions": "string"
}

Response: 201 Created
{
  "id": integer,
  "name": "string",
  "age": integer,
  "gender": "string",
  "blood_type": "string",
  "allergies": "string",
  "chronic_conditions": "string",
  "created_at": "datetime"
}
```

**GET /patients**
```json
Response: 200 OK
[
  {
    "id": integer,
    "name": "string",
    "age": integer,
    "gender": "string",
    "blood_type": "string",
    "created_at": "datetime"
  }
]
```

**GET /patients/{id}**
```json
Response: 200 OK
{
  "id": integer,
  "name": "string",
  "age": integer,
  "gender": "string",
  "blood_type": "string",
  "allergies": "string",
  "chronic_conditions": "string",
  "created_at": "datetime"
}

Error: 404 Not Found
{
  "detail": "Patient not found"
}
```

**GET /patients/{id}/history**
```json
Response: 200 OK
[
  {
    "id": integer,
    "patient_id": integer,
    "symptoms": "string",
    "possible_conditions": [{"condition": "string", "likelihood": "string", "explanation": "string"}],
    "red_flags": ["string"],
    "recommendation": "string",
    "urgency": "string",
    "created_at": "datetime"
  }
]
```

#### Diagnosis Endpoints

**POST /diagnose**
```json
Request:
{
  "patient_id": integer,
  "symptoms": "string"
}

Response: 200 OK
{
  "visit_id": integer,
  "possible_conditions": [
    {
      "condition": "string",
      "likelihood": "high|medium|low",
      "explanation": "string"
    }
  ],
  "red_flags": ["string"],
  "recommendation": "string",
  "urgency": "immediate|within 24h|schedule appointment|monitor at home",
  "raw_assessment": "string"
}

Error: 404 Not Found
{
  "detail": "Patient not found"
}

Error: 503 Service Unavailable
{
  "detail": "AI service unavailable"
}
```

**GET /diagnose/{visit_id}**
```json
Response: 200 OK
{
  "id": integer,
  "patient_id": integer,
  "symptoms": "string",
  "possible_conditions": [...],
  "red_flags": [...],
  "recommendation": "string",
  "urgency": "string",
  "raw_assessment": "string",
  "created_at": "datetime"
}
```

**GET /health**
```json
Response: 200 OK
{
  "status": "healthy",
  "database": "connected"
}

Error: 503 Service Unavailable
{
  "status": "unhealthy",
  "database": "disconnected"
}
```

## Data Models

### Database Schema

#### Patients Table

```sql
CREATE TABLE patients (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    age INT,
    gender VARCHAR(50),
    blood_type VARCHAR(10),
    allergies TEXT,
    chronic_conditions TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
```

#### Visits Table

```sql
CREATE TABLE visits (
    id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT NOT NULL,
    symptoms TEXT NOT NULL,
    raw_assessment LONGTEXT,
    possible_conditions TEXT,
    red_flags TEXT,
    recommendation TEXT,
    urgency VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
    INDEX idx_patient_id (patient_id),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
```

### Data Flow

#### Patient Registration Flow

```
User Input → Frontend Validation → POST /patients → 
Backend Validation → Database Insert → Return Patient ID
```

#### Diagnosis Generation Flow

```
Symptom Input → Frontend Validation → POST /diagnose →
Retrieve Patient Profile → Retrieve Medical History →
Build Assessment Prompt → First Ollama Call (Free-text) →
Build JSON Conversion Prompt → Second Ollama Call (Structured) →
Parse JSON Response → Store Visit Record → Return Diagnosis
```

### AI Prompt Structure

#### First Call: Assessment Generation

```
System: You are an expert clinical AI assistant providing preliminary medical assessments. Analyze symptoms considering the patient's complete medical history.

Patient Profile:
- Name: {name}
- Age: {age}
- Gender: {gender}
- Blood Type: {blood_type}
- Allergies: {allergies}
- Chronic Conditions: {chronic_conditions}

Medical History:
{past_visits_summary}

Current Symptoms:
{symptoms}

Provide a detailed medical assessment including possible conditions, red flags, recommendations, and urgency level.
```

Temperature: 0.2 (balanced creativity and consistency)
Timeout: 120 seconds

#### Second Call: JSON Conversion

```
System: You are a JSON converter. Convert the following medical assessment into structured JSON format.

Required JSON structure:
{
  "possible_conditions": [
    {"condition": "string", "likelihood": "high|medium|low", "explanation": "string"}
  ],
  "red_flags": ["string"],
  "recommendation": "string",
  "urgency": "immediate|within 24h|schedule appointment|monitor at home"
}

Medical Assessment:
{raw_assessment}

Return only valid JSON.
```

Temperature: 0.1 (maximum consistency)
Timeout: 120 seconds


## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Patient Registration Round Trip

*For any* valid patient data with all required fields (name, age, gender, blood_type, allergies, chronic_conditions), registering the patient and then retrieving it by the returned ID should return equivalent patient data.

**Validates: Requirements 1.1, 1.3, 1.4, 2.2**

### Property 2: Empty Name Rejection

*For any* patient registration request where the name field is empty, contains only whitespace, or is null, the Backend_API should reject the request with a validation error.

**Validates: Requirements 1.2**

### Property 3: Long Text Field Persistence

*For any* patient with very long strings (>10,000 characters) in allergies or chronic_conditions fields, the data should round-trip correctly through registration and retrieval without truncation.

**Validates: Requirements 1.5, 7.3, 7.4**

### Property 4: Blood Type Validation

*For any* blood type value from the set {A+, A-, B+, B-, AB+, AB-, O+, O-}, the Backend_API should accept it, and for any value not in this set, the Backend_API should reject it with a validation error.

**Validates: Requirements 1.6**

### Property 5: Patient Listing Completeness

*For any* number of patients created in the system, requesting the patient list should return exactly that number of patients with their basic information.

**Validates: Requirements 2.1**

### Property 6: Invalid Patient ID Returns 404

*For any* patient ID that does not exist in the database, requesting that patient should return a 404 error with an appropriate error message.

**Validates: Requirements 2.3**

### Property 7: Patient Selection Persistence

*For any* patient selected in the frontend, the patient ID should be stored in localStorage and retrievable for subsequent operations.

**Validates: Requirements 2.5**

### Property 8: Unauthenticated Symptom Submission Blocked

*For any* attempt to submit symptoms without a patient ID in localStorage, the Frontend_App should block the submission or redirect to the login page.

**Validates: Requirements 3.2, 12.6**

### Property 9: Symptom Submission Includes Required Fields

*For any* symptom submission from the frontend, the API request should contain both patient_id and symptoms fields.

**Validates: Requirements 3.3**

### Property 10: Empty Symptom Rejection

*For any* symptom input that is empty or contains only whitespace, the Frontend_App should prevent submission and display a validation error.

**Validates: Requirements 3.4**

### Property 11: Loading State During Processing

*For any* diagnosis request in progress, the Frontend_App should display a loading indicator until the response is received.

**Validates: Requirements 3.5, 13.5**

### Property 12: Medical History Retrieval and Ordering

*For any* patient with multiple visits created at different timestamps, requesting the patient's history should return all visits ordered by created_at in descending order (most recent first).

**Validates: Requirements 4.2, 8.1**

### Property 13: Patient Context in AI Prompt

*For any* diagnosis request, the prompt sent to the AI service should contain the patient's name, age, gender, blood_type, allergies, and chronic_conditions.

**Validates: Requirements 4.1, 4.3, 4.4**

### Property 14: Two-Call AI Strategy

*For any* diagnosis request, the AI service should make exactly two calls to Ollama: first for free-text assessment, then for JSON conversion.

**Validates: Requirements 5.1, 5.2, 5.6**

### Property 15: Ollama Configuration Consistency

*For any* call to Ollama, the request should use the model "koesn/llama3-openbiollm-8b" and connect to "http://localhost:11434".

**Validates: Requirements 5.3, 5.4**

### Property 16: Structured Diagnosis Parsing

*For any* valid JSON response from the second Ollama call, parsing should successfully extract possible_conditions, red_flags, recommendation, and urgency fields.

**Validates: Requirements 5.7**

### Property 17: Diagnosis Structure Completeness

*For any* diagnosis generated by the system, it should contain: a list of possible_conditions with likelihood values from {high, medium, low}, a non-empty explanation for each condition, a red_flags list (possibly empty), a non-empty recommendation, and an urgency value from {immediate, within 24h, schedule appointment, monitor at home}.

**Validates: Requirements 6.1, 6.2, 6.3, 6.4, 6.5**

### Property 18: Raw Assessment Preservation

*For any* diagnosis, the raw_assessment field should contain the complete text response from the first Ollama call without modification.

**Validates: Requirements 6.6**

### Property 19: Visit Persistence Round Trip

*For any* diagnosis generated, a visit record should be immediately created in the database, and retrieving that visit by the returned visit_id should return all stored fields (patient_id, symptoms, raw_assessment, possible_conditions, red_flags, recommendation, urgency, created_at).

**Validates: Requirements 7.1, 7.2, 7.6, 8.4**

### Property 20: JSON Serialization Round Trip

*For any* possible_conditions list and red_flags list, serializing to JSON for database storage and then deserializing should produce equivalent data structures.

**Validates: Requirements 7.5**

### Property 21: Unicode Character Support

*For any* text containing unicode characters (emoji, non-Latin scripts), storing in the database and retrieving should preserve the characters exactly.

**Validates: Requirements 9.3**

### Property 22: Health Check Database Verification

*For any* request to the /health endpoint, the response should indicate whether the database connection is operational by attempting a database query.

**Validates: Requirements 10.2**

### Property 23: Error Response Structure

*For any* error condition in the Backend_API, the response should include an appropriate HTTP status code (4xx or 5xx) and a JSON body containing an error message.

**Validates: Requirements 13.1**

### Property 24: Error Display in Frontend

*For any* error response received by the Frontend_App, a user-friendly error message should be displayed to the user.

**Validates: Requirements 13.4**

### Property 25: Result Display After Completion

*For any* successful diagnosis completion, the Frontend_App should navigate to the result page and display the diagnosis information.

**Validates: Requirements 14.4**

## Error Handling

### Backend Error Handling

**Database Errors:**
- Connection failures: Return 503 Service Unavailable with message "Database connection failed"
- Query errors: Return 500 Internal Server Error with sanitized error message
- Constraint violations: Return 400 Bad Request with validation details
- Not found errors: Return 404 Not Found with specific resource message

**AI Service Errors:**
- Ollama connection timeout: Return 503 Service Unavailable with message "AI service unavailable"
- Ollama response timeout (>120s): Return 504 Gateway Timeout with message "AI processing timeout"
- Invalid JSON from Ollama: Retry JSON conversion once, then return 500 with message "AI response parsing failed"
- Empty response from Ollama: Return 500 with message "AI service returned empty response"

**Validation Errors:**
- Missing required fields: Return 422 Unprocessable Entity with field-specific messages
- Invalid field values: Return 422 Unprocessable Entity with validation details
- Invalid blood type: Return 422 with message "Blood type must be one of: A+, A-, B+, B-, AB+, AB-, O+, O-"
- Empty name: Return 422 with message "Patient name is required"
- Empty symptoms: Return 422 with message "Symptoms description is required"

**Middleware Error Handler:**
```python
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    if isinstance(exc, SQLAlchemyError):
        return JSONResponse(
            status_code=503,
            content={"detail": "Database error occurred"}
        )
    elif isinstance(exc, HTTPException):
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.detail}
        )
    else:
        logger.error(f"Unhandled exception: {exc}")
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal server error"}
        )
```

### Frontend Error Handling

**API Request Errors:**
- Network errors: Display "Unable to connect to server. Please check your connection."
- 404 errors: Display "Resource not found. Please try again."
- 422 validation errors: Display specific field validation messages
- 500 errors: Display "Server error occurred. Please try again later."
- 503 errors: Display "Service temporarily unavailable. Please try again in a moment."
- Timeout errors: Display "Request timed out. The server may be processing your request."

**Form Validation:**
- Empty required fields: Display inline validation messages
- Invalid formats: Display format requirements
- Prevent submission until validation passes

**Loading States:**
- Show loading spinner during API calls
- Disable submit buttons during processing
- Display estimated time for diagnosis requests (20-30 seconds)
- Allow cancellation of long-running requests

**Error Recovery:**
- Provide "Try Again" buttons for failed operations
- Preserve form data after errors
- Clear error messages when user corrects input
- Log errors to console for debugging

### Error Logging

**Backend Logging:**
```python
import logging

logger = logging.getLogger(__name__)

# Log levels:
# - ERROR: Database failures, AI service failures, unhandled exceptions
# - WARNING: Validation failures, retry attempts
# - INFO: Successful operations, API calls
# - DEBUG: Detailed request/response data
```

**Log Format:**
```
[timestamp] [level] [module] - message
[context: request_id, patient_id, visit_id]
```

## Testing Strategy

### Dual Testing Approach

The testing strategy employs both unit tests and property-based tests to ensure comprehensive coverage:

**Unit Tests** focus on:
- Specific examples demonstrating correct behavior
- Edge cases and boundary conditions
- Error handling scenarios
- Integration points between components
- Configuration verification

**Property-Based Tests** focus on:
- Universal properties that hold for all inputs
- Comprehensive input coverage through randomization
- Round-trip properties (serialization, database operations)
- Invariants that must be maintained
- Input validation across wide ranges

Together, unit tests catch concrete bugs in specific scenarios, while property tests verify general correctness across all possible inputs.

### Property-Based Testing Configuration

**Framework Selection:**
- Python backend: Use `hypothesis` library
- JavaScript frontend: Use `fast-check` library

**Test Configuration:**
- Minimum 100 iterations per property test (due to randomization)
- Each property test must reference its design document property
- Tag format: `# Feature: medical-diagnosis-app, Property {number}: {property_text}`

**Example Property Test Structure (Python):**
```python
from hypothesis import given, strategies as st
import pytest

@given(
    name=st.text(min_size=1, max_size=255),
    age=st.integers(min_value=0, max_value=150),
    gender=st.text(min_size=1, max_size=50),
    blood_type=st.sampled_from(['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-']),
    allergies=st.text(),
    chronic_conditions=st.text()
)
@pytest.mark.property_test
def test_patient_registration_round_trip(name, age, gender, blood_type, allergies, chronic_conditions):
    """
    Feature: medical-diagnosis-app, Property 1: Patient Registration Round Trip
    For any valid patient data, registering and retrieving should return equivalent data.
    """
    # Create patient
    patient_data = {
        "name": name,
        "age": age,
        "gender": gender,
        "blood_type": blood_type,
        "allergies": allergies,
        "chronic_conditions": chronic_conditions
    }
    response = client.post("/patients", json=patient_data)
    assert response.status_code == 201
    patient_id = response.json()["id"]
    
    # Retrieve patient
    get_response = client.get(f"/patients/{patient_id}")
    assert get_response.status_code == 200
    retrieved = get_response.json()
    
    # Verify equivalence
    assert retrieved["name"] == name
    assert retrieved["age"] == age
    assert retrieved["gender"] == gender
    assert retrieved["blood_type"] == blood_type
    assert retrieved["allergies"] == allergies
    assert retrieved["chronic_conditions"] == chronic_conditions
```

**Example Property Test Structure (JavaScript):**
```javascript
import fc from 'fast-check';
import { describe, it, expect } from 'vitest';

describe('Patient Selection Persistence', () => {
  it('Property 7: For any patient selected, ID should persist in localStorage', () => {
    // Feature: medical-diagnosis-app, Property 7: Patient Selection Persistence
    fc.assert(
      fc.property(
        fc.integer({ min: 1, max: 1000000 }),
        (patientId) => {
          // Clear localStorage
          localStorage.clear();
          
          // Simulate patient selection
          selectPatient(patientId);
          
          // Verify persistence
          const storedId = localStorage.getItem('patientId');
          expect(parseInt(storedId)).toBe(patientId);
        }
      ),
      { numRuns: 100 }
    );
  });
});
```

### Unit Test Coverage

**Backend Unit Tests:**

1. **Patient Service Tests:**
   - Test patient creation with valid data
   - Test patient creation with missing name (should fail)
   - Test patient retrieval by valid ID
   - Test patient retrieval by invalid ID (should return 404)
   - Test patient listing returns all patients
   - Test blood type validation accepts valid types
   - Test blood type validation rejects invalid types

2. **Diagnosis Service Tests:**
   - Test diagnosis request with valid patient and symptoms
   - Test diagnosis request with invalid patient ID (should fail)
   - Test diagnosis request with empty symptoms (should fail)
   - Test medical history retrieval includes all past visits
   - Test visit persistence stores all fields correctly

3. **Ollama Client Tests:**
   - Test two-call strategy makes exactly two requests
   - Test first call uses temperature 0.2
   - Test second call uses temperature 0.1
   - Test correct model is used in both calls
   - Test timeout handling (mock timeout scenario)
   - Test connection failure handling (mock connection error)
   - Test JSON parsing from second call response

4. **Prompt Builder Tests:**
   - Test assessment prompt includes patient profile fields
   - Test assessment prompt includes medical history
   - Test assessment prompt includes current symptoms
   - Test JSON conversion prompt includes raw assessment
   - Test prompt includes allergies and chronic conditions

5. **API Endpoint Tests:**
   - Test POST /patients returns 201 with patient data
   - Test GET /patients returns list of patients
   - Test GET /patients/{id} returns patient details
   - Test GET /patients/{id}/history returns visits ordered by date
   - Test POST /diagnose returns diagnosis with visit_id
   - Test GET /diagnose/{visit_id} returns visit details
   - Test GET /health returns 200 when database is connected
   - Test GET /health returns 503 when database is disconnected

6. **Database Tests:**
   - Test connection pool configuration includes pool_pre_ping
   - Test PyMySQL driver is used
   - Test utf8mb4 character set preserves unicode
   - Test LONGTEXT field stores very long text (>100,000 chars)
   - Test JSON serialization/deserialization for conditions and red_flags

7. **Error Handling Tests:**
   - Test database connection failure returns 503
   - Test Ollama connection failure returns 503
   - Test validation errors return 422 with details
   - Test not found errors return 404
   - Test internal errors return 500

**Frontend Unit Tests:**

1. **Component Tests:**
   - Test Login page displays patient list
   - Test Register page has all required form fields
   - Test Symptoms page has text input for symptoms
   - Test Result page displays diagnosis information
   - Test History page displays list of visits
   - Test PatientCard renders patient information
   - Test DiagnosisCard renders diagnosis summary
   - Test RedFlagAlert displays red flags prominently
   - Test Disclaimer component displays medical disclaimer

2. **Navigation Tests:**
   - Test route / renders Login page
   - Test route /register renders Register page
   - Test route /symptoms renders Symptoms page
   - Test route /result renders Result page
   - Test route /history renders History page
   - Test accessing /symptoms without auth redirects to /

3. **Form Validation Tests:**
   - Test registration form validates required fields
   - Test symptom form validates non-empty input
   - Test symptom form blocks submission with empty input
   - Test error messages display for validation failures

4. **API Integration Tests:**
   - Test patient selection stores ID in localStorage
   - Test symptom submission sends patient_id and symptoms
   - Test loading indicator shows during API calls
   - Test error messages display for API failures
   - Test results display after successful diagnosis

5. **Error Display Tests:**
   - Test 404 errors show "not found" message
   - Test 503 errors show "service unavailable" message
   - Test network errors show connection message
   - Test timeout errors show timeout message

### Integration Tests

1. **End-to-End Patient Flow:**
   - Register new patient → Select patient → Submit symptoms → View diagnosis → Check history

2. **Database Integration:**
   - Test patient creation persists to database
   - Test visit creation persists to database
   - Test history retrieval queries database correctly

3. **AI Service Integration:**
   - Test diagnosis request triggers two Ollama calls
   - Test Ollama responses are parsed correctly
   - Test diagnosis results are stored in database

4. **CORS Integration:**
   - Test frontend can make requests to backend
   - Test CORS headers are present in responses

### Test Execution

**Backend Tests:**
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=. --cov-report=html

# Run only property tests
pytest -m property_test

# Run only unit tests
pytest -m "not property_test"
```

**Frontend Tests:**
```bash
# Run all tests
npm test

# Run with coverage
npm test -- --coverage

# Run in watch mode
npm test -- --watch
```

### Continuous Integration

- Run all tests on every commit
- Require 80% code coverage for backend
- Require 70% code coverage for frontend
- Run property tests with 100 iterations minimum
- Fail build on any test failure
- Generate and archive coverage reports

