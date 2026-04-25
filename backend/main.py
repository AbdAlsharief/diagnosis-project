"""Main FastAPI application entry point."""
from fastapi import FastAPI, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text

from backend.core.config import settings
from backend.database import Base, engine, get_db
from backend.routers import patients, diagnoses
from backend.middleware.error_handler import error_handler_middleware


# Create FastAPI app instance
app = FastAPI(
    title="Medical Diagnosis API",
    description="AI-powered medical diagnosis application using OpenBioLLM-8B",
    version="1.0.0"
)

# Configure CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
)

# Register error handler middleware
app.middleware("http")(error_handler_middleware)

# Register routers
app.include_router(patients.router)
app.include_router(diagnoses.router)


@app.on_event("startup")
async def startup_event():
    """
    Create database tables on application startup.
    
    Uses SQLAlchemy's Base.metadata.create_all() to create all tables
    defined in models.py if they don't already exist.
    """
    Base.metadata.create_all(bind=engine)


@app.get("/health", status_code=status.HTTP_200_OK)
async def health_check():
    """
    Health check endpoint that verifies database connectivity.
    
    Returns:
        JSON response with status and database connection state
        
    Raises:
        503: Database is unreachable
    """
    try:
        # Get database session and test connectivity
        db = next(get_db())
        db.execute(text("SELECT 1"))
        db.close()
        
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "status": "healthy",
                "database": "connected"
            }
        )
    except Exception as e:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "status": "unhealthy",
                "database": "disconnected",
                "error": str(e)
            }
        )


@app.get("/", status_code=status.HTTP_200_OK)
async def root():
    """
    Root endpoint providing API information.
    
    Returns:
        JSON response with API name and version
    """
    return {
        "name": "Medical Diagnosis API",
        "version": "1.0.0",
        "status": "running"
    }
