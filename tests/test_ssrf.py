import sys
import os
sys.path.insert(0, os.path.join(os.getcwd(), 'src'))
from satya.core.scraper import Scraper, is_safe_url
import unittest
from unittest.mock import patch, MagicMock

class TestSSRF(unittest.TestCase):
    def test_is_safe_url_schemes(self):
        self.assertTrue(is_safe_url("http://example.com"))
        self.assertTrue(is_safe_url("https://example.com"))
        self.assertFalse(is_safe_url("ftp://example.com"))
        self.assertFalse(is_safe_url("file:///etc/passwd"))
        self.assertFalse(is_safe_url("gopher://example.com"))

    def test_is_safe_url_ips(self):
        # 127.0.0.1 is not global
        self.assertFalse(is_safe_url("http://127.0.0.1"))
        self.assertFalse(is_safe_url("http://localhost"))
        self.assertFalse(is_safe_url("http://192.168.1.1"))
        self.assertFalse(is_safe_url("http://10.0.0.1"))
        self.assertFalse(is_safe_url("http://169.254.169.254")) # AWS Metadata

    @patch('satya.core.scraper.requests.Session')
    def test_scraper_blocks_ssrf(self, mock_session_cls):
        mock_session = mock_session_cls.return_value
        scraper = Scraper()
        result = scraper.fetch_and_save("http://127.0.0.1:9999")
        self.assertIsNone(result)
        mock_session.get.assert_not_called()

    @patch('satya.core.scraper.is_safe_url')
    @patch('satya.core.scraper.requests.Session')
    def test_scraper_blocks_redirect_ssrf(self, mock_session_cls, mock_is_safe):
        mock_session = mock_session_cls.return_value
        # First URL is safe, second (redirect) is not
        mock_is_safe.side_effect = [True, False]

        mock_response = MagicMock()
        mock_response.status_code = 302
        mock_response.headers = {'Location': 'http://127.0.0.1/secret'}
        mock_session.get.return_value = mock_response

        scraper = Scraper()
        result = scraper.fetch_and_save("http://safe-site.com")
        self.assertIsNone(result)
        self.assertEqual(mock_session.get.call_count, 1) # Only first call made

if __name__ == "__main__":
    unittest.main()
