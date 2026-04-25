"""Visit and diagnosis schemas for request/response validation."""
import json
from datetime import datetime
from typing import Literal, Union
from pydantic import BaseModel, Field, field_validator, model_validator


class PossibleCondition(BaseModel):
    """Schema for a possible medical condition."""
    
    condition: str = Field(..., description="Name of the condition")
    likelihood: Literal["high", "medium", "low"] = Field(..., description="Likelihood rating")
    explanation: str = Field(..., description="Explanation for this condition")


class DiagnosisRequest(BaseModel):
    """Schema for requesting a diagnosis."""
    
    patient_id: int = Field(..., gt=0, description="ID of the patient")
    symptoms: str = Field(..., min_length=1, description="Patient symptoms (non-empty)")
    
    @field_validator("symptoms")
    @classmethod
    def validate_symptoms_not_empty(cls, v: str) -> str:
        """Validate that symptoms is not empty or whitespace only."""
        if not v or not v.strip():
            raise ValueError("Symptoms cannot be empty or whitespace only")
        return v.strip()


class DiagnosisResponse(BaseModel):
    """Schema for diagnosis response."""
    
    visit_id: int
    possible_conditions: list[PossibleCondition]
    red_flags: list[str]
    recommendation: str
    urgency: str
    raw_assessment: str


class VisitResponse(BaseModel):
    """Schema for visit response with all fields."""
    
    id: int
    patient_id: int
    symptoms: str
    raw_assessment: str
    possible_conditions: Union[list[PossibleCondition], str]
    red_flags: Union[list[str], str]
    recommendation: str
    urgency: str
    created_at: datetime
    
    @field_validator("possible_conditions", mode="before")
    @classmethod
    def parse_possible_conditions(cls, v):
        """Parse possible_conditions from JSON string if needed."""
        if isinstance(v, str):
            try:
                parsed = json.loads(v)
                return [PossibleCondition(**item) for item in parsed]
            except (json.JSONDecodeError, TypeError):
                return []
        return v
    
    @field_validator("red_flags", mode="before")
    @classmethod
    def parse_red_flags(cls, v):
        """Parse red_flags from JSON string if needed."""
        if isinstance(v, str):
            try:
                return json.loads(v)
            except (json.JSONDecodeError, TypeError):
                return []
        return v
    
    class Config:
        from_attributes = True
