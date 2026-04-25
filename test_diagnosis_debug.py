#!/usr/bin/env python3
"""Debug script to test diagnosis flow."""
import asyncio
import sys
sys.path.insert(0, 'backend')

from backend.services.ollama_client import OllamaClient
from backend.prompt_builder import build_assessment_prompt, build_json_conversion_prompt

async def test_diagnosis():
    """Test the two-call diagnosis flow."""
    client = OllamaClient()
    
    # Mock patient data
    patient = {
        "name": "Test Patient",
        "age": 30,
        "gender": "Male",
        "blood_type": "O+",
        "allergies": "None",
        "chronic_conditions": "None"
    }
    
    symptoms = "fever and cough"
    
    print("=" * 60)
    print("STEP 1: Building assessment prompt...")
    print("=" * 60)
    assessment_prompt = build_assessment_prompt(patient, [], symptoms)
    print(assessment_prompt[:500])
    
    print("\n" + "=" * 60)
    print("STEP 2: Calling Ollama for assessment...")
    print("=" * 60)
    try:
        raw_assessment = await client.first_call_assessment(assessment_prompt)
        print(f"Raw assessment length: {len(raw_assessment)}")
        print(f"Raw assessment preview:\n{raw_assessment[:500]}")
    except Exception as e:
        print(f"ERROR in first call: {e}")
        return
    
    print("\n" + "=" * 60)
    print("STEP 3: Building JSON conversion prompt...")
    print("=" * 60)
    json_prompt = build_json_conversion_prompt(raw_assessment)
    print(json_prompt[:500])
    
    print("\n" + "=" * 60)
    print("STEP 4: Calling Ollama for JSON conversion...")
    print("=" * 60)
    try:
        structured = await client.second_call_json_conversion(json_prompt)
        print(f"Structured JSON: {structured}")
    except Exception as e:
        print(f"ERROR in second call: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_diagnosis())
