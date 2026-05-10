import pytest
import socket
from unittest.mock import MagicMock, patch
from src.satya.core.scraper import Scraper

@pytest.fixture
def scraper():
    return Scraper()

def test_is_safe_url_global_ip(scraper):
    with patch('socket.getaddrinfo') as mock_getaddr:
        # Mocking a global IP (Google DNS)
        mock_getaddr.return_value = [(socket.AF_INET, socket.SOCK_STREAM, 6, '', ('8.8.8.8', 80))]
        assert scraper._is_safe_url("http://google.com") is True

def test_is_safe_url_local_ip(scraper):
    with patch('socket.getaddrinfo') as mock_getaddr:
        # Mocking a local IP
        mock_getaddr.return_value = [(socket.AF_INET, socket.SOCK_STREAM, 6, '', ('127.0.0.1', 80))]
        assert scraper._is_safe_url("http://localhost") is False

def test_is_safe_url_private_ip(scraper):
    with patch('socket.getaddrinfo') as mock_getaddr:
        # Mocking a private IP
        mock_getaddr.return_value = [(socket.AF_INET, socket.SOCK_STREAM, 6, '', ('192.168.1.1', 80))]
        assert scraper._is_safe_url("http://internal.service") is False

def test_fetch_and_save_blocks_ssrf(scraper):
    with patch.object(scraper, '_is_safe_url', return_value=False):
        result = scraper.fetch_and_save("http://malicious.com")
        assert result is None

def test_fetch_and_save_blocks_ssrf_on_redirect(scraper):
    # Mocking initial URL as safe, but redirect URL as unsafe
    def side_effect(url):
        if url == "http://safe.com":
            return True
        return False

    with patch.object(scraper, '_is_safe_url', side_effect=side_effect):
        with patch.object(scraper.session, 'get') as mock_get:
            # Mock initial response to be a redirect to an unsafe URL
            mock_redirect = MagicMock()
            mock_redirect.status_code = 302
            mock_redirect.headers = {'Location': 'http://127.0.0.1:5000'}
            mock_get.return_value = mock_redirect

            result = scraper.fetch_and_save("http://safe.com")
            assert result is None
            assert mock_get.call_count == 1 # Should stop after the first safe check + redirect to unsafe
