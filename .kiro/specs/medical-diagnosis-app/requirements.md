# Requirements Document

## Introduction

This document specifies the requirements for a medical diagnosis MVP application that enables patients to register, enter symptoms, and receive AI-powered diagnostic assessments from OpenBioLLM-8B running locally via Ollama. The system maintains comprehensive medical histories and references them in every diagnosis to provide personalized medical insights.

## Glossary

- **System**: The complete medical diagnosis application including backend API, frontend interface, and AI integration
- **Backend_API**: FastAPI-based REST API service handling patient data, diagnosis requests, and database operations
- **Frontend_App**: React-based web interface for patient interaction
- **AI_Service**: Ollama local API integration service using OpenBioLLM-8B model
- **Patient**: A registered user of the system with stored medical profile information
- **Medical_Profile**: Patient's comprehensive health information including demographics, blood type, allergies, and chronic conditions
- **Visit**: A single diagnostic session where a patient submits symptoms and receives an AI assessment
- **Diagnosis**: The AI-generated medical assessment including possible conditions, recommendations, and urgency level
- **Medical_History**: Complete collection of all past visits and diagnoses for a specific patient
- **Symptom_Input**: Free-text description of patient's current health concerns
- **Red_Flag**: Critical symptom or condition requiring immediate medical attention
- **Urgency_Level**: Classification of required medical response time (immediate, within 24h, schedule appointment, monitor at home)
- **Database**: MySQL database storing patient profiles and visit records
- **Two_Call_Strategy**: Ollama interaction pattern using separate calls for assessment generation and JSON structuring

## Requirements

### Requirement 1: Patient Registration

**User Story:** As a new patient, I want to register with my comprehensive medical information, so that the AI can provide personalized diagnoses based on my health profile.

#### Acceptance Criteria

1. THE Backend_API SHALL accept patient registration requests containing name, age, gender, blood type, allergies, and chronic conditions
2. WHEN a patient registration request is received, THE Backend_API SHALL validate that name is provided and not empty
3. WHEN a valid registration request is received, THE Backend_API SHALL store the Medical_Profile in the Database with a unique patient identifier
4. WHEN a patient is successfully registered, THE Backend_API SHALL return the patient identifier and confirmation
5. THE Database SHALL store allergies and chronic conditions as text fields supporting unlimited length
6. THE Backend_API SHALL accept blood type values from the standard set (A+, A-, B+, B-, AB+, AB-, O+, O-)

### Requirement 2: Patient Retrieval and Listing

**User Story:** As a patient, I want to view my profile and select myself from a list, so that I can access the diagnosis system.

#### Acceptance Criteria

1. WHEN a request for all patients is received, THE Backend_API SHALL return a list of all registered patients with their basic information
2. WHEN a request for a specific patient is received with a valid patient identifier, THE Backend_API SHALL return the complete Medical_Profile
3. IF a request for a specific patient is received with an invalid patient identifier, THEN THE Backend_API SHALL return an error indicating the patient was not found
4. THE Frontend_App SHALL display patient information in a selectable card format
5. WHEN a patient is selected, THE Frontend_App SHALL store the patient identifier for subsequent diagnosis requests

### Requirement 3: Symptom Input Interface

**User Story:** As a patient, I want to describe my symptoms in natural language, so that the AI can analyze my condition.

#### Acceptance Criteria

1. THE Frontend_App SHALL provide a text input interface for Symptom_Input
2. THE Frontend_App SHALL require patient authentication before allowing symptom submission
3. WHEN a patient submits symptoms, THE Frontend_App SHALL send the Symptom_Input and patient identifier to the Backend_API
4. THE Frontend_App SHALL validate that Symptom_Input is not empty before submission
5. WHEN symptoms are being processed, THE Frontend_App SHALL display a loading indicator to the patient

### Requirement 4: Medical History Context Retrieval

**User Story:** As a patient, I want the AI to consider my complete medical history, so that diagnoses are personalized and accurate.

#### Acceptance Criteria

1. WHEN a diagnosis request is received, THE Backend_API SHALL retrieve the complete Medical_Profile for the specified patient
2. WHEN a diagnosis request is received, THE Backend_API SHALL retrieve all past Visit records for the specified patient ordered by date
3. THE Backend_API SHALL include the Medical_Profile and Medical_History in the context provided to the AI_Service
4. FOR ALL diagnosis requests, THE System SHALL reference at least the patient's allergies and chronic conditions in the AI prompt

### Requirement 5: AI Diagnosis Generation Using Two Call Strategy

**User Story:** As a patient, I want to receive an AI-powered medical assessment, so that I can understand my symptoms and decide on next steps.

#### Acceptance Criteria

1. WHEN a diagnosis request is received, THE AI_Service SHALL make a first call to Ollama requesting a detailed medical assessment in free-text format
2. WHEN the first Ollama call completes, THE AI_Service SHALL make a second call to Ollama requesting conversion of the assessment to structured JSON format
3. THE AI_Service SHALL use the model koesn/llama3-openbiollm-8b for all Ollama calls
4. THE AI_Service SHALL connect to Ollama at http://localhost:11434
5. THE AI_Service SHALL include the complete Medical_Profile and Medical_History in the prompt for the first Ollama call
6. THE System SHALL NOT attempt to force JSON output in a single Ollama call
7. WHEN the AI_Service receives the structured response, THE Backend_API SHALL parse it into possible conditions, red flags, recommendations, and urgency level

### Requirement 6: Structured Diagnosis Output

**User Story:** As a patient, I want to receive a structured diagnosis with clear recommendations, so that I can understand the severity and required actions.

