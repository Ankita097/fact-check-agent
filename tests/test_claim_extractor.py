import os
import sys
import unittest
from unittest.mock import patch, MagicMock

# Add the project root to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from utils.claim_extractor import ClaimExtractor


class TestClaimExtractor(unittest.TestCase):
    def setUp(self):
        """Set up test fixtures before each test method."""
        # Mock environment variable for API key
        self.env_patcher = patch.dict('os.environ', {'GOOGLE_API_KEY': 'test_api_key'})
        self.env_patcher.start()

    def tearDown(self):
        """Tear down test fixtures after each test method."""
        self.env_patcher.stop()

    @patch('utils.claim_extractor.genai.GenerativeModel')
    def test_initialize_with_api_key(self, mock_model):
        """Test that ClaimExtractor initializes correctly with API key."""
        extractor = ClaimExtractor()
        self.assertIsNotNone(extractor)
        mock_model.assert_called_once_with('gemini-2.5-flash')

    @patch('utils.claim_extractor.genai.GenerativeModel')
    def test_extract_claims_empty_text(self, mock_model):
        """Test extracting claims from empty text."""
        # Setup mock
        mock_instance = MagicMock()
        mock_model.return_value = mock_instance
        mock_instance.generate_content.return_value.text = "[]"

        extractor = ClaimExtractor()
        result = extractor.extract_claims("")

        # Verify
        self.assertEqual(result, [])
        mock_instance.generate_content.assert_called_once()

    @patch('utils.claim_extractor.genai.GenerativeModel')
    def test_extract_claims_valid_response(self, mock_model):
        """Test extracting claims with valid JSON response."""
        # Setup mock
        mock_instance = MagicMock()
        mock_model.return_value = mock_instance
        mock_response = MagicMock()
        mock_response.text = '[{"claim": "The Earth is round.", "context": "In the text...", "type": "factual_claim"}]'
        mock_instance.generate_content.return_value = mock_response

        extractor = ClaimExtractor()
        result = extractor.extract_claims("The Earth is round.")

        # Verify
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]['claim'], "The Earth is round.")
        self.assertEqual(result[0]['context'], "In the text...")
        self.assertEqual(result[0]['type'], "factual_claim")

    @patch('utils.claim_extractor.genai.GenerativeModel')
    def test_extract_claims_malformed_json(self, mock_model):
        """Test handling of malformed JSON response."""
        # Setup mock
        mock_instance = MagicMock()
        mock_model.return_value = mock_instance
        mock_instance.generate_content.return_value.text = "Invalid JSON response"

        extractor = ClaimExtractor()
        result = extractor.extract_claims("Some text")

        # Should return empty list on JSON decode error
        self.assertEqual(result, [])

    @patch('utils.claim_extractor.genai.GenerativeModel')
    def test_extract_claims_api_error(self, mock_model):
        """Test handling of API errors during claim extraction."""
        # Setup mock
        mock_instance = MagicMock()
        mock_model.return_value = mock_instance
        mock_instance.generate_content.side_effect = Exception("API Error")

        extractor = ClaimExtractor()
        result = extractor.extract_claims("Some text")

        # Should return empty list on API error
        self.assertEqual(result, [])


if __name__ == '__main__':
    unittest.main()