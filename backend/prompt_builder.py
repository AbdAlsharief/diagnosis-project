"""Prompt builder for AI diagnosis requests."""
from typing import List, Dict, Any


def build_assessment_prompt(
    patient: Dict[str, Any],
    history: List[Dict[str, Any]],
    symptoms: str
) -> str:
    """
    Build the prompt for the first Ollama call (free-text assessment).
    
    Includes patient demographics, allergies, chronic conditions,
    past visit summaries, and current symptoms.
    
    Args:
        patient: Patient profile dictionary with demographics and medical info
        history: List of past visit dictionaries ordered by date
        symptoms: Current symptom description
        
    Returns:
        Formatted prompt string for AI assessment
    """
    # Build patient profile section
    profile_lines = [
        f"Age: {patient.get('age', 'Unknown')} years old",
        f"Gender: {patient.get('gender', 'Unknown')}",
        f"Blood Type: {patient.get('blood_type', 'Unknown')}"
    ]
    
    if patient.get('allergies'):
        profile_lines.append(f"Allergies: {patient['allergies']}")
    
    if patient.get('chronic_conditions'):
        profile_lines.append(f"Chronic Conditions: {patient['chronic_conditions']}")
    
    profile_section = "\n".join(profile_lines)
    
    # Build medical history section
    history_section = ""
    if history:
        history_section = "\n\nPrevious Medical Visits:\n"
        for idx, visit in enumerate(history[:3], 1):  # Limit to 3 most recent
            visit_date = visit.get('created_at', 'Unknown date')
            visit_symptoms = visit.get('symptoms', 'No symptoms recorded')
            history_section += f"{idx}. {visit_date}: {visit_symptoms}\n"
    
    # Combine into full prompt - very direct medical question
    prompt = f"""Patient Information:
{profile_section}
{history_section}

Current Symptoms: {symptoms}

Based on these symptoms and patient history, provide a detailed medical assessment covering:
- Possible diagnoses with likelihood (high/medium/low) and reasoning
- Any red flag symptoms requiring immediate attention
- Recommended next steps
- Urgency level (immediate, within 24h, schedule appointment, or monitor at home)"""
    
    return prompt


def build_json_conversion_prompt(raw_assessment: str) -> str:
    """
    Build the prompt for the second Ollama call (JSON conversion).
    
    Provides the JSON schema and requests structured output from
    the raw assessment text.
    
    Args:
        raw_assessment: The free-text assessment from the first call
        
    Returns:
        Formatted prompt string for JSON conversion
    """
    prompt = f"""Here is a medical assessment:

{raw_assessment}

Convert this assessment into the following JSON format:

{{
  "possible_conditions": [
    {{"condition": "name", "likelihood": "high/medium/low", "explanation": "why"}}
  ],
  "red_flags": ["list any red flags, or empty array"],
  "recommendation": "what to do",
  "urgency": "immediate OR within 24h OR schedule appointment OR monitor at home"
}}

Provide only the JSON output:"""
    
    return prompt
