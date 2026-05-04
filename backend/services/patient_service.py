"""Patient service for managing patient operations."""
from typing import List, Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from backend.models import Patient, Visit
from backend.schemas.patient import PatientCreate, PatientResponse, PatientLogin
from backend.schemas.visit import VisitResponse


class PatientService:
    """Service class for patient-related operations."""
    
    def __init__(self, db: Session):
        """
        Initialize the patient service.
        
        Args:
            db: SQLAlchemy database session
        """
        self.db = db
    
    def create_patient(self, patient_data: PatientCreate) -> PatientResponse:
        """
        Create a new patient with validation.
        
        Validates that name is provided and not empty (handled by schema).
        Stores patient in database and returns patient identifier.
        
        Args:
            patient_data: Patient creation data
            
        Returns:
            PatientResponse with patient identifier and confirmation
            
        Raises:
            HTTPException: If validation fails or database error occurs
        """
        try:
            # Check if email already exists
            if patient_data.email:
                existing = self.db.query(Patient).filter(Patient.email == patient_data.email).first()
                if existing:
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail="A patient with this email already exists"
                    )
            
            # Create new patient instance
            new_patient = Patient(
                name=patient_data.name,
                email=patient_data.email,
                password=patient_data.password,
                age=patient_data.age,
                gender=patient_data.gender,
                blood_type=patient_data.blood_type,
                allergies=patient_data.allergies,
                chronic_conditions=patient_data.chronic_conditions
            )
            
            # Add to database
            self.db.add(new_patient)
            self.db.commit()
            self.db.refresh(new_patient)
            
            return PatientResponse.model_validate(new_patient)
            
        except HTTPException:
            raise
        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to create patient: {str(e)}"
            ) from e
    
    def login(self, login_data: PatientLogin) -> PatientResponse:
        """
        Authenticate a patient by email and password.
        
        Args:
            login_data: Login credentials (email, password)
            
        Returns:
            PatientResponse on successful authentication
            
        Raises:
            HTTPException: 401 if credentials are invalid
        """
        patient = self.db.query(Patient).filter(Patient.email == login_data.email).first()
        
        if not patient or patient.password != login_data.password:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )
        
        return PatientResponse.model_validate(patient)
    
    def get_patient(self, patient_id: int) -> PatientResponse:
        """
        Get patient by ID.
        
        Returns complete Medical_Profile for valid patient identifier.
        
        Args:
            patient_id: Unique patient identifier
            
        Returns:
            PatientResponse with complete medical profile
            
        Raises:
            HTTPException: 404 if patient not found
        """
        patient = self.db.query(Patient).filter(Patient.id == patient_id).first()
        
        if not patient:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Patient with ID {patient_id} not found"
            )
        
        return PatientResponse.model_validate(patient)
    
    def list_patients(self) -> List[PatientResponse]:
        """
        Get list of all registered patients.
        
        Returns list of all registered patients with basic information.
        
        Returns:
            List of PatientResponse objects
        """
        patients = self.db.query(Patient).all()
        return [PatientResponse.model_validate(patient) for patient in patients]
    
    def get_patient_history(self, patient_id: int) -> List[VisitResponse]:
        """
        Get patient visit history.
        
        Retrieves all past Visit records for a patient ordered by date descending.
        
        Args:
            patient_id: Unique patient identifier
            
        Returns:
            List of VisitResponse objects ordered by created_at DESC
            
        Raises:
            HTTPException: 404 if patient not found
        """
        # First verify patient exists
        patient = self.db.query(Patient).filter(Patient.id == patient_id).first()
        
        if not patient:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Patient with ID {patient_id} not found"
            )
        
        # Get all visits for this patient ordered by created_at DESC
        visits = (
            self.db.query(Visit)
            .filter(Visit.patient_id == patient_id)
            .order_by(Visit.created_at.desc())
            .all()
        )
        
        return [VisitResponse.model_validate(visit) for visit in visits]
