import unittest
from unittest.mock import patch, MagicMock
import os
import sys

# Ensure src is in path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from satya.core.scraper import Scraper

class TestSSRF(unittest.TestCase):
    def setUp(self):
        self.scraper = Scraper()

    @patch('satya.core.scraper.requests.Session')
    @patch('socket.getaddrinfo')
    def test_blocks_loopback(self, mock_addr, mock_session):
        mock_addr.return_value = [(2, 1, 6, '', ('127.0.0.1', 80))]
        result = self.scraper.fetch_and_save("http://127.0.0.1")
        self.assertIsNone(result)
        mock_session.return_value.get.assert_not_called()

    @patch('satya.core.scraper.requests.Session')
    @patch('socket.getaddrinfo')
    def test_blocks_private_ip(self, mock_addr, mock_session):
        mock_addr.return_value = [(2, 1, 6, '', ('192.168.1.1', 80))]
        result = self.scraper.fetch_and_save("http://192.168.1.1")
        self.assertIsNone(result)
        mock_session.return_value.get.assert_not_called()

    @patch('satya.core.scraper.requests.Session')
    @patch('socket.getaddrinfo')
    def test_allows_public_url(self, mock_addr, mock_session):
        mock_addr.return_value = [(2, 1, 6, '', ('93.184.216.34', 80))] # example.com

        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.text = "<html><title>Test</title><body>Hello</body></html>"
        mock_response.content = mock_response.text.encode('utf-8')
        mock_session.return_value.get.return_value = mock_response

        result = self.scraper.fetch_and_save("http://example.com")
        self.assertIsNotNone(result)
        self.assertTrue(result.endswith(".md"))
        mock_session.return_value.get.assert_called_once()

    @patch('satya.core.scraper.requests.Session')
    @patch('socket.getaddrinfo')
    def test_blocks_redirect_to_private(self, mock_addr, mock_session):
        # First call is public
        # Second call (redirect) is private
        mock_addr.side_effect = [
            [(2, 1, 6, '', ('93.184.216.34', 80))], # example.com
            [(2, 1, 6, '', ('127.0.0.1', 80))]     # localhost
        ]

        mock_redirect = MagicMock()
        mock_redirect.status_code = 302
        mock_redirect.headers = {'Location': 'http://localhost/secret'}

        mock_session.return_value.get.return_value = mock_redirect

        result = self.scraper.fetch_and_save("http://example.com")
        self.assertIsNone(result)
        # Should be called once for example.com, then blocked before calling for localhost
        self.assertEqual(mock_session.return_value.get.call_count, 1)

if __name__ == '__main__':
    unittest.main()
