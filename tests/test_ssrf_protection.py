import unittest
from unittest.mock import patch, MagicMock
import sys
import os

# Ensure src is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from satya.core.scraper import is_safe_url, Scraper

class TestSSRFProtection(unittest.TestCase):
    def test_is_safe_url_valid(self):
        # Public IP or hostname resolving to public IP (mocked)
        with patch('socket.getaddrinfo') as mock_getaddr:
            mock_getaddr.return_value = [(None, None, None, None, ('93.184.216.34', 80))]
            self.assertTrue(is_safe_url("http://example.com"))

    def test_is_safe_url_loopback(self):
        # Loopback IP
        self.assertFalse(is_safe_url("http://127.0.0.1"))
        self.assertFalse(is_safe_url("http://localhost"))

    def test_is_safe_url_private_ip(self):
        # Private IP ranges
        self.assertFalse(is_safe_url("http://10.0.0.1"))
        self.assertFalse(is_safe_url("http://192.168.1.1"))
        self.assertFalse(is_safe_url("http://172.16.0.1"))

    def test_is_safe_url_invalid_scheme(self):
        self.assertFalse(is_safe_url("file:///etc/passwd"))
        self.assertFalse(is_safe_url("gopher://localhost"))

    @patch('satya.core.scraper.requests.get')
    def test_fetch_and_save_ssrf_blocked(self, mock_get):
        scraper = Scraper()
        # Should be blocked before requests.get is called
        result = scraper.fetch_and_save("http://127.0.0.1")
        self.assertIsNone(result)
        mock_get.assert_not_called()

    @patch('satya.core.scraper.requests.get')
    @patch('satya.core.scraper.is_safe_url')
    def test_fetch_and_save_redirect_chain_validation(self, mock_is_safe, mock_get):
        scraper = Scraper()

        # First URL is safe, second (redirect) is not
        mock_is_safe.side_effect = [True, False]

        # Mock first response as a redirect
        mock_resp1 = MagicMock()
        mock_resp1.is_redirect = True
        mock_resp1.headers = {'Location': 'http://127.0.0.1'}

        mock_get.return_value = mock_resp1

        result = scraper.fetch_and_save("http://example.com")
        self.assertIsNone(result)
        # requests.get should only be called once for the safe URL
        self.assertEqual(mock_get.call_count, 1)

if __name__ == "__main__":
    unittest.main()
