import sys
import os
import unittest
import socket
from unittest.mock import patch, MagicMock

# Add src to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from satya.core.scraper import Scraper

class TestSSRFProtection(unittest.TestCase):
    def setUp(self):
        self.scraper = Scraper()

    def test_is_safe_url_public_ip(self):
        # google.com should resolve to public IPs
        self.assertTrue(self.scraper._is_safe_url("https://www.google.com"))

    def test_is_safe_url_private_ip(self):
        # Localhost and private ranges should be blocked
        self.assertFalse(self.scraper._is_safe_url("http://127.0.0.1"))
        self.assertFalse(self.scraper._is_safe_url("http://192.168.1.1"))
        self.assertFalse(self.scraper._is_safe_url("http://10.0.0.1"))
        self.assertFalse(self.scraper._is_safe_url("http://169.254.169.254")) # AWS Metadata

    @patch('satya.core.scraper.socket.getaddrinfo')
    def test_is_safe_url_mocked_private(self, mock_getaddrinfo):
        # Mocking a hostname that resolves to a private IP
        mock_getaddrinfo.return_value = [(socket.AF_INET, socket.SOCK_STREAM, 6, '', ('127.0.0.1', 0))]
        self.assertFalse(self.scraper._is_safe_url("http://malicious.com"))

    @patch('satya.core.scraper.requests.get')
    @patch('satya.core.scraper.storage.save_markdown')
    def test_fetch_and_save_blocks_ssrf_redirect(self, mock_save, mock_get):
        # Setup mock for initial safe request that redirects to unsafe
        mock_response_1 = MagicMock()
        mock_response_1.status_code = 302
        mock_response_1.headers = {'Location': 'http://127.0.0.1/admin'}

        mock_get.side_effect = [mock_response_1]

        # Should return None because it blocks the second hop
        # We need to use a URL that resolves to a public IP for the first hop
        result = self.scraper.fetch_and_save("https://www.google.com")
        self.assertIsNone(result)
        # Should only have called GET once
        self.assertEqual(mock_get.call_count, 1)

if __name__ == '__main__':
    unittest.main()
