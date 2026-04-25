# Medical Diagnosis Application

An AI-powered medical diagnosis application that enables patients to receive preliminary medical assessments based on their symptoms and comprehensive medical history. The system uses OpenBioLLM-8B running locally via Ollama to provide personalized diagnostic insights.

## Overview

This full-stack application consists of:
- **Backend**: FastAPI (Python) REST API with MySQL database
- **Frontend**: React web interface with Vite
- **AI Service**: Ollama with OpenBioLLM-8B model using a two-call strategy

The system maintains complete medical histories for all patients and references this context in every diagnosis to provide personalized medical insights.

## Features

- **Patient Registration**: Register with comprehensive medical information (demographics, blood type, allergies, chronic conditions)
- **Symptom Input**: Describe symptoms in natural language
- **AI-Powered Diagnosis**: Receive structured medical assessments including:
  - Possible conditions with likelihood ratings
  - Red flag symptoms requiring immediate attention
  - Specific recommendations
  - Urgency level classification
- **Medical History**: View complete visit history with past diagnoses
- **Personalized Context**: AI considers patient profile and medical history in every diagnosis

## Architecture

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

## Technology Stack

### Backend
- Python 3.12
- FastAPI (web framework)
- SQLAlchemy (ORM)
- Pydantic v2 (data validation)
- PyMySQL (MySQL driver)
- Hypothesis (property-based testing)

### Frontend
- React 18
- Vite (build tool)
- React Router v6 (navigation)
- Axios (HTTP client)
- Vitest (testing)
- fast-check (property-based testing)

### Database
- MySQL 8.0+
- utf8mb4 character set

### AI
- Ollama (local LLM server)
- koesn/llama3-openbiollm-8b model

## Prerequisites

Before setting up the application, ensure you have the following installed:

