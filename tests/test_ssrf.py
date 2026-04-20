import pytest
from unittest.mock import patch, MagicMock
from satya.core.scraper import Scraper

@pytest.fixture
def scraper():
    return Scraper()

def test_is_safe_url_valid(scraper):
    with patch('socket.getaddrinfo') as mock_getaddrinfo:
        # Mocking a global public IP
        mock_getaddrinfo.return_value = [(None, None, None, None, ('93.184.216.34', 443))]
        assert scraper._is_safe_url("https://example.com") is True

def test_is_safe_url_invalid_scheme(scraper):
    assert scraper._is_safe_url("ftp://example.com") is False
    assert scraper._is_safe_url("file:///etc/passwd") is False

def test_is_safe_url_loopback(scraper):
    with patch('socket.getaddrinfo') as mock_getaddrinfo:
        mock_getaddrinfo.return_value = [(None, None, None, None, ('127.0.0.1', 80))]
        assert scraper._is_safe_url("http://localhost") is False

def test_is_safe_url_private_ip(scraper):
    with patch('socket.getaddrinfo') as mock_getaddrinfo:
        mock_getaddrinfo.return_value = [(None, None, None, None, ('192.168.1.1', 80))]
        assert scraper._is_safe_url("http://192.168.1.1") is False

def test_is_safe_url_metadata_service(scraper):
    with patch('socket.getaddrinfo') as mock_getaddrinfo:
        mock_getaddrinfo.return_value = [(None, None, None, None, ('169.254.169.254', 80))]
        assert scraper._is_safe_url("http://169.254.169.254/latest/meta-data/") is False

def test_fetch_and_save_blocks_ssrf(scraper):
    with patch('satya.core.scraper.requests.get') as mock_get:
        # Mocking an unsafe URL attempt
        with patch('socket.getaddrinfo') as mock_getaddrinfo:
            mock_getaddrinfo.return_value = [(None, None, None, None, ('127.0.0.1', 80))]
            result = scraper.fetch_and_save("http://localhost/admin")
            assert result is None
            mock_get.assert_not_called()

def test_fetch_and_save_blocks_redirect_ssrf(scraper):
    with patch('satya.core.scraper.requests.get') as mock_get:
        # First request is safe, but redirects to unsafe
        mock_response = MagicMock()
        mock_response.is_redirect = True
        mock_response.headers = {'Location': 'http://127.0.0.1/admin'}

        mock_get.return_value = mock_response

        with patch('socket.getaddrinfo') as mock_getaddrinfo:
            # First hop is safe
            # Second hop is unsafe
            mock_getaddrinfo.side_effect = [
                [(None, None, None, None, ('93.184.216.34', 80))], # example.com
                [(None, None, None, None, ('127.0.0.1', 80))]      # localhost
            ]

            result = scraper.fetch_and_save("http://example.com/redirect")
            assert result is None
            # requests.get should have been called once for the first hop
            assert mock_get.call_count == 1
