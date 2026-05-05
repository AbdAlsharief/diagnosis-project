"""Diagnosis service for orchestrating AI-powered medical diagnosis."""
import json
from typing import Dict, Any, List, Tuple
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from backend.models import Patient, Visit
from backend.services.ollama_client import OllamaClient
from backend.prompt_builder import build_assessment_prompt, build_json_conversion_prompt
from backend.schemas.visit import DiagnosisRequest, DiagnosisResponse, PossibleCondition


def normalize_urgency(value: str) -> str:
    """Map any urgency string the model returns to our standard values."""
    value = value.lower().strip()
    
    if any(word in value for word in ["immediate", "emergency", "urgent", "er ", "emergency room", "now"]):
        return "immediate"
    elif any(word in value for word in ["24", "today", "soon", "hours"]):
        return "within 24h"
    elif any(word in value for word in ["appointment", "doctor", "schedule", "visit", "consult"]):
        return "schedule appointment"
    else:
        return "monitor at home"


class DiagnosisService:
    """Service class for diagnosis-related operations."""
    
    def __init__(self, db: Session, ollama_client: OllamaClient = None):
        """
        Initialize the diagnosis service.
        
        Args:
            db: SQLAlchemy database session
            ollama_client: Optional OllamaClient instance (creates new if not provided)
        """
        self.db = db
        self.ollama_client = ollama_client or OllamaClient()
    
    def get_medical_context(self, patient_id: int) -> Tuple[Patient, List[Visit]]:
        """
        Retrieve patient profile and medical history.
        
        Fetches patient by ID from database and all past visits ordered by created_at DESC.
        
        Args:
            patient_id: Unique patient identifier
            
        Returns:
            Tuple of (patient object, list of visit objects)
            
        Raises:
            HTTPException: 404 if patient not found
        """
        # Fetch patient by ID
        patient = self.db.query(Patient).filter(Patient.id == patient_id).first()
        
        if not patient:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Patient with ID {patient_id} not found"
            )
        
        # Fetch all past visits ordered by created_at DESC
        visits = (
            self.db.query(Visit)
            .filter(Visit.patient_id == patient_id)
            .order_by(Visit.created_at.desc())
            .all()
        )
        
        return patient, visits

    async def generate_diagnosis(self, diagnosis_request: DiagnosisRequest) -> DiagnosisResponse:
        """
        Orchestrate the two-call AI workflow for diagnosis generation.
        
        Workflow:
        1. Get medical context (patient + history)
        2. Build assessment prompt
        3. First AI call for raw assessment
        4. Build JSON conversion prompt
        5. Second AI call for structured JSON
        6. Parse diagnosis response
        7. Store visit record
        8. Return diagnosis response with visit_id
        
        Args:
            diagnosis_request: DiagnosisRequest with patient_id and messages
            
        Returns:
            DiagnosisResponse (either clarification question or final diagnosis)
            
        Raises:
            HTTPException: 404 if patient not found, 503 for AI service errors
        """
        try:
            # Step 1: Get medical context
            patient, history = self.get_medical_context(diagnosis_request.patient_id)
            
            # Convert patient and history to dictionaries for prompt builder
            patient_dict = {
                "name": patient.name,
                "age": patient.age,
                "gender": patient.gender,
                "blood_type": patient.blood_type,
                "allergies": patient.allergies,
                "chronic_conditions": patient.chronic_conditions
            }
            
            history_list = [
                {
                    "created_at": visit.created_at.strftime("%Y-%m-%d %H:%M:%S") if visit.created_at else "Unknown",
                    "symptoms": visit.symptoms,
                    "urgency": visit.urgency
                }
                for visit in history
            ]
            
            # Convert Pydantic messages to dicts
            messages_dict = [{"role": msg.role, "content": msg.content} for msg in diagnosis_request.messages]
            
            # Step 2: Build assessment prompt
            assessment_prompt = build_assessment_prompt(
                patient=patient_dict,
                history=history_list,
                messages=messages_dict
            )
            
            # Step 3: First AI call for raw assessment
            try:
                raw_assessment = await self.ollama_client.first_call_assessment(assessment_prompt)
            except (ConnectionError, TimeoutError) as e:
                raise HTTPException(
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                    detail=f"AI service unavailable: {str(e)}"
                ) from e
            except Exception as e:
                raise HTTPException(
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                    detail=f"AI service error: {str(e)}"
                ) from e
                
            # Step 3.5: Check if AI asked a clarifying question
            if raw_assessment.strip().startswith("QUESTION:"):
                # Extract the question part
                question = raw_assessment.strip()[len("QUESTION:"):].strip()
                return DiagnosisResponse(
                    is_clarification=True,
                    message=question
                )
            elif "QUESTION:" in raw_assessment:
                # Fallback if it didn't strictly start with QUESTION: but contained it
                question_idx = raw_assessment.find("QUESTION:")
                question = raw_assessment[question_idx + len("QUESTION:"):].strip().split("\n")[0].strip()
                return DiagnosisResponse(
                    is_clarification=True,
                    message=question
                )
            elif "?" in raw_assessment and len(raw_assessment.split()) < 30:
                # Fallback: if it's short and contains a question mark, treat as clarification
                return DiagnosisResponse(
                    is_clarification=True,
                    message=raw_assessment.strip()
                )
            
            # Step 4: Build JSON conversion prompt
            json_prompt = build_json_conversion_prompt(raw_assessment)
            
            # Step 5: Second AI call for structured JSON
            try:
                structured_json = await self.ollama_client.second_call_json_conversion(json_prompt)
            except (ConnectionError, TimeoutError) as e:
                raise HTTPException(
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                    detail=f"AI service unavailable: {str(e)}"
                ) from e
            except Exception as e:
                raise HTTPException(
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                    detail=f"AI service error during JSON conversion: {str(e)}"
                ) from e
            
            # Normalize urgency to standard values
            if "urgency" in structured_json:
                structured_json["urgency"] = normalize_urgency(structured_json["urgency"])
            
            # Step 6: Parse diagnosis response
            parsed_data = self.parse_diagnosis_response(structured_json)
            
            # Format conversation history for DB storage
            combined_symptoms = "\\n".join([f"{'Patient' if m.role == 'user' else 'AI'}: {m.content}" for m in diagnosis_request.messages])
            
            # Step 7: Store visit record
            visit_id = self.store_visit(
                patient_id=diagnosis_request.patient_id,
                symptoms=combined_symptoms,
                raw_assessment=raw_assessment,
                possible_conditions=parsed_data["possible_conditions"],
                red_flags=parsed_data["red_flags"],
                recommendation=parsed_data["recommendation"],
                urgency=parsed_data["urgency"]
            )
            
            # Step 8: Return final diagnosis response
            return DiagnosisResponse(
                is_clarification=False,
                visit_id=visit_id,
                possible_conditions=parsed_data["possible_conditions"],
                red_flags=parsed_data["red_flags"],
                recommendation=parsed_data["recommendation"],
                urgency=parsed_data["urgency"],
                raw_assessment=raw_assessment
            )
            
        except HTTPException:
            # Re-raise HTTP exceptions as-is
            raise
        except Exception as e:
            # Catch any unexpected errors
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Unexpected error during diagnosis: {str(e)}"
            ) from e

    def parse_diagnosis_response(self, json_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract structured data from JSON response.
        
        Parses and validates the JSON structure from Ollama response.
        Extracts possible_conditions, red_flags, recommendation, and urgency.
        
        Args:
            json_data: Parsed JSON dictionary from Ollama
            
        Returns:
            Dictionary with validated structured data:
                - possible_conditions: List of PossibleCondition objects
                - red_flags: List of strings
                - recommendation: String
                - urgency: String (validated against allowed values)
                
        Raises:
            HTTPException: 500 if parsing fails or structure is invalid
        """
        try:
            # Extract and validate possible_conditions
            possible_conditions_raw = json_data.get("possible_conditions", [])
            if not isinstance(possible_conditions_raw, list):
                raise ValueError("possible_conditions must be a list")
            
            possible_conditions = []
            for condition_data in possible_conditions_raw:
                try:
                    condition = PossibleCondition(**condition_data)
                    possible_conditions.append(condition)
                except Exception as e:
                    raise ValueError(f"Invalid condition data: {str(e)}") from e
            
            # Extract and validate red_flags
            red_flags = json_data.get("red_flags", [])
            if not isinstance(red_flags, list):
                raise ValueError("red_flags must be a list")
            
            # Ensure all red_flags are strings
            red_flags = [str(flag) for flag in red_flags]
            
            # Extract recommendation
            recommendation = json_data.get("recommendation", "")
            if not isinstance(recommendation, str):
                raise ValueError("recommendation must be a string")
            
            # Extract urgency (already normalized before this function is called)
            urgency = json_data.get("urgency", "monitor at home")
            if not isinstance(urgency, str):
                raise ValueError("urgency must be a string")
            
            return {
                "possible_conditions": possible_conditions,
                "red_flags": red_flags,
                "recommendation": recommendation,
                "urgency": urgency
            }
            
        except ValueError as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to parse diagnosis response: {str(e)}"
            ) from e
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Unexpected error parsing diagnosis response: {str(e)}"
            ) from e

    def store_visit(
        self,
        patient_id: int,
        symptoms: str,
        raw_assessment: str,
        possible_conditions: List[PossibleCondition],
        red_flags: List[str],
        recommendation: str,
        urgency: str
    ) -> int:
        """
        Persist visit record immediately after diagnosis.
        
        Creates Visit model instance with all fields and stores in database.
        Serializes lists to JSON strings for database storage.
        
        Args:
            patient_id: Patient identifier
            symptoms: Patient symptoms
            raw_assessment: Raw AI assessment text
            possible_conditions: List of PossibleCondition objects
            red_flags: List of red flag strings
            recommendation: Recommendation text
            urgency: Urgency level
            
        Returns:
            visit_id: ID of the created visit record
            
        Raises:
            HTTPException: 500 if database operation fails
        """
        try:
            # Convert possible_conditions to JSON string
            conditions_json = json.dumps([
                {
                    "condition": cond.condition,
                    "likelihood": cond.likelihood,
                    "explanation": cond.explanation
                }
                for cond in possible_conditions
            ])
            
            # Convert red_flags to JSON string
            red_flags_json = json.dumps(red_flags)
            
            # Create Visit instance
            new_visit = Visit(
                patient_id=patient_id,
                symptoms=symptoms,
                raw_assessment=raw_assessment,
                possible_conditions=conditions_json,
                red_flags=red_flags_json,
                recommendation=recommendation,
                urgency=urgency
            )
            
            # Add to database
            self.db.add(new_visit)
            self.db.commit()
            self.db.refresh(new_visit)
            
            return new_visit.id
            
        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to store visit record: {str(e)}"
            ) from e