1. **Python 3.12+**
2. **Node.js 18+** and npm
3. **MySQL 8.0+**
4. **Ollama** - [Installation guide](https://ollama.ai/download)

## Setup Instructions

### 1. Database Setup

The application requires MySQL 8.0+ with utf8mb4 character set for Unicode support.

**Quick Setup (Python script - Recommended for Development):**

```bash
# Configure database credentials
cp backend/.env.example backend/.env
# Edit backend/.env with your MySQL credentials

# Run initialization script
python backend/init_db.py
```

**Alternative Setup (SQL script - Recommended for Production):**

```bash
mysql -u root -p < backend/init_db.sql
```

**Manual Setup:**

```bash
mysql -u root -p
```

```sql
CREATE DATABASE diagnosis_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'diagnosis_user'@'localhost' IDENTIFIED BY 'your_password';
GRANT ALL PRIVILEGES ON diagnosis_db.* TO 'diagnosis_user'@'localhost';
FLUSH PRIVILEGES;
EXIT;
```

📖 **For detailed database setup instructions, troubleshooting, and schema documentation, see [backend/DATABASE_SETUP.md](backend/DATABASE_SETUP.md)**

### 2. Ollama Setup

Install and start Ollama, then pull the OpenBioLLM-8B model:

```bash
# Start Ollama service (if not already running)
ollama serve

# In a new terminal, pull the model
ollama pull koesn/llama3-openbiollm-8b
```

Verify the model is available:

```bash
ollama list
```

You should see `koesn/llama3-openbiollm-8b` in the list.

### 3. Backend Setup

Navigate to the backend directory:

```bash
cd backend
```

Create a Python virtual environment:

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create environment configuration:

```bash
cp .env.example .env
```

Edit `.env` with your configuration:

```env
# Database Configuration
DATABASE_URL=mysql+pymysql://diagnosis_user:your_password@localhost:3306/diagnosis_db?charset=utf8mb4

# Ollama Configuration
OLLAMA_URL=http://localhost:11434
OLLAMA_MODEL=koesn/llama3-openbiollm-8b

# CORS Configuration
CORS_ORIGINS=http://localhost:5173

# API Configuration
API_TIMEOUT=120
```

Start the backend server:

```bash
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

### 4. Frontend Setup

Navigate to the frontend directory:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Start the development server:

```bash
npm run dev
```

The application will be available at `http://localhost:5173`

## Environment Variables

### Backend (.env)

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `DATABASE_URL` | MySQL connection string | - | Yes |
| `OLLAMA_URL` | Ollama API endpoint | `http://localhost:11434` | Yes |
| `OLLAMA_MODEL` | Ollama model name | `koesn/llama3-openbiollm-8b` | Yes |
| `CORS_ORIGINS` | Allowed CORS origins (comma-separated) | `http://localhost:5173` | Yes |
| `API_TIMEOUT` | API request timeout in seconds | `120` | No |

### Frontend

The frontend uses a hardcoded API base URL in `src/services/api.js`:
- Development: `http://localhost:8000`

For production, update the base URL in `frontend/src/services/api.js`.

## API Endpoints

### Health Check

**GET** `/health`
- Check API and database connectivity
- Returns: `{ "status": "healthy", "database": "connected" }`

### Patient Management

**POST** `/patients`
- Create a new patient
- Body: `{ "name": "string", "age": int, "gender": "string", "blood_type": "string", "allergies": "string", "chronic_conditions": "string" }`
- Returns: Patient object with ID

**GET** `/patients`
- List all patients
- Returns: Array of patient objects

**GET** `/patients/{id}`
- Get patient details by ID
- Returns: Patient object

**GET** `/patients/{id}/history`
- Get patient's visit history
- Returns: Array of visit objects ordered by date (most recent first)

### Diagnosis

**POST** `/diagnose`
- Submit symptoms for diagnosis
- Body: `{ "patient_id": int, "symptoms": "string" }`
- Returns: Diagnosis object with visit_id
- Processing time: ~20-30 seconds

**GET** `/diagnose/{visit_id}`
- Get specific visit details
- Returns: Complete visit record with diagnosis

## Project Structure

```
.
├── backend/
│   ├── core/
│   │   ├── __init__.py
│   │   └── config.py              # Configuration management
│   ├── middleware/
│   │   ├── __init__.py
│   │   └── error_handler.py       # Global error handling
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── patients.py            # Patient endpoints
│   │   └── diagnoses.py           # Diagnosis endpoints
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── patient.py             # Patient validation schemas
│   │   └── visit.py               # Visit/diagnosis schemas
│   ├── services/
│   │   ├── __init__.py
│   │   ├── patient_service.py     # Patient business logic
│   │   ├── diagnosis_service.py   # Diagnosis orchestration
│   │   └── ollama_client.py       # AI service integration
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── conftest.py            # Test configuration
│   │   ├── test_patient_service.py
│   │   ├── test_diagnosis_service.py
│   │   ├── test_routers.py
│   │   └── test_error_handler.py
│   ├── database.py                # Database configuration
│   ├── models.py                  # SQLAlchemy models
│   ├── prompt_builder.py          # AI prompt construction
│   ├── main.py                    # FastAPI application
│   ├── init_db.py                 # Database initialization script
│   ├── init_db.sql                # SQL database setup script
│   ├── DATABASE_SETUP.md          # Database setup guide
│   ├── requirements.txt           # Python dependencies
│   ├── .env.example               # Environment template
│   └── .env                       # Environment configuration (create this)
│
└── frontend/
    ├── public/
    │   ├── favicon.svg
    │   └── icons.svg
    ├── src/
    │   ├── assets/
    │   ├── components/
    │   │   ├── PatientCard.jsx    # Patient display card
    │   │   ├── DiagnosisCard.jsx  # Diagnosis summary card
    │   │   ├── RedFlagAlert.jsx   # Red flag warning
    │   │   ├── Disclaimer.jsx     # Medical disclaimer
    │   │   └── ProtectedRoute.jsx # Authentication guard
    │   ├── pages/
    │   │   ├── Login.jsx          # Patient selection
    │   │   ├── Register.jsx       # Patient registration
    │   │   ├── Symptoms.jsx       # Symptom input
    │   │   ├── Result.jsx         # Diagnosis display
    │   │   └── History.jsx        # Visit history
    │   ├── services/
    │   │   └── api.js             # API client
    │   ├── test/
    │   │   └── setup.js           # Test configuration
    │   ├── App.jsx                # Main app component
    │   ├── main.jsx               # Entry point
    │   └── index.css              # Global styles
    ├── package.json               # Node dependencies
    ├── vite.config.js             # Vite configuration
    └── index.html                 # HTML template
```

## Testing

### Backend Tests

Run all tests:
```bash
cd backend
pytest
```

Run with coverage:
```bash
pytest --cov=. --cov-report=html
```

Run only property-based tests:
```bash
pytest -m property_test
```

Run only unit tests:
```bash
pytest -m "not property_test"
```

### Frontend Tests

Run all tests:
```bash
cd frontend
npm test
```

Run with coverage:
```bash
npm test -- --coverage
```

Run in watch mode:
```bash
npm test -- --watch
```

## Usage Guide

### 1. Register a Patient

1. Navigate to `http://localhost:5173`
2. Click "Register New Patient"
3. Fill in patient information:
   - Name (required)
   - Age
   - Gender
   - Blood type (select from dropdown)
   - Allergies (optional)
   - Chronic conditions (optional)
4. Click "Register"

### 2. Select Patient

1. On the login page, view the list of registered patients
2. Click on a patient card to select them
3. You'll be redirected to the symptom input page

### 3. Submit Symptoms

1. Enter your symptoms in natural language (e.g., "I have a severe headache, fever, and nausea")
2. Click "Get Diagnosis"
3. Wait 20-30 seconds for AI processing
4. View the diagnosis results

### 4. View Diagnosis Results

The results page displays:
- **Possible Conditions**: List of potential diagnoses with likelihood ratings (high/medium/low)
- **Red Flags**: Critical symptoms requiring immediate attention (if any)
- **Recommendations**: Specific next steps
- **Urgency Level**: Classification of required response time
  - Immediate
  - Within 24 hours
  - Schedule appointment
  - Monitor at home
- **Raw Assessment**: Complete AI-generated assessment (expandable)
- **Medical Disclaimer**: Important notice about AI limitations

### 5. View Medical History

1. Click "View History" from the results page or navigate to `/history`
2. View all past visits ordered by date
3. Click on any visit card to expand and see full details

## AI Two-Call Strategy

The system uses a sophisticated two-call strategy for reliable structured output:

### First Call: Assessment Generation
- **Purpose**: Generate detailed medical assessment in free-text format
- **Temperature**: 0.2 (balanced creativity and consistency)
- **Timeout**: 120 seconds
- **Input**: Patient profile, medical history, current symptoms
- **Output**: Comprehensive medical assessment

### Second Call: JSON Conversion
- **Purpose**: Convert free-text assessment to structured JSON
- **Temperature**: 0.1 (maximum consistency)
- **Timeout**: 120 seconds
- **Input**: Raw assessment from first call + JSON schema
- **Output**: Structured diagnosis with possible_conditions, red_flags, recommendation, urgency

This approach ensures reliable JSON output while maintaining the quality of medical reasoning.

## Error Handling

The application provides comprehensive error handling:

### Backend Errors
- **503 Service Unavailable**: Database or AI service connection failure
- **504 Gateway Timeout**: AI processing timeout (>120s per call)
- **500 Internal Server Error**: Unexpected server errors
- **422 Unprocessable Entity**: Validation errors (missing fields, invalid values)
- **404 Not Found**: Resource not found (patient, visit)

### Frontend Error Messages
- Network errors: "Unable to connect to server"
- 404 errors: "Resource not found"
- 503 errors: "Service temporarily unavailable"
- Timeout errors: "Request timed out"
- Validation errors: Specific field-level messages

## Performance Considerations

- **Diagnosis Processing Time**: 20-30 seconds (two AI calls)
- **Database Connection Pooling**: Enabled with `pool_pre_ping=True`
- **API Timeout**: 120 seconds per Ollama call
- **Frontend Timeout**: 150 seconds for diagnosis requests
- **Character Set**: utf8mb4 for full Unicode support

## Security Notes

⚠️ **Important**: This is a development/MVP application. For production use, implement:

1. **Authentication**: Replace localStorage-based patient selection with proper authentication
2. **Authorization**: Add role-based access control
3. **HTTPS**: Use TLS/SSL for all communications
4. **Input Sanitization**: Additional validation and sanitization
5. **Rate Limiting**: Prevent abuse of AI endpoints
6. **Secrets Management**: Use proper secrets management (not .env files)
7. **Database Security**: Use strong passwords, restrict network access
8. **CORS**: Restrict CORS origins to production domains

## Medical Disclaimer

⚠️ **This application is for educational and demonstration purposes only.**

The AI-generated diagnoses are preliminary assessments and should NOT be used as a substitute for professional medical advice, diagnosis, or treatment. Always seek the advice of qualified health providers with any questions regarding medical conditions.

## Troubleshooting

### Backend won't start
- Check MySQL is running: `mysql -u root -p`
- Verify database exists: `SHOW DATABASES;`
- Check `.env` file has correct credentials
- Ensure virtual environment is activated

### Ollama connection fails
- Verify Ollama is running: `ollama list`
- Check Ollama URL in `.env`: `http://localhost:11434`
- Ensure model is pulled: `ollama pull koesn/llama3-openbiollm-8b`

### Frontend can't connect to backend
- Verify backend is running on port 8000
- Check CORS configuration in backend `.env`
- Verify API base URL in `frontend/src/services/api.js`

### Diagnosis takes too long
- Normal processing time is 20-30 seconds
- Check Ollama is using GPU acceleration (if available)
- Monitor Ollama logs: `ollama logs`

### Database connection errors
- Check MySQL is running
- Verify connection string in `.env`
- Test connection: `mysql -u diagnosis_user -p diagnosis_db`
- Check pool_pre_ping is enabled in `database.py`

## Development

### Running in Development Mode

Backend with auto-reload:
```bash
cd backend
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

Frontend with hot module replacement:
```bash
cd frontend
npm run dev
```

### API Documentation

FastAPI provides automatic interactive API documentation:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## License

This project is for educational purposes. Please ensure compliance with all applicable licenses for dependencies and the Ollama model.

## Contributing

This is an MVP application. Contributions for improvements are welcome, particularly:
- Enhanced error handling
- Additional test coverage
- Performance optimizations
- Security improvements
- UI/UX enhancements

## Support

For issues and questions:
1. Check the troubleshooting section
2. Review the integration verification document: `INTEGRATION_VERIFICATION.md`
3. Check API documentation at `http://localhost:8000/docs`
4. Review application logs for detailed error messages
