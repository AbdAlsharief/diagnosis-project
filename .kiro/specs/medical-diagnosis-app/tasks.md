# Implementation Plan: Medical Diagnosis Application

## Overview

This implementation plan breaks down the medical diagnosis application into discrete coding tasks. The system consists of a FastAPI backend (Python), React frontend (JavaScript), MySQL database, and Ollama AI integration. Tasks are organized to build incrementally, with testing integrated throughout to catch errors early.

## Tasks

- [x] 1. Backend project setup and configuration
  - [x] 1.1 Initialize Python project structure and dependencies
    - Create backend directory structure (routers/, services/, schemas/, core/, middleware/)
    - Create requirements.txt with FastAPI, SQLAlchemy, PyMySQL, Pydantic v2, python-dotenv, httpx, hypothesis
    - Create .env.example file with DATABASE_URL, OLLAMA_URL, OLLAMA_MODEL, CORS_ORIGINS
    - _Requirements: 9.2, 11.1_

  - [x] 1.2 Implement database configuration with connection pooling
    - Create database.py with SQLAlchemy engine configuration
    - Configure pool_pre_ping=True for connection validation
    - Configure PyMySQL driver with utf8mb4 character set
    - Create get_db() dependency function for FastAPI
    - _Requirements: 9.1, 9.2, 9.3_

  - [x] 1.3 Implement configuration management
    - Create core/config.py with Settings class using pydantic-settings
    - Load environment variables for DATABASE_URL, OLLAMA_URL, OLLAMA_MODEL, CORS_ORIGINS, API_TIMEOUT
    - _Requirements: 5.4_

  - [x] 1.4 Create database models
    - Create models.py with Patient model (id, name, age, gender, blood_type, allergies, chronic_conditions, created_at)
    - Create Visit model (id, patient_id, symptoms, raw_assessment, possible_conditions, red_flags, recommendation, urgency, created_at)
    - Configure TEXT fields for allergies, chronic_conditions, symptoms, possible_conditions, red_flags, recommendation
    - Configure LONGTEXT field for raw_assessment
    - Add foreign key relationship from Visit to Patient with cascade delete
    - Add indexes on patient_id and created_at
    - _Requirements: 1.5, 7.2, 7.3, 7.4, 7.5_

- [x] 2. Backend schemas and validation
  - [x] 2.1 Create patient schemas
    - Create schemas/patient.py with PatientCreate schema (name, age, gender, blood_type, allergies, chronic_conditions)
    - Create PatientResponse schema with all fields including id and created_at
    - Add blood type validation using Literal type for {A+, A-, B+, B-, AB+, AB-, O+, O-}
    - Add name validation to ensure non-empty string
    - _Requirements: 1.1, 1.2, 1.6_

  - [x] 2.2 Create visit and diagnosis schemas
    - Create schemas/visit.py with DiagnosisRequest schema (patient_id, symptoms)
    - Create DiagnosisResponse schema (visit_id, possible_conditions, red_flags, recommendation, urgency, raw_assessment)
    - Create VisitResponse schema with all visit fields
    - Define PossibleCondition schema (condition, likelihood, explanation)
    - Add urgency validation using Literal type for {immediate, within 24h, schedule appointment, monitor at home}
    - Add symptoms validation to ensure non-empty string
    - _Requirements: 3.4, 6.1, 6.2, 6.3, 6.4, 6.5, 6.6_

- [x] 3. AI service integration
  - [x] 3.1 Implement prompt builder
    - Create prompt_builder.py with build_assessment_prompt() function
    - Include patient demographics (name, age, gender, blood_type) in prompt
    - Include allergies and chronic_conditions in prompt
    - Include past visit summaries from medical history
    - Include current symptoms in prompt
    - Create build_json_conversion_prompt() function with JSON schema definition
    - _Requirements: 4.1, 4.3, 4.4, 5.5_

  - [x] 3.2 Implement Ollama client with two-call strategy
    - Create services/ollama_client.py with OllamaClient class
    - Implement first_call_assessment() method using temperature=0.2, timeout=120s
    - Implement second_call_json_conversion() method using temperature=0.1, timeout=120s
    - Configure model as "koesn/llama3-openbiollm-8b" and base URL as http://localhost:11434
    - Implement error handling for connection failures and timeouts
    - Implement JSON parsing with retry logic for invalid responses
    - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.6, 13.2_

  - [ ]* 3.3 Write property test for two-call strategy
    - **Property 14: Two-Call AI Strategy**
    - **Validates: Requirements 5.1, 5.2, 5.6**
    - Verify exactly two calls are made to Ollama for any diagnosis request

  - [ ]* 3.4 Write property test for Ollama configuration
    - **Property 15: Ollama Configuration Consistency**
    - **Validates: Requirements 5.3, 5.4**
    - Verify correct model and URL are used for all Ollama calls

