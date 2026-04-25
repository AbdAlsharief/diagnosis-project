"""Ollama client for AI diagnosis generation using two-call strategy."""
import json
import httpx
from typing import Dict, Any, Optional
from backend.core.config import settings


class OllamaClient:
    """
    Client for interacting with Ollama API using a two-call strategy.
    
    First call generates a free-text medical assessment with temperature=0.2.
    Second call converts the assessment to structured JSON with temperature=0.1.
    """
    
    def __init__(
        self,
        base_url: Optional[str] = None,
        model: Optional[str] = None,
        timeout: int = 120
    ):
        """
        Initialize the Ollama client.
        
        Args:
            base_url: Ollama API base URL (defaults to settings.OLLAMA_URL)
            model: Model name (defaults to settings.OLLAMA_MODEL)
            timeout: Request timeout in seconds (default: 120)
        """
        self.base_url = base_url or settings.OLLAMA_URL
        self.model = model or settings.OLLAMA_MODEL
        self.timeout = timeout
        self.api_endpoint = f"{self.base_url}/api/chat"
    
    async def first_call_assessment(self, prompt: str) -> str:
        """
        Make the first call to Ollama for free-text medical assessment.
        
        Uses temperature=0.2 for balanced creativity and consistency.
        
        Args:
            prompt: The assessment prompt including patient context
            
        Returns:
            Raw assessment text from the AI
            
        Raises:
            httpx.ConnectError: If connection to Ollama fails
            httpx.TimeoutException: If request times out
            Exception: For other errors during the request
        """
        max_retries = 3
        original_prompt = prompt
        
        for attempt in range(max_retries):
            try:
                # On second attempt, simplify the prompt
                if attempt == 1:
                    prompt = original_prompt + "\n\nAnalysis:"
                # On third attempt, use even simpler format
                elif attempt == 2:
                    # Extract just the key info and make it very direct
                    prompt = original_prompt.split("Current Symptoms:")[0] + "Current Symptoms:" + original_prompt.split("Current Symptoms:")[1].split("\n\n")[0] + "\n\nWhat is your medical diagnosis?"
                
                async with httpx.AsyncClient(timeout=self.timeout) as client:
                    response = await client.post(
                        self.api_endpoint,
                        json={
                            "model": self.model,
                            "messages": [
                                {
                                    "role": "system",
                                    "content": "You are a medical AI assistant that provides detailed clinical assessments based on patient symptoms and medical history."
                                },
                                {
                                    "role": "user",
                                    "content": prompt
                                }
                            ],
                            "temperature": 0.2 + (attempt * 0.15),  # Gradually increase temp
                            "stream": False,
                            "options": {
                                "num_predict": 2000
                            }
                        }
                    )
                    response.raise_for_status()
                    
                    result = response.json()
                    raw_assessment = result.get("message", {}).get("content", "")
                    
                    # Debug logging
                    print(f"[DEBUG] First call attempt {attempt + 1}, response length: {len(raw_assessment)}")
                    print(f"[DEBUG] First call response preview: {raw_assessment[:300]}")
                    
                    if not raw_assessment:
                        if attempt < max_retries - 1:
                            print(f"[DEBUG] Empty response, retrying...")
                            continue
                        raise ValueError("Ollama returned empty response for assessment")
                    
                    # Check if response is too short or looks like meta-text
                    meta_phrases = ["The Answer is", "Please enter", "Please format", "Medical Assessment:"]
                    is_meta = any(phrase in raw_assessment[:100] for phrase in meta_phrases)
                    
                    if len(raw_assessment) < 100 or is_meta:
                        if attempt < max_retries - 1:
                            print(f"[DEBUG] Response too short or meta-text detected, retrying...")
                            continue
                        else:
                            raise ValueError(f"Ollama returned unusable response after {max_retries} attempts: {raw_assessment}")
                    
                    return raw_assessment
                    
            except httpx.ConnectError as e:
                raise ConnectionError(
                    f"Failed to connect to Ollama at {self.base_url}: {str(e)}"
                ) from e
            except httpx.TimeoutException as e:
                raise TimeoutError(
                    f"Ollama request timed out after {self.timeout} seconds"
                ) from e
            except httpx.HTTPStatusError as e:
                raise Exception(
                    f"Ollama API returned error status {e.response.status_code}: {e.response.text}"
                ) from e
    
    async def second_call_json_conversion(self, prompt: str, max_retries: int = 2) -> Dict[str, Any]:
        """
        Make the second call to Ollama for JSON conversion.
        
        Uses temperature=0.1 for maximum consistency.
        Includes retry logic for invalid JSON responses.
        
        Args:
            prompt: The JSON conversion prompt with raw assessment
            max_retries: Maximum number of retry attempts for invalid JSON
            
        Returns:
            Parsed JSON dictionary with structured diagnosis
            
        Raises:
            httpx.ConnectError: If connection to Ollama fails
            httpx.TimeoutException: If request times out
            json.JSONDecodeError: If JSON parsing fails after all retries
            Exception: For other errors during the request
        """
        last_error = None
        
        for attempt in range(max_retries):
            try:
                async with httpx.AsyncClient(timeout=self.timeout) as client:
                    response = await client.post(
                        self.api_endpoint,
                        json={
                            "model": self.model,
                            "messages": [
                                {
                                    "role": "system",
                                    "content": "You are a JSON converter that converts medical assessments into structured JSON format."
                                },
                                {
                                    "role": "user",
                                    "content": prompt
                                }
                            ],
                            "temperature": 0.1,
                            "stream": False,
                            "options": {
                                "num_predict": 2500  # Increased to allow complete JSON response
                            }
                        }
                    )
                    response.raise_for_status()
                    
                    result = response.json()
                    json_text = result.get("message", {}).get("content", "")
                    
                    # Debug logging
                    print(f"[DEBUG] Ollama response length: {len(json_text)}")
                    print(f"[DEBUG] Ollama response preview: {json_text[:200]}")
                    
                    if not json_text:
                        raise ValueError("Ollama returned empty response for JSON conversion")
                    
                    if len(json_text) < 200:
                        print(f"[WARNING] Suspiciously short JSON response: {json_text}")
                    
                    # Try to parse the JSON
                    parsed_json = self._parse_json_response(json_text)
                    
                    # Validate required fields
                    self._validate_diagnosis_json(parsed_json)
                    
                    return parsed_json
                    
            except json.JSONDecodeError as e:
                last_error = e
                print(f"[DEBUG] JSON parse failed on attempt {attempt + 1}")
                print(f"[DEBUG] Full response text: {json_text}")
                if attempt < max_retries - 1:
                    # Retry with a more explicit prompt
                    prompt += "\n\nIMPORTANT: Return ONLY valid JSON with no additional text."
                    continue
                else:
                    raise json.JSONDecodeError(
                        f"Failed to parse JSON after {max_retries} attempts. Last response: {json_text[:500]}",
                        e.doc,
                        e.pos
                    ) from e
            except httpx.ConnectError as e:
                raise ConnectionError(
                    f"Failed to connect to Ollama at {self.base_url}: {str(e)}"
                ) from e
            except httpx.TimeoutException as e:
                raise TimeoutError(
                    f"Ollama request timed out after {self.timeout} seconds"
                ) from e
            except httpx.HTTPStatusError as e:
                raise Exception(
                    f"Ollama API returned error status {e.response.status_code}: {e.response.text}"
                ) from e
        
        # Should not reach here, but just in case
        if last_error:
            raise last_error
        raise Exception("Unexpected error in JSON conversion")
    
    def _parse_json_response(self, json_text: str) -> Dict[str, Any]:
        """
        Parse JSON from Ollama response, handling common formatting issues.
        
        Args:
            json_text: Raw JSON text from Ollama
            
        Returns:
            Parsed JSON dictionary
            
        Raises:
            json.JSONDecodeError: If JSON cannot be parsed
        """
        # Try direct parsing first
        try:
            return json.loads(json_text)
        except json.JSONDecodeError:
            pass
        
        # Try to extract JSON from markdown code blocks
        if "```json" in json_text:
            start = json_text.find("```json") + 7
            end = json_text.find("```", start)
            if end != -1:
                json_text = json_text[start:end].strip()
                return json.loads(json_text)
        
        # Try to extract JSON from code blocks without language
        if "```" in json_text:
            start = json_text.find("```") + 3
            end = json_text.find("```", start)
            if end != -1:
                json_text = json_text[start:end].strip()
                return json.loads(json_text)
        
        # Try to find JSON object boundaries
        start = json_text.find("{")
        end = json_text.rfind("}") + 1
        if start != -1 and end > start:
            json_text = json_text[start:end]
            return json.loads(json_text)
        
        # If all else fails, raise the original error
        raise json.JSONDecodeError("Could not extract valid JSON", json_text, 0)
    
    def _validate_diagnosis_json(self, data: Dict[str, Any]) -> None:
        """
        Validate that the parsed JSON contains all required fields.
        
        Args:
            data: Parsed JSON dictionary
            
        Raises:
            ValueError: If required fields are missing or invalid
        """
        required_fields = ["possible_conditions", "red_flags", "recommendation", "urgency"]
        
        for field in required_fields:
            if field not in data:
                raise ValueError(f"Missing required field in diagnosis JSON: {field}")
        
        # Validate possible_conditions structure
        if not isinstance(data["possible_conditions"], list):
            raise ValueError("possible_conditions must be a list")
        
        for condition in data["possible_conditions"]:
            if not isinstance(condition, dict):
                raise ValueError("Each condition must be a dictionary")
            if "condition" not in condition or "likelihood" not in condition or "explanation" not in condition:
                raise ValueError("Each condition must have 'condition', 'likelihood', and 'explanation' fields")
        
        # Validate red_flags is a list
        if not isinstance(data["red_flags"], list):
            raise ValueError("red_flags must be a list")
        
        # Validate urgency is a string (will be normalized later)
        if not isinstance(data["urgency"], str):
            raise ValueError("urgency must be a string")
