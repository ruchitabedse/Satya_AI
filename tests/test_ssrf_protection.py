import pytest
from unittest.mock import patch, MagicMock
from satya.core.scraper import Scraper
import socket
import requests

@pytest.fixture
def scraper():
    with patch('satya.core.storage.ensure_satya_dirs'):
        with patch('satya.core.git_handler.GitHandler'):
            return Scraper()

def test_fetch_and_save_blocks_local_ip(scraper):
    url = "http://127.0.0.1/admin"

    with patch('socket.getaddrinfo') as mock_getaddrinfo:
        mock_getaddrinfo.return_value = [(socket.AF_INET, socket.SOCK_STREAM, 6, '', ('127.0.0.1', 80))]

        with patch('satya.core.scraper.requests.get') as mock_get:
            with patch('satya.core.storage.save_markdown') as mock_save:
                result = scraper.fetch_and_save(url)

                # Should be blocked
                assert result is None
                mock_get.assert_not_called()
                mock_save.assert_not_called()

def test_fetch_and_save_blocks_private_ip(scraper):
    url = "http://192.168.1.1/config"
    with patch('socket.getaddrinfo') as mock_getaddrinfo:
        mock_getaddrinfo.return_value = [(socket.AF_INET, socket.SOCK_STREAM, 6, '', ('192.168.1.1', 80))]
        with patch('satya.core.scraper.requests.get') as mock_get:
            with patch('satya.core.storage.save_markdown') as mock_save:
                result = scraper.fetch_and_save(url)
                assert result is None
                mock_get.assert_not_called()

def test_fetch_and_save_blocks_unsafe_scheme(scraper):
    url = "file:///etc/passwd"
    with patch('satya.core.scraper.requests.get') as mock_get:
        with patch('satya.core.storage.save_markdown') as mock_save:
            result = scraper.fetch_and_save(url)
            assert result is None
            mock_get.assert_not_called()

def test_fetch_and_save_blocks_malicious_redirect(scraper):
    url = "http://safe.com/redirect"
    unsafe_url = "http://169.254.169.254/latest/meta-data/"

    with patch('socket.getaddrinfo') as mock_getaddrinfo:
        # First call for safe.com, second for metadata IP
        mock_getaddrinfo.side_effect = [
            [(socket.AF_INET, socket.SOCK_STREAM, 6, '', ('93.184.216.34', 80))], # safe.com
            [(socket.AF_INET, socket.SOCK_STREAM, 6, '', ('169.254.169.254', 80))] # AWS metadata
        ]

        # Mock requests.get to return a redirect first
        mock_resp_redirect = MagicMock()
        mock_resp_redirect.status_code = 302
        mock_resp_redirect.headers = {'Location': unsafe_url}

        with patch('satya.core.scraper.requests.get') as mock_get:
            mock_get.return_value = mock_resp_redirect

            result = scraper.fetch_and_save(url)
            assert result is None
            # It should call mock_get once for the initial URL, but should NOT call it for the second one
            assert mock_get.call_count == 1
