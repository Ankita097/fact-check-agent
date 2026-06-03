import os
import google.generativeai as genai
from typing import List, Dict
import json
import logging

# Configure Gemini API
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
if GOOGLE_API_KEY:
    genai.configure(api_key=GOOGLE_API_KEY)
    model = genai.GenerativeModel('gemini-2.5-flash')
else:
    model = None

def extract_claims(text: str) -> List[Dict]:
    """
    Extract factual claims from text using Gemini 2.5 Flash.

    Args:
        text: Input text from PDF

    Returns:
        List of dictionaries containing claim information
    """
    if not model:
        raise ValueError("Google API key not configured. Please set GOOGLE_API_KEY environment variable.")

    if not text.strip():
        return []

    # Truncate text if too long (Gemini has token limits)
    max_chars = 30000  # Rough estimate to stay within limits
    if len(text) > max_chars:
        text = text[:max_chars] + "..."
        # Log warning in production

    prompt = """
    You are an expert fact-checking assistant. Your task is to extract factual claims from the provided text.
    A factual claim is a statement that can be verified as true or false based on evidence.
    Examples include:
    - Statistical data (e.g., "The unemployment rate is 5.2%")
    - Historical facts (e.g., "World War II ended in 1945")
    - Scientific facts (e.g., "Water boils at 100°C at sea level")
    - Numerical data (e.g., "The company reported revenue of $10 million")
    - Dates and events (e.g., "The product was launched on January 15, 2023")

    For each claim, provide:
    1. The exact claim text as it appears in the document
    2. A brief context (surrounding text that helps understand the claim)
    3. The type of claim (statistical, historical, scientific, numerical, date/event, or other)

    Return the results as a JSON array where each element has the following structure:
    {
        "claim": "The exact claim text",
        "context": "Brief context around the claim",
        "type": "claim_type"
    }

    If no factual claims are found, return an empty array [].

    Text to analyze:
    """

    prompt += text

    try:
        response = model.generate_content(prompt)
        response_text = response.text

        print("\n===== GEMINI RESPONSE =====")
        print(response_text[:5000])
        print("===========================\n")

        # Try to parse JSON from the response
        # Find JSON array in the response
        start_idx = response_text.find('[')
        end_idx = response_text.rfind(']') + 1

        if start_idx != -1 and end_idx != 0:
            json_str = response_text[start_idx:end_idx]
            claims = json.loads(json_str)

            # Validate each claim has required fields
            validated_claims = []
            for claim in claims:
                if isinstance(claim, dict) and 'claim' in claim:
                    validated_claims.append({
                        'claim': str(claim['claim']).strip(),
                        'context': str(claim.get('context', '')).strip(),
                        'type': str(claim.get('type', 'other')).strip()
                    })
            return validated_claims
        else:
            # Fallback: try to extract claims line by line
            return _fallback_extract(response_text)

    except Exception as e:
        logging.error(f"Error in claim extraction: {str(e)}")
        # Return empty list on error to avoid breaking the app
        return []

def _fallback_extract(text: str) -> List[Dict]:
    """
    Fallback method to extract claims if JSON parsing fails.
    """
    claims = []
    lines = text.split('\n')
    for line in lines:
        line = line.strip()
        if line and len(line) > 20:  # Arbitrary minimum length
            # Simple heuristic: look for common claim patterns
            if any(indicator in line.lower() for indicator in ['is', 'are', 'was', 'were', 'percent', '%', '$', 'million', 'billion']):
                claims.append({
                    'claim': line,
                    'context': 'Extracted from fallback processing',
                    'type': 'other'
                })
    return claims[:10]  # Limit to prevent too many false positives

# Alternative class-based interface for compatibility
class ClaimExtractor:
    def __init__(self):
        if not model:
            raise ValueError("Google API key not configured")
        self.model = model

    def extract_claims(self, text: str) -> List[Dict]:
        return extract_claims(text)