- [x] 4. Patient service implementation
  - [x] 4.1 Implement patient service
    - Create services/patient_service.py with PatientService class
    - Implement create_patient() method with validation
    - Implement get_patient() method returning patient by ID or raising 404
    - Implement list_patients() method returning all patients
    - Implement get_patient_history() method returning visits ordered by created_at DESC
    - _Requirements: 1.1, 1.2, 1.3, 1.4, 2.1, 2.2, 2.3, 4.2, 8.1_

  - [ ]* 4.2 Write property test for patient registration round trip
    - **Property 1: Patient Registration Round Trip**
    - **Validates: Requirements 1.1, 1.3, 1.4, 2.2**
    - Verify registering and retrieving patient returns equivalent data

  - [ ]* 4.3 Write property test for empty name rejection
    - **Property 2: Empty Name Rejection**
    - **Validates: Requirements 1.2**
    - Verify empty or whitespace-only names are rejected

  - [ ]* 4.4 Write property test for long text field persistence
    - **Property 3: Long Text Field Persistence**
    - **Validates: Requirements 1.5, 7.3, 7.4**
    - Verify very long strings (>10,000 chars) in allergies/chronic_conditions persist correctly

  - [ ]* 4.5 Write property test for blood type validation
    - **Property 4: Blood Type Validation**
    - **Validates: Requirements 1.6**
    - Verify valid blood types are accepted and invalid ones are rejected

  - [ ]* 4.6 Write property test for patient listing completeness
    - **Property 5: Patient Listing Completeness**
    - **Validates: Requirements 2.1**
    - Verify patient list returns exactly the number of patients created

  - [ ]* 4.7 Write property test for invalid patient ID
    - **Property 6: Invalid Patient ID Returns 404**
    - **Validates: Requirements 2.3**
    - Verify non-existent patient IDs return 404 errors

- [x] 5. Diagnosis service implementation
  - [x] 5.1 Implement diagnosis service
    - Create services/diagnosis_service.py with DiagnosisService class
    - Implement get_medical_context() method to retrieve patient profile and history
    - Implement generate_diagnosis() method orchestrating the two-call AI workflow
    - Implement parse_diagnosis_response() method to extract structured data from JSON
    - Implement store_visit() method to persist visit records immediately after diagnosis
    - _Requirements: 4.1, 4.2, 5.7, 7.1, 7.2, 7.6_

  - [ ]* 5.2 Write property test for medical history retrieval and ordering
    - **Property 12: Medical History Retrieval and Ordering**
    - **Validates: Requirements 4.2, 8.1**
    - Verify visits are returned in descending order by created_at

  - [ ]* 5.3 Write property test for patient context in AI prompt
    - **Property 13: Patient Context in AI Prompt**
    - **Validates: Requirements 4.1, 4.3, 4.4**
    - Verify all patient profile fields are included in AI prompt

  - [ ]* 5.4 Write property test for structured diagnosis parsing
    - **Property 16: Structured Diagnosis Parsing**
    - **Validates: Requirements 5.7**
    - Verify valid JSON responses are parsed correctly

  - [ ]* 5.5 Write property test for diagnosis structure completeness
    - **Property 17: Diagnosis Structure Completeness**
    - **Validates: Requirements 6.1, 6.2, 6.3, 6.4, 6.5**
    - Verify all required diagnosis fields are present with valid values

  - [ ]* 5.6 Write property test for raw assessment preservation
    - **Property 18: Raw Assessment Preservation**
    - **Validates: Requirements 6.6**
    - Verify raw assessment text is stored without modification

  - [ ]* 5.7 Write property test for visit persistence round trip
    - **Property 19: Visit Persistence Round Trip**
    - **Validates: Requirements 7.1, 7.2, 7.6, 8.4**
    - Verify visit records can be stored and retrieved with all fields intact

  - [ ]* 5.8 Write property test for JSON serialization round trip
    - **Property 20: JSON Serialization Round Trip**
    - **Validates: Requirements 7.5**
    - Verify possible_conditions and red_flags serialize/deserialize correctly

  - [ ]* 5.9 Write property test for unicode character support
    - **Property 21: Unicode Character Support**
    - **Validates: Requirements 9.3**
    - Verify unicode characters persist correctly through database operations

