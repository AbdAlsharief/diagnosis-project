"""Diagnosis router for diagnosis endpoints."""
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.services.diagnosis_service import DiagnosisService
from backend.schemas.visit import DiagnosisRequest, DiagnosisResponse, VisitResponse
from backend.models import Visit


router = APIRouter(prefix="/diagnose", tags=["diagnoses"])


@router.post("", response_model=DiagnosisResponse, status_code=status.HTTP_200_OK)
async def generate_diagnosis(
    diagnosis_request: DiagnosisRequest,
    db: Session = Depends(get_db)
):
    """
    Generate AI-powered diagnosis for patient symptoms.
    
    Orchestrates the two-call AI workflow:
    1. Retrieve patient profile and medical history
    2. Generate raw assessment via first Ollama call
    3. Convert to structured JSON via second Ollama call
    4. Store visit record
    5. Return diagnosis with visit_id
    
    Args:
        diagnosis_request: DiagnosisRequest with patient_id and symptoms
        db: Database session dependency
        
    Returns:
        DiagnosisResponse with visit_id, possible_conditions, red_flags, recommendation, urgency, raw_assessment
        
    Raises:
        404: Patient not found
        422: Validation error (empty symptoms, invalid patient_id)
        503: AI service unavailable
        500: Unexpected error during diagnosis
    """
    service = DiagnosisService(db)
    return await service.generate_diagnosis(diagnosis_request)


@router.get("/{visit_id}", response_model=VisitResponse, status_code=status.HTTP_200_OK)
def get_visit(
    visit_id: int,
    db: Session = Depends(get_db)
):
    """
    Get specific visit details by visit ID.
    
    Args:
        visit_id: Unique visit identifier
        db: Database session dependency
        
    Returns:
        VisitResponse with complete visit record including all diagnosis information
        
    Raises:
        404: Visit not found
    """
    visit = db.query(Visit).filter(Visit.id == visit_id).first()
    
    if not visit:
        from fastapi import HTTPException
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Visit with ID {visit_id} not found"
        )
    
    return VisitResponse.model_validate(visit)
