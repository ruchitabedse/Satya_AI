import socket
import pytest
import requests
from unittest.mock import patch, MagicMock
from src.satya.core.scraper import Scraper

@pytest.fixture
def scraper():
    return Scraper()

def test_is_safe_url_blocks_local_ip(scraper):
    with patch('socket.getaddrinfo') as mock_getaddrinfo:
        # Mocking 127.0.0.1
        mock_getaddrinfo.return_value = [(socket.AF_INET, socket.SOCK_STREAM, 6, '', ('127.0.0.1', 80))]
        assert scraper._is_safe_url("http://127.0.0.1") == False
        assert scraper._is_safe_url("http://localhost") == False

def test_is_safe_url_blocks_private_ip(scraper):
    with patch('socket.getaddrinfo') as mock_getaddrinfo:
        # Mocking 192.168.1.1
        mock_getaddrinfo.return_value = [(socket.AF_INET, socket.SOCK_STREAM, 6, '', ('192.168.1.1', 80))]
        assert scraper._is_safe_url("http://192.168.1.1") == False

def test_is_safe_url_allows_global_ip(scraper):
    with patch('socket.getaddrinfo') as mock_getaddrinfo:
        # Mocking a global IP (e.g., 8.8.8.8)
        mock_getaddrinfo.return_value = [(socket.AF_INET, socket.SOCK_STREAM, 6, '', ('8.8.8.8', 80))]
        assert scraper._is_safe_url("http://google.com") == True

def test_fetch_and_save_blocks_ssrf(scraper):
    with patch('socket.getaddrinfo') as mock_getaddrinfo:
        mock_getaddrinfo.return_value = [(socket.AF_INET, socket.SOCK_STREAM, 6, '', ('127.0.0.1', 80))]
        result = scraper.fetch_and_save("http://127.0.0.1:5000")
        assert result is None

def test_fetch_and_save_follows_safe_redirects(scraper):
    with patch('src.satya.core.scraper.Scraper._is_safe_url') as mock_is_safe:
        mock_is_safe.side_effect = [True, True]

        with patch('src.satya.core.scraper.requests.Session') as mock_session_cls:
            mock_session = mock_session_cls.return_value

            # First call is a redirect
            mock_redirect = MagicMock()
            mock_redirect.status_code = 302
            mock_redirect.headers = {'Location': 'https://safe.com/final'}

            # Second call is the final page
            mock_final = MagicMock()
            mock_final.status_code = 200
            mock_final.content = b"<html><head><title>Final Page</title></head><body>Content</body></html>"
            mock_final.text = "<html><head><title>Final Page</title></head><body>Content</body></html>"

            mock_session.get.side_effect = [mock_redirect, mock_final]

            # Use a real Scraper instance but mock the storage and git parts
            with patch('src.satya.core.storage.save_markdown') as mock_save:
                # The scraper will extract "Final Page" from the HTML
                # then safe_title = "Final_Page"
                # filename = "Final_Page.md"
                mock_save.return_value = "Final_Page.md"
                with patch('src.satya.core.git_handler.GitHandler.commit_and_push'):
                    # Manually mock soup.title for simplicity if BeautifulSoup is being tricky in mock
                    with patch('src.satya.core.scraper.BeautifulSoup') as mock_soup_cls:
                        mock_soup = mock_soup_cls.return_value
                        mock_soup.title.string.strip.return_value = "Final Page"

                        result = scraper.fetch_and_save("http://safe.com/start", title="Final Page")
                        assert result == "Final_Page.md"
                        assert mock_session.get.call_count == 2

def test_fetch_and_save_blocks_unsafe_redirects(scraper):
    with patch('src.satya.core.scraper.Scraper._is_safe_url') as mock_is_safe:
        # First URL is safe, second (redirect target) is unsafe
        mock_is_safe.side_effect = [True, False]

        with patch('src.satya.core.scraper.requests.Session') as mock_session_cls:
            mock_session = mock_session_cls.return_value

            mock_redirect = MagicMock()
            mock_redirect.status_code = 302
            mock_redirect.headers = {'Location': 'http://127.0.0.1/admin'}
            mock_session.get.return_value = mock_redirect

            result = scraper.fetch_and_save("http://safe.com/start")
            assert result is None
            assert mock_session.get.call_count == 1 # Blocked before second fetch