- [x] 6. API routers and endpoints
  - [x] 6.1 Implement patient router
    - Create routers/patients.py with APIRouter
    - Implement POST /patients endpoint calling patient_service.create_patient()
    - Implement GET /patients endpoint calling patient_service.list_patients()
    - Implement GET /patients/{id} endpoint calling patient_service.get_patient()
    - Implement GET /patients/{id}/history endpoint calling patient_service.get_patient_history()
    - Add proper response models and status codes (201 for creation, 200 for retrieval, 404 for not found)
    - _Requirements: 1.1, 1.3, 1.4, 2.1, 2.2, 2.3, 8.1_

  - [x] 6.2 Implement diagnosis router
    - Create routers/diagnoses.py with APIRouter
    - Implement POST /diagnose endpoint calling diagnosis_service.generate_diagnosis()
    - Implement GET /diagnose/{visit_id} endpoint retrieving visit by ID
    - Add error handling for patient not found (404) and AI service unavailable (503)
    - _Requirements: 3.3, 8.4, 13.2_

  - [ ]* 6.3 Write unit tests for patient endpoints
    - Test POST /patients returns 201 with patient data
    - Test GET /patients returns list of patients
    - Test GET /patients/{id} returns patient details
    - Test GET /patients/{id}/history returns visits ordered by date
    - Test invalid patient ID returns 404

  - [ ]* 6.4 Write unit tests for diagnosis endpoints
    - Test POST /diagnose returns diagnosis with visit_id
    - Test POST /diagnose with invalid patient returns 404
    - Test GET /diagnose/{visit_id} returns visit details

- [-] 7. Middleware and error handling
  - [x] 7.1 Implement global error handler middleware
    - Create middleware/error_handler.py with exception handlers
    - Handle SQLAlchemyError returning 503 with "Database error occurred"
    - Handle HTTPException returning appropriate status code and detail
    - Handle generic exceptions returning 500 with "Internal server error"
    - Add logging for all errors with context (request_id, patient_id, visit_id)
    - _Requirements: 13.1, 13.3_

  - [ ]* 7.2 Write unit tests for error handling
    - Test database connection failure returns 503
    - Test validation errors return 422 with details
    - Test not found errors return 404
    - Test internal errors return 500

- [x] 8. Main application setup
  - [x] 8.1 Implement FastAPI main application
    - Create main.py with FastAPI app initialization
    - Configure CORS middleware with origin http://localhost:5173
    - Register patient and diagnosis routers
    - Create database tables on startup using Base.metadata.create_all()
    - Implement GET /health endpoint checking database connectivity
    - _Requirements: 10.1, 10.2, 10.3, 11.1, 11.2, 11.3_

  - [ ]* 8.2 Write property test for health check database verification
    - **Property 22: Health Check Database Verification**
    - **Validates: Requirements 10.2**
    - Verify health endpoint indicates database connection status

  - [ ]* 8.3 Write unit test for CORS configuration
    - Test CORS headers are present in responses
    - Test allowed origins, methods, and headers

- [x] 9. Checkpoint - Backend implementation complete
  - Ensure all backend tests pass, ask the user if questions arise.

- [x] 10. Frontend project setup
  - [x] 10.1 Initialize React project with Vite
    - Create frontend directory using Vite with React template
    - Install dependencies: react-router-dom, axios
    - Install dev dependencies: vitest, @testing-library/react, @testing-library/jest-dom, fast-check
    - Configure Vite for port 5173
    - _Requirements: 12.1, 12.2, 12.3, 12.4, 12.5_

  - [x] 10.2 Create API client service
    - Create services/api.js with axios instance configured for http://localhost:8000
    - Implement createPatient(data) function
    - Implement getPatients() function
    - Implement getPatient(id) function
    - Implement getHistory(id) function
    - Implement submitDiagnosis(data) function
    - Implement getVisit(id) function
    - Add request/response interceptors for error handling
    - _Requirements: 1.1, 2.1, 2.2, 3.3, 8.1, 8.4_

