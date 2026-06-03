import os
import sys
import unittest
from unittest.mock import patch, MagicMock

# Add the project root to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from utils.web_verifier import WebVerifier


class TestWebVerifier(unittest.TestCase):
    def setUp(self):
        """Set up test fixtures before each test method."""
        # Mock environment variables for API keys
        self.env_patcher = patch.dict('os.environ', {
            'TAVILY_API_KEY': 'test_tavily_key',
            'GOOGLE_API_KEY': 'test_google_key'
        })
        self.env_patcher.start()

    def tearDown(self):
        """Tear down test fixtures after each test method."""
        self.env_patcher.stop()

    @patch('utils.web_verifier.genai.GenerativeModel')
    @patch('utils.web_verifier.requests.post')
    def test_initialize_with_api_keys(self, mock_post, mock_model):
        """Test that WebVerifier initializes correctly with API keys."""
        verifier = WebVerifier()
        self.assertIsNotNone(verifier)
        mock_model.assert_called_once_with('gemini-2.5-flash')

    @patch('utils.web_verifier.genai.GenerativeModel')
    @patch('utils.web_verifier.requests.post')
    def test_search_web_success(self, mock_post, mock_model):
        """Test successful web search."""
        # Setup mock for requests.post
        mock_response = MagicMock()
        mock_response.json.return_value = {
            'results': [
                {
                    'title': 'Test Result',
                    'content': 'This is a test snippet',
                    'url': 'https://example.com'
                }
            ]
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        verifier = WebVerifier()
        results = verifier.search_web("test query")

        # Verify
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]['title'], 'Test Result')
        self.assertEqual(results[0]['snippet'], 'This is a test snippet')
        self.assertEqual(results[0]['url'], 'https://example.com')
        mock_post.assert_called_once()

    @patch('utils.web_verifier.genai.GenerativeModel')
    @patch('utils.web_verifier.requests.post')
    def test_search_web_failure(self, mock_post, mock_model):
        """Test web search failure handling."""
        # Setup mock for requests.post to raise exception
        mock_post.side_effect = Exception("Network error")

        verifier = WebVerifier()
        results = verifier.search_web("test query")

        # Should return empty list on failure
        self.assertEqual(results, [])

    @patch('utils.web_verifier.genai.GenerativeModel')
    @patch('utils.web_verifier.requests.post')
    def test_verify_claim_with_evidence(self, mock_post, mock_model):
        """Test claim verification with evidence."""
        # Setup mock for requests.post (search)
        mock_search_response = MagicMock()
        mock_search_response.json.return_value = {
            'results': [
                {
                    'title': 'Evidence Source',
                    'content': 'The Earth is indeed round according to scientists.',
                    'url': 'https://science.example.com'
                }
            ]
        }
        mock_search_response.raise_for_status.return_value = None
        mock_post.return_value = mock_search_response

        # Setup mock for Gemini model
        mock_model_instance = MagicMock()
        mock_model.return_value = mock_model_instance
        mock_gemini_response = MagicMock()
        mock_gemini_response.text = '''{
            "status": "VERIFIED",
            "correct_fact": "",
            "confidence": 95,
            "explanation": "Multiple sources confirm the Earth is round.",
            "sources": ["https://science.example.com"]
        }'''
        mock_model_instance.generate_content.return_value = mock_gemini_response

        verifier = WebVerifier()
        result = verifier.verify_claim("The Earth is round.")

        # Verify
        self.assertEqual(result['claim'], "The Earth is round.")
        self.assertEqual(result['status'], "VERIFIED")
        self.assertEqual(result['confidence'], 95)
        self.assertIn("Multiple sources confirm", result['explanation'])
        self.assertEqual(len(result['sources']), 1)
        self.assertEqual(result['sources'][0], "https://science.example.com")

    @patch('utils.web_verifier.genai.GenerativeModel')
    @patch('utils.web_verifier.requests.post')
    def test_verify_claim_no_evidence(self, mock_post, mock_model):
        """Test claim verification when no evidence is found."""
        # Setup mock for requests.post to return empty results
        mock_search_response = MagicMock()
        mock_search_response.json.return_value = {'results': []}
        mock_search_response.raise_for_status.return_value = None
        mock_post.return_value = mock_search_response

        verifier = WebVerifier()
        result = verifier.verify_claim("This is a completely made up claim.")

        # Verify
        self.assertEqual(result['claim'], "This is a completely made up claim.")
        self.assertEqual(result['status'], "UNCERTAIN")
        self.assertEqual(result['confidence'], 0)
        self.assertIn("Insufficient evidence found", result['correct_fact'])

    @patch('utils.web_verifier.genai.GenerativeModel')
    @patch('utils.web_verifier.requests.post')
    def test_verify_claim_api_error(self, mock_post, mock_model):
        """Test claim verification with API error."""
        # Setup mock for requests.post to raise exception
        mock_post.side_effect = Exception("Tavily API error")

        verifier = WebVerifier()
        result = verifier.verify_claim("Some claim")

        # Should return uncertain result
        self.assertEqual(result['status'], "UNCERTAIN")
        self.assertEqual(result['confidence'], 0)
        self.assertIn("Verification error", result['correct_fact'])


if __name__ == '__main__':
    unittest.main()