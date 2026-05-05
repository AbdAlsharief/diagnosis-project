"""Visit and diagnosis schemas for request/response validation."""
import json
from datetime import datetime
from typing import Literal, Union, Optional, List
from pydantic import BaseModel, Field, field_validator, model_validator


class PossibleCondition(BaseModel):
    """Schema for a possible medical condition."""
    
    condition: str = Field(..., description="Name of the condition")
    likelihood: Literal["high", "medium", "low"] = Field(..., description="Likelihood rating")
    explanation: str = Field(..., description="Explanation for this condition")


class Message(BaseModel):
    """Schema for a single chat message."""
    role: Literal["user", "ai"] = Field(..., description="Role of the sender")
    content: str = Field(..., description="Content of the message")

class DiagnosisRequest(BaseModel):
    """Schema for requesting a diagnosis."""
    
    patient_id: int = Field(..., gt=0, description="ID of the patient")
    messages: List[Message] = Field(..., min_length=1, description="Chat history")
    
    @field_validator("messages")
    @classmethod
    def validate_messages(cls, v: List[Message]) -> List[Message]:
        """Validate that the last message is from the user and not empty."""
        if not v:
            raise ValueError("Messages list cannot be empty")
        if v[-1].role != "user":
            raise ValueError("The last message must be from the user")
        if not v[-1].content.strip():
            raise ValueError("User message cannot be empty or whitespace only")
        return v


class DiagnosisResponse(BaseModel):
    """Schema for diagnosis response."""
    
    is_clarification: bool = Field(False, description="True if AI is asking a clarifying question")
    message: Optional[str] = Field(None, description="The clarification question from the AI")
    
    visit_id: Optional[int] = None
    possible_conditions: Optional[list[PossibleCondition]] = None
    red_flags: Optional[list[str]] = None
    recommendation: Optional[str] = None
    urgency: Optional[str] = None
    raw_assessment: Optional[str] = None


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