- [x] 11. Frontend routing and navigation
  - [x] 11.1 Implement React Router configuration
    - Create App.jsx with BrowserRouter and Routes
    - Define route / for Login page
    - Define route /register for Register page
    - Define route /symptoms for Symptoms page (protected)
    - Define route /result for Result page
    - Define route /history for History page
    - _Requirements: 12.1, 12.2, 12.3, 12.4, 12.5_

  - [x] 11.2 Implement authentication guard
    - Create ProtectedRoute component checking localStorage for patientId
    - Redirect to / if no patientId found
    - Wrap /symptoms route with ProtectedRoute
    - _Requirements: 3.2, 12.6_

  - [ ]* 11.3 Write property test for patient selection persistence
    - **Property 7: Patient Selection Persistence**
    - **Validates: Requirements 2.5**
    - Verify patient ID persists in localStorage after selection

  - [ ]* 11.4 Write property test for unauthenticated symptom submission
    - **Property 8: Unauthenticated Symptom Submission Blocked**
    - **Validates: Requirements 3.2, 12.6**
    - Verify symptom submission is blocked without patient ID

- [x] 12. Patient management pages
  - [x] 12.1 Implement Login page
    - Create pages/Login.jsx fetching patient list on mount
    - Display patients using PatientCard components
    - Handle patient selection storing ID in localStorage
    - Navigate to /symptoms after selection
    - Display loading state while fetching patients
    - Display error message if fetch fails
    - _Requirements: 2.1, 2.4, 2.5_

  - [x] 12.2 Implement Register page
    - Create pages/Register.jsx with form for all patient fields
    - Add input fields for name, age, gender, allergies, chronic_conditions
    - Add dropdown for blood_type with options {A+, A-, B+, B-, AB+, AB-, O+, O-}
    - Validate required fields (name)
    - Call api.createPatient() on form submission
    - Navigate to / after successful registration
    - Display error messages for validation failures
    - _Requirements: 1.1, 1.2, 1.6, 13.4_

  - [x] 12.3 Create PatientCard component
    - Create components/PatientCard.jsx displaying patient name, age, gender, blood_type
    - Make card clickable for selection
    - Add visual styling for hover and selection states
    - _Requirements: 2.4_

  - [ ]* 12.4 Write unit tests for Login page
    - Test patient list is displayed
    - Test patient selection stores ID in localStorage
    - Test navigation to /symptoms after selection
    - Test loading state during fetch
    - Test error display on fetch failure

  - [ ]* 12.5 Write unit tests for Register page
    - Test form has all required fields
    - Test form validation for empty name
    - Test blood type dropdown has correct options
    - Test successful registration navigates to /
    - Test error messages display for validation failures

- [x] 13. Symptom input and diagnosis pages
  - [x] 13.1 Implement Symptoms page
    - Create pages/Symptoms.jsx with textarea for symptom input
    - Retrieve patientId from localStorage
    - Validate symptoms are non-empty before submission
    - Call api.submitDiagnosis() with patient_id and symptoms
    - Display loading indicator with estimated time (20-30 seconds) during processing
    - Navigate to /result with diagnosis data after completion
    - Display error messages for submission failures
    - _Requirements: 3.1, 3.3, 3.4, 3.5, 13.4, 13.5, 14.1, 14.2, 14.3, 14.4_

  - [x] 13.2 Implement Result page
    - Create pages/Result.jsx receiving diagnosis data from navigation state
    - Display possible conditions with likelihood badges
    - Display red flags using RedFlagAlert component
    - Display recommendations
    - Display urgency level with appropriate styling
    - Display medical disclaimer using Disclaimer component
    - Add button to view full raw assessment (expandable section)
    - Add button to navigate to /history
    - _Requirements: 6.1, 6.2, 6.3, 6.4, 6.5, 6.6, 6.7_

  - [x] 13.3 Create DiagnosisCard component
    - Create components/DiagnosisCard.jsx displaying visit summary
    - Show date, symptoms (truncated), urgency badge
    - Make card expandable to show full diagnosis details
    - _Requirements: 8.2, 8.3_

  - [x] 13.4 Create RedFlagAlert component
    - Create components/RedFlagAlert.jsx with prominent alert styling
    - Display list of red flag symptoms
    - Show urgent action message
    - _Requirements: 6.3_

  - [x] 13.5 Create Disclaimer component
    - Create components/Disclaimer.jsx with medical disclaimer text
    - Style as informational notice
    - _Requirements: 6.7_

  - [ ]* 13.6 Write property test for symptom submission fields
    - **Property 9: Symptom Submission Includes Required Fields**
    - **Validates: Requirements 3.3**
    - Verify API request contains patient_id and symptoms

  - [ ]* 13.7 Write property test for empty symptom rejection
    - **Property 10: Empty Symptom Rejection**
    - **Validates: Requirements 3.4**
    - Verify empty symptoms are rejected by frontend validation

  - [ ]* 13.8 Write property test for loading state during processing
    - **Property 11: Loading State During Processing**
    - **Validates: Requirements 3.5, 13.5**
    - Verify loading indicator is displayed during diagnosis request

  - [ ]* 13.9 Write unit tests for Symptoms page
    - Test textarea for symptom input exists
    - Test validation prevents empty submission
    - Test loading indicator shows during API call
    - Test navigation to /result after success
    - Test error display on failure

  - [ ]* 13.10 Write unit tests for Result page
    - Test possible conditions are displayed
    - Test red flags are displayed prominently
    - Test recommendations are displayed
    - Test urgency level is displayed
    - Test disclaimer is displayed
    - Test raw assessment is expandable

