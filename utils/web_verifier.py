import os
import json
import requests
import time
from typing import List, Dict
import logging
import google.generativeai as genai

# Configure APIs
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

if GOOGLE_API_KEY:
    genai.configure(api_key=GOOGLE_API_KEY)
    verification_model = genai.GenerativeModel('gemini-2.5-flash')
else:
    verification_model = None

def verify_claims(claims: List[Dict]) -> List[Dict]:
    """
    Verify a list of claims using Tavily search and Gemini for fact-checking.

    Args:
        claims: List of claim dictionaries from extract_claims

    Returns:
        List of claim dictionaries with verification results added
    """
    if not verification_model:
        raise ValueError("Google API key not configured for verification.")

    if not TAVILY_API_KEY:
        raise ValueError("Tavily API key not configured. Please set TAVILY_API_KEY environment variable.")

    verified_claims = []

    for claim in claims:
        claim_text = claim.get('claim', '')
        if not claim_text.strip():
            # Skip empty claims
            verified_claims.append(claim)
            continue

        try:
            # Step 1: Search for evidence using Tavily
            search_results = _search_tavily(claim_text)

            # Step 2: Use Gemini to evaluate the claim against search results
            verification_result = _verify_with_gemini(claim_text, search_results)

            # Step 3: Combine original claim info with verification results
            verified_claim = claim.copy()
            verified_claim.update({
                'status': verification_result.get('status', 'UNKNOWN'),
                'confidence': verification_result.get('confidence', 'Low'),
                'explanation': verification_result.get('explanation', ''),
                'correct_fact': verification_result.get('correct_fact', ''),
                'sources': verification_result.get('sources', [])
            })

            verified_claims.append(verified_claim)

            # Rate limiting to avoid API limits
            time.sleep(0.5)

        except Exception as e:
            logging.error(f"Error verifying claim '{claim_text}': {str(e)}")
            # Return claim with error status
            error_claim = claim.copy()
            error_claim.update({
                'status': 'ERROR',
                'confidence': 'Low',
                'explanation': f'Verification failed: {str(e)}',
                'correct_fact': '',
                'sources': []
            })
            verified_claims.append(error_claim)

    return verified_claims

def _search_tavily(query: str) -> List[Dict]:
    """
    Search for evidence using Tavily API.

    Args:
        query: Search query (the claim to verify)

    Returns:
        List of search result dictionaries
    """
    url = "https://api.tavily.com/search"
    payload = {
        "api_key": TAVILY_API_KEY,
        "query": query,
        "search_depth": "advanced",
        "include_answer": True,
        "include_raw_content": False,
        "max_results": 5
    }

    try:
        response = requests.post(url, json=payload, timeout=10)
        response.raise_for_status()
        data = response.json()

        results = []
        for result in data.get('results', []):
            results.append({
                'title': result.get('title', ''),
                'url': result.get('url', ''),
                'content': result.get('content', ''),
                'score': result.get('score', 0)
            })

        return results

    except Exception as e:
        logging.error(f"Tavily search error: {str(e)}")
        return []

def _verify_with_gemini(claim: str, search_results: List[Dict]) -> Dict:
    """
    Use Gemini to verify a claim based on search results.

    Args:
        claim: The claim to verify
        search_results: List of search results from Tavily

    Returns:
        Dictionary with verification results
    """
    # Prepare search results summary
    sources_text = ""
    sources_list = []
    for i, result in enumerate(search_results, 1):
        sources_text += f"{i}. {result['title']}\n{result['content']}\nURL: {result['url']}\n\n"
        sources_list.append({
            'title': result['title'],
            'url': result['url']
        })

    prompt = f"""
    You are an expert fact-checker. Verify the following claim based on the provided search results.

    Claim: "{claim}"

    Search Results:
    {sources_text}

    Your task is to:
    1. Determine if the claim is VERIFIED, INACCURATE, or FALSE based on the evidence
    2. Provide a confidence level (High, Medium, Low)
    3. Explain your reasoning
    4. If the claim is inaccurate or false, provide the correct fact based on the evidence
    5. List the sources you used for verification

    Respond in JSON format with the following structure:
    {{
        "status": "VERIFIED|INACCURATE|FALSE",
        "confidence": "High|Medium|Low",
        "explanation": "Your explanation of the verification result",
        "correct_fact": "The correct fact if the claim is inaccurate or false, otherwise empty string",
        "sources": [
            {{"title": "Source title", "url": "Source URL"}},
            ...
        ]
    }}

    If the search results do not provide enough information to make a determination, return:
    {{
        "status": "INACCURATE",
        "confidence": "Low",
        "explanation": "Insufficient evidence to verify the claim",
        "correct_fact": "",
        "sources": []
    }}
    """

    try:
        response = verification_model.generate_content(prompt)
        response_text = response.text.strip()

        # Extract JSON from response
        start_idx = response_text.find('{')
        end_idx = response_text.rfind('}') + 1

        if start_idx != -1 and end_idx != 0:
            json_str = response_text[start_idx:end_idx]
            result = json.loads(json_str)

            # Validate required fields
            required_fields = ['status', 'confidence', 'explanation', 'correct_fact', 'sources']
            if all(field in result for field in required_fields):
                # Ensure status is one of the expected values
                if result['status'] not in ['VERIFIED', 'INACCURATE', 'FALSE']:
                    result['status'] = 'INACCURATE'
                return result
            else:
                # Missing fields, return fallback
                return _fallback_verification(claim, search_results)
        else:
            # No JSON found, return fallback
            return _fallback_verification(claim, search_results)

    except Exception as e:
        logging.error(f"Gemini verification error: {str(e)}")
        return _fallback_verification(claim, search_results)

def _fallback_verification(claim: str, search_results: List[Dict]) -> Dict:
    """
    Fallback verification when API calls fail.
    """
    # Simple heuristic: if we have search results, assume verified with low confidence
    if search_results:
        return {
            'status': 'VERIFIED',
            'confidence': 'Low',
            'explanation': 'Found some search results but could not perform full verification due to technical issues.',
            'correct_fact': '',
            'sources': [{'title': r['title'], 'url': r['url']} for r in search_results[:3]]
        }
    else:
        return {
            'status': 'INACCURATE',
            'confidence': 'Low',
            'explanation': 'No search results found and verification failed.',
            'correct_fact': '',
            'sources': []
        }

# Alternative class-based interface
class WebVerifier:
    def __init__(self):
        if not verification_model:
            raise ValueError("Google API key not configured for verification")
        if not TAVILY_API_KEY:
            raise ValueError("Tavily API key not configured")
        self.model = verification_model
        self.tavily_key = TAVILY_API_KEY

    def verify_claim(self, claim_text: str) -> Dict:
        """
        Verify a single claim (for compatibility with previous interface).

        Args:
            claim_text: The claim to verify

        Returns:
            Dictionary with verification results
        """
        claim_dict = {'claim': claim_text}
        verified = verify_claims([claim_dict])
        return verified[0] if verified else {
            'claim': claim_text,
            'status': 'ERROR',
            'confidence': 'Low',
            'explanation': 'Verification failed',
            'correct_fact': '',
            'sources': []
        }