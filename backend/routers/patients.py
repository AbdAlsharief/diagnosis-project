"""Patient router for patient management endpoints."""
from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.services.patient_service import PatientService
from backend.schemas.patient import PatientCreate, PatientResponse, PatientLogin
from backend.schemas.visit import VisitResponse


router = APIRouter(prefix="/patients", tags=["patients"])


@router.post("", response_model=PatientResponse, status_code=status.HTTP_201_CREATED)
def create_patient(
    patient_data: PatientCreate,
    db: Session = Depends(get_db)
):
    """
    Create a new patient.
    
    Args:
        patient_data: Patient creation data with name, email, password, age, gender, blood_type, allergies, chronic_conditions
        db: Database session dependency
        
    Returns:
        PatientResponse with patient ID and complete profile
        
    Raises:
        422: Validation error (empty name, invalid blood type, etc.)
        409: Email already exists
        500: Database error
    """
    service = PatientService(db)
    return service.create_patient(patient_data)


@router.post("/login", response_model=PatientResponse, status_code=status.HTTP_200_OK)
def login(
    login_data: PatientLogin,
    db: Session = Depends(get_db)
):
    """
    Authenticate a patient by email and password.
    
    Args:
        login_data: Login credentials (email, password)
        db: Database session dependency
        
    Returns:
        PatientResponse on successful authentication
        
    Raises:
        401: Invalid credentials
    """
    service = PatientService(db)
    return service.login(login_data)


@router.get("", response_model=List[PatientResponse], status_code=status.HTTP_200_OK)
def list_patients(db: Session = Depends(get_db)):
    """
    Get list of all registered patients.
    
    Args:
        db: Database session dependency
        
    Returns:
        List of PatientResponse objects with basic information
    """
    service = PatientService(db)
    return service.list_patients()


@router.get("/{patient_id}", response_model=PatientResponse, status_code=status.HTTP_200_OK)
def get_patient(
    patient_id: int,
    db: Session = Depends(get_db)
):
    """
    Get patient details by ID.
    
    Args:
        patient_id: Unique patient identifier
        db: Database session dependency
        
    Returns:
        PatientResponse with complete medical profile
        
    Raises:
        404: Patient not found
    """
    service = PatientService(db)
    return service.get_patient(patient_id)


@router.get("/{patient_id}/history", response_model=List[VisitResponse], status_code=status.HTTP_200_OK)
def get_patient_history(
    patient_id: int,
    db: Session = Depends(get_db)
):
    """
    Get patient visit history.
    
    Args:
        patient_id: Unique patient identifier
        db: Database session dependency
        
    Returns:
        List of VisitResponse objects ordered by created_at DESC
        
    Raises:
        404: Patient not found
    """
    service = PatientService(db)
    return service.get_patient_history(patient_id)
