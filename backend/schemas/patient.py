"""Patient schemas for request/response validation."""
from datetime import datetime
from typing import Literal
from pydantic import BaseModel, Field, field_validator


class PatientCreate(BaseModel):
    """Schema for creating a new patient."""
    
    name: str = Field(..., min_length=1, description="Patient name (non-empty)")
    age: int = Field(..., ge=0, le=150, description="Patient age")
    gender: str = Field(..., description="Patient gender")
    blood_type: Literal["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"] = Field(
        ..., description="Patient blood type"
    )
    allergies: str = Field(default="", description="Patient allergies")
    chronic_conditions: str = Field(default="", description="Patient chronic conditions")
    
    @field_validator("name")
    @classmethod
    def validate_name_not_empty(cls, v: str) -> str:
        """Validate that name is not empty or whitespace only."""
        if not v or not v.strip():
            raise ValueError("Patient name cannot be empty or whitespace only")
        return v.strip()


class PatientResponse(BaseModel):
    """Schema for patient response."""
    
    id: int
    name: str
    age: int
    gender: str
    blood_type: str
    allergies: str
    chronic_conditions: str
    created_at: datetime
    
    class Config:
        from_attributes = True