- [x] 14. Medical history page
  - [x] 14.1 Implement History page
    - Create pages/History.jsx fetching patient history on mount
    - Retrieve patientId from localStorage
    - Call api.getHistory(patientId) to fetch visits
    - Display visits using DiagnosisCard components
    - Sort visits by date descending (most recent first)
    - Display loading state while fetching
    - Display error message if fetch fails
    - Display empty state if no visits exist
    - _Requirements: 8.1, 8.2, 8.3_

  - [ ]* 14.2 Write unit tests for History page
    - Test visit list is displayed
    - Test visits are ordered by date descending
    - Test expandable cards show full details
    - Test loading state during fetch
    - Test error display on fetch failure
    - Test empty state when no visits exist

- [-] 15. Frontend error handling and user feedback
  - [x] 15.1 Implement error handling in API client
    - Add response interceptor in api.js to handle error status codes
    - Map 404 to "Resource not found" message
    - Map 422 to specific validation error messages
    - Map 500 to "Server error occurred" message
    - Map 503 to "Service temporarily unavailable" message
    - Map network errors to "Unable to connect to server" message
    - Map timeout errors to "Request timed out" message
    - _Requirements: 13.1, 13.2, 13.3, 13.4_

  - [ ]* 15.2 Write property test for error response structure
    - **Property 23: Error Response Structure**
    - **Validates: Requirements 13.1**
    - Verify error responses include status code and message

  - [ ]* 15.3 Write property test for error display in frontend
    - **Property 24: Error Display in Frontend**
    - **Validates: Requirements 13.4**
    - Verify user-friendly error messages are displayed

  - [ ]* 15.4 Write property test for result display after completion
    - **Property 25: Result Display After Completion**
    - **Validates: Requirements 14.4**
    - Verify frontend navigates to result page after successful diagnosis

  - [ ]* 15.5 Write unit tests for error handling
    - Test 404 errors show "not found" message
    - Test 503 errors show "service unavailable" message
    - Test network errors show connection message
    - Test timeout errors show timeout message

- [x] 16. Final integration and wiring
  - [x] 16.1 Wire all components together
    - Verify all routes are properly configured
    - Verify all API endpoints are connected to frontend
    - Verify localStorage is used consistently for patient authentication
    - Verify error handling flows work end-to-end
    - Verify loading states work across all pages
    - _Requirements: All requirements_

  - [x] 16.2 Create README documentation
    - Document project structure
    - Document setup instructions (database, Ollama, backend, frontend)
    - Document environment variables
    - Document API endpoints
    - Document testing instructions
    - _Requirements: All requirements_

  - [x] 16.3 Create database initialization script
    - Create script to set up MySQL database
    - Create script to initialize tables
    - Document database connection requirements
    - _Requirements: 9.1, 9.2, 9.3_

- [x] 17. Final checkpoint - Complete system verification
  - Ensure all tests pass, ask the user if questions arise.

## Notes

- Tasks marked with `*` are optional and can be skipped for faster MVP
- Each task references specific requirements for traceability
- Property tests validate universal correctness properties with 100+ iterations
- Unit tests validate specific examples and edge cases
- The two-call AI strategy is critical for reliable JSON output
- Database connection pooling with pool_pre_ping ensures stability
- All text fields use utf8mb4 to support unicode characters
- Frontend uses localStorage for simple patient authentication
- Estimated processing time for diagnosis: 20-30 seconds