#### Acceptance Criteria

1. THE Diagnosis SHALL include a list of possible conditions with likelihood ratings (high, medium, or low)
2. THE Diagnosis SHALL include explanations for each possible condition
3. THE Diagnosis SHALL identify Red_Flag symptoms requiring immediate attention
4. THE Diagnosis SHALL provide specific recommendations for the patient
5. THE Diagnosis SHALL assign an Urgency_Level from the set (immediate, within 24h, schedule appointment, monitor at home)
6. THE Diagnosis SHALL include the complete raw assessment text from the AI
7. THE Diagnosis SHALL include a medical disclaimer stating that AI output is not a substitute for professional medical advice

### Requirement 7: Diagnosis Persistence

**User Story:** As a patient, I want my diagnoses saved to my medical history, so that I can review them later and the AI can reference them in future visits.

#### Acceptance Criteria

1. WHEN a Diagnosis is generated, THE Backend_API SHALL immediately store the Visit record in the Database
2. THE Database SHALL store the patient identifier, Symptom_Input, raw assessment, possible conditions, red flags, recommendations, urgency level, and timestamp for each Visit
3. THE Database SHALL use LONGTEXT fields for raw assessment to support unlimited AI response length
4. THE Database SHALL use TEXT fields for symptoms, possible conditions, red flags, and recommendations
5. THE Database SHALL store possible conditions and red flags as JSON strings
6. WHEN a Visit is stored, THE Backend_API SHALL return the visit identifier to confirm successful storage

### Requirement 8: Medical History Viewing

**User Story:** As a patient, I want to view my complete visit history, so that I can track my health over time.

#### Acceptance Criteria

1. WHEN a request for patient history is received with a valid patient identifier, THE Backend_API SHALL return all Visit records for that patient ordered by date descending
2. THE Frontend_App SHALL display each Visit with the date, symptoms, possible conditions, and urgency level
3. THE Frontend_App SHALL allow patients to expand individual Visit records to view complete diagnosis details
4. WHEN a specific visit is requested by visit identifier, THE Backend_API SHALL return the complete Visit record including all diagnosis information

### Requirement 9: Database Connection Stability

**User Story:** As a system administrator, I want the database connection to remain stable during long-running operations, so that the system remains reliable.

#### Acceptance Criteria

1. THE Backend_API SHALL configure the Database connection pool with pool_pre_ping set to True
2. THE Backend_API SHALL use PyMySQL as the MySQL driver
3. THE Database SHALL use utf8mb4 character set for all text storage
4. WHEN a database connection is lost, THE Backend_API SHALL automatically attempt to reconnect before failing requests

### Requirement 10: API Health Monitoring

**User Story:** As a system administrator, I want to monitor API health, so that I can ensure the system is operational.

#### Acceptance Criteria

1. THE Backend_API SHALL provide a health check endpoint at /health
2. WHEN the health endpoint is accessed, THE Backend_API SHALL verify database connectivity
3. WHEN the health endpoint is accessed and all systems are operational, THE Backend_API SHALL return a success status
4. IF the health endpoint is accessed and the database is unreachable, THEN THE Backend_API SHALL return an error status

### Requirement 11: Cross-Origin Resource Sharing

**User Story:** As a developer, I want the backend to accept requests from the frontend development server, so that I can develop and test the application locally.

#### Acceptance Criteria

1. THE Backend_API SHALL enable CORS for requests from http://localhost:5173
2. THE Backend_API SHALL accept GET, POST, PUT, and DELETE methods from allowed origins
3. THE Backend_API SHALL allow standard headers including Content-Type and Authorization

### Requirement 12: Frontend Routing and Navigation

**User Story:** As a patient, I want to navigate between different sections of the application, so that I can access all features.

#### Acceptance Criteria

1. THE Frontend_App SHALL provide a route at / for patient login and selection
2. THE Frontend_App SHALL provide a route at /register for new patient registration
3. THE Frontend_App SHALL provide a route at /symptoms for symptom input requiring authenticated patient
4. THE Frontend_App SHALL provide a route at /result for displaying diagnosis results
5. THE Frontend_App SHALL provide a route at /history for viewing patient visit history
6. WHEN a patient attempts to access /symptoms without authentication, THE Frontend_App SHALL redirect to the login page

### Requirement 13: Error Handling and User Feedback

**User Story:** As a patient, I want to receive clear error messages when something goes wrong, so that I understand what happened and what to do next.

#### Acceptance Criteria

1. WHEN the Backend_API encounters an error, THE System SHALL return an appropriate HTTP status code and error message
2. WHEN the AI_Service fails to connect to Ollama, THE Backend_API SHALL return an error indicating the AI service is unavailable
3. WHEN the Database is unreachable, THE Backend_API SHALL return an error indicating a database connection failure
4. THE Frontend_App SHALL display user-friendly error messages for all error responses
5. WHEN an AI diagnosis takes longer than expected, THE Frontend_App SHALL continue showing the loading indicator with a message about processing time

### Requirement 14: Response Time Expectations

**User Story:** As a patient, I want to understand that AI diagnosis takes time, so that I don't think the system is broken during processing.

#### Acceptance Criteria

1. THE Frontend_App SHALL display an estimated processing time of 20-30 seconds when submitting symptoms
2. WHEN symptoms are submitted, THE Frontend_App SHALL show a loading animation indicating active processing
3. THE Frontend_App SHALL remain responsive during AI processing without timing out
4. WHEN a diagnosis is complete, THE Frontend_App SHALL immediately display the results to the patient
