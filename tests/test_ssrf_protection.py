import pytest
from unittest.mock import patch, MagicMock
from satya.core.scraper import Scraper

@pytest.fixture
def scraper():
    with patch('satya.core.storage.ensure_satya_dirs'):
        return Scraper()

def test_is_safe_url_valid_public_ip(scraper):
    with patch('socket.getaddrinfo') as mock_getaddrinfo:
        # Mocking a public IP address (Google DNS)
        mock_getaddrinfo.return_value = [(2, 1, 6, '', ('8.8.8.8', 0))]
        assert scraper._is_safe_url("http://google.com") is True

def test_is_safe_url_invalid_scheme(scraper):
    assert scraper._is_safe_url("ftp://example.com") is False
    assert scraper._is_safe_url("file:///etc/passwd") is False

def test_is_safe_url_private_ip(scraper):
    with patch('socket.getaddrinfo') as mock_getaddrinfo:
        # Mocking a private IP address
        mock_getaddrinfo.return_value = [(2, 1, 6, '', ('192.168.1.1', 0))]
        assert scraper._is_safe_url("http://internal.service") is False

def test_is_safe_url_loopback_ip(scraper):
    with patch('socket.getaddrinfo') as mock_getaddrinfo:
        # Mocking loopback IP address
        mock_getaddrinfo.return_value = [(2, 1, 6, '', ('127.0.0.1', 0))]
        assert scraper._is_safe_url("http://localhost") is False

def test_fetch_and_save_blocks_ssrf(scraper):
    with patch('socket.getaddrinfo') as mock_getaddrinfo:
        mock_getaddrinfo.return_value = [(2, 1, 6, '', ('127.0.0.1', 0))]
        assert scraper.fetch_and_save("http://localhost:5000") is None

@patch('satya.core.scraper.requests.get')
def test_fetch_and_save_blocks_redirect_to_ssrf(mock_get, scraper):
    with patch('socket.getaddrinfo') as mock_getaddrinfo:
        # First call for google.com (safe)
        # Second call for localhost (unsafe)
        mock_getaddrinfo.side_effect = [
            [(2, 1, 6, '', ('8.8.8.8', 0))],
            [(2, 1, 6, '', ('127.0.0.1', 0))]
        ]

        # Mock redirect response
        mock_redirect = MagicMock()
        mock_redirect.status_code = 302
        mock_redirect.headers = {'Location': 'http://localhost:5000'}

        mock_get.return_value = mock_redirect

        # Should return None because redirect is unsafe
        assert scraper.fetch_and_save("http://google.com") is None
        assert mock_get.call_count == 1
