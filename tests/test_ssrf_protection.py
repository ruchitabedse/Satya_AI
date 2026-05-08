import sys
import os
import unittest
from unittest.mock import patch, MagicMock

# Add src to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from satya.core.scraper import Scraper

class TestScraperSSRF(unittest.TestCase):
    def setUp(self):
        self.scraper = Scraper(repo_path=".")

    @patch('satya.core.scraper.socket.getaddrinfo')
    @patch('satya.core.scraper.requests.Session')
    def test_ssrf_protection_blocks_internal_ip(self, mock_session_class, mock_getaddrinfo):
        mock_session = mock_session_class.return_value
        # Mock hostname resolution to an internal IP (IPv4)
        mock_getaddrinfo.return_value = [(None, None, None, None, ("127.0.0.1", 80))]

        internal_url = "http://internal-service/admin"
        filename = self.scraper.fetch_and_save(internal_url)

        self.assertIsNone(filename)
        mock_session.get.assert_not_called()

    @patch('satya.core.scraper.socket.getaddrinfo')
    @patch('satya.core.scraper.requests.Session')
    def test_ssrf_protection_blocks_internal_ipv6(self, mock_session_class, mock_getaddrinfo):
        mock_session = mock_session_class.return_value
        # Mock hostname resolution to an internal IPv6 address
        mock_getaddrinfo.return_value = [(None, None, None, None, ("::1", 80))]

        internal_url = "http://internal-service-v6/admin"
        filename = self.scraper.fetch_and_save(internal_url)

        self.assertIsNone(filename)
        mock_session.get.assert_not_called()

    @patch('satya.core.scraper.socket.getaddrinfo')
    @patch('satya.core.scraper.requests.Session')
    @patch('satya.core.scraper.BeautifulSoup')
    def test_ssrf_protection_allows_public_ip(self, mock_bs, mock_session_class, mock_getaddrinfo):
        mock_session = mock_session_class.return_value
        # Mock hostname resolution to a public IP
        mock_getaddrinfo.return_value = [(None, None, None, None, ("8.8.8.8", 80))]

        # Mock a successful response
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.content = b"content"
        mock_response.text = "text"
        mock_session.get.return_value = mock_response

        # Mock BeautifulSoup
        mock_soup = mock_bs.return_value
        mock_soup.title.string = "Public Page"

        public_url = "http://google.com"
        filename = self.scraper.fetch_and_save(public_url)

        self.assertIsNotNone(filename)
        self.assertEqual(filename, "Public_Page.md")
        mock_session.get.assert_called_once()

    @patch('satya.core.scraper.socket.getaddrinfo')
    @patch('satya.core.scraper.requests.Session')
    @patch('satya.core.scraper.BeautifulSoup')
    def test_ssrf_protection_handles_relative_redirects(self, mock_bs, mock_session_class, mock_getaddrinfo):
        mock_session = mock_session_class.return_value
        # All resolved IPs are public
        mock_getaddrinfo.return_value = [(None, None, None, None, ("8.8.8.8", 80))]

        # 1. Redirect to relative path
        redirect_response = MagicMock()
        redirect_response.status_code = 302
        redirect_response.headers = {'Location': '/new-path'}

        # 2. Final success response
        success_response = MagicMock()
        success_response.status_code = 200
        success_response.content = b"content"
        success_response.text = "text"

        mock_session.get.side_effect = [redirect_response, success_response]

        # Mock BeautifulSoup
        mock_soup = mock_bs.return_value
        mock_soup.title.string = "Redirected Page"

        public_url = "http://google.com/old-path"
        filename = self.scraper.fetch_and_save(public_url)

        self.assertIsNotNone(filename)
        self.assertEqual(filename, "Redirected_Page.md")
        self.assertEqual(mock_session.get.call_count, 2)
        # Check that it correctly joined the URL
        mock_session.get.assert_called_with("http://google.com/new-path", timeout=10, allow_redirects=False)

    @patch('satya.core.scraper.socket.getaddrinfo')
    @patch('satya.core.scraper.requests.Session')
    def test_ssrf_protection_blocks_internal_redirect(self, mock_session_class, mock_getaddrinfo):
        mock_session = mock_session_class.return_value
        # 1. Resolve first hop (public)
        # 2. Resolve second hop (internal)
        mock_getaddrinfo.side_effect = [
            [(None, None, None, None, ("8.8.8.8", 80))],
            [(None, None, None, None, ("127.0.0.1", 80))]
        ]

        # Mock a redirect response
        redirect_response = MagicMock()
        redirect_response.status_code = 302
        redirect_response.headers = {'Location': 'http://internal-service/secret'}

        mock_session.get.return_value = redirect_response

        public_url = "http://public-service/redirect"
        filename = self.scraper.fetch_and_save(public_url)

        self.assertIsNone(filename)
        # Should have called get once for the public URL, but not for the internal one
        self.assertEqual(mock_session.get.call_count, 1)

if __name__ == "__main__":
    unittest.main()
