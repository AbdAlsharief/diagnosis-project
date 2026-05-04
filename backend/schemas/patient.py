"""Patient schemas for request/response validation."""
from datetime import datetime
from typing import Optional, Literal
from pydantic import BaseModel, Field, field_validator


class PatientCreate(BaseModel):
    """Schema for creating a new patient."""
    
    name: str = Field(..., min_length=1, description="Patient name (non-empty)")
    email: Optional[str] = Field(None, description="Patient email address")
    password: Optional[str] = Field(None, description="Patient password")
    age: Optional[int] = Field(None, ge=0, le=150, description="Patient age")
    gender: Optional[str] = Field(None, description="Patient gender")
    blood_type: Optional[Literal["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]] = Field(
        None, description="Patient blood type"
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


class PatientLogin(BaseModel):
    """Schema for patient login."""
    email: str = Field(..., description="Patient email address")
    password: str = Field(..., description="Patient password")


class PatientResponse(BaseModel):
    """Schema for patient response."""
    
    id: int
    name: str
    email: Optional[str] = None
    age: Optional[int] = None
    gender: Optional[str] = None
    blood_type: Optional[str] = None
    allergies: str = ""
    chronic_conditions: str = ""
    created_at: datetime
    
    class Config:
        from_attributes = True
