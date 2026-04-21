import pytest
from unittest.mock import MagicMock, patch
from satya.core.scraper import Scraper, is_safe_url

def test_is_safe_url_valid():
    assert is_safe_url("https://www.google.com") == True
    assert is_safe_url("http://example.com") == True

def test_is_safe_url_invalid_scheme():
    assert is_safe_url("ftp://example.com") == False
    assert is_safe_url("file:///etc/passwd") == False
    assert is_safe_url("gopher://example.com") == False

def test_is_safe_url_loopback():
    assert is_safe_url("http://127.0.0.1") == False
    assert is_safe_url("http://localhost") == False
    assert is_safe_url("http://[::1]") == False

def test_is_safe_url_private_ip():
    assert is_safe_url("http://192.168.1.1") == False
    assert is_safe_url("http://10.0.0.1") == False
    assert is_safe_url("http://172.16.0.1") == False

def test_is_safe_url_link_local():
    assert is_safe_url("http://169.254.169.254") == False

@patch('satya.core.scraper.requests.Session')
def test_fetch_and_save_blocks_ssrf(mock_session_cls):
    mock_session = mock_session_cls.return_value
    scraper = Scraper()

    # Try to scrape a local IP
    result = scraper.fetch_and_save("http://127.0.0.1:5000")
    assert result is None
    assert mock_session.get.call_count == 0

@patch('satya.core.scraper.requests.Session')
@patch('satya.core.scraper.is_safe_url')
def test_fetch_and_save_follows_safe_redirect(mock_is_safe, mock_session_cls):
    mock_is_safe.side_effect = [True, True]
    mock_session = mock_session_cls.return_value

    # First response is a redirect
    mock_resp1 = MagicMock()
    mock_resp1.is_redirect = True
    mock_resp1.is_permanent_redirect = False
    mock_resp1.headers = {'Location': 'https://example.com/final'}

    # Second response is success
    mock_resp2 = MagicMock()
    mock_resp2.is_redirect = False
    mock_resp2.is_permanent_redirect = False
    mock_resp2.status_code = 200
    mock_resp2.content = b"<html><title>Final Page</title><body>Hello</body></html>"
    mock_resp2.text = "<html><title>Final Page</title><body>Hello</body></html>"

    # Mock BeautifulSoup manually because it might be hard to mock its complex behavior
    with patch('satya.core.scraper.BeautifulSoup') as mock_bs:
        mock_soup = MagicMock()
        mock_soup.title.string = "Final Page"
        mock_bs.return_value = mock_soup

        mock_session.get.side_effect = [mock_resp1, mock_resp2]

        with patch('satya.core.storage.save_markdown') as mock_save:
            mock_save.return_value = "satya_data/truth/Final_Page.md"
            scraper = Scraper()
            result = scraper.fetch_and_save("https://example.com/start")

            assert result == "Final_Page.md"
            assert mock_session.get.call_count == 2
            assert mock_is_safe.call_count == 2

@patch('satya.core.scraper.requests.Session')
def test_fetch_and_save_blocks_unsafe_redirect(mock_session_cls):
    mock_session = mock_session_cls.return_value

    # First response is a redirect to localhost
    mock_resp1 = MagicMock()
    mock_resp1.is_redirect = True
    mock_resp1.is_permanent_redirect = False
    mock_resp1.headers = {'Location': 'http://127.0.0.1/admin'}

    mock_session.get.side_effect = [mock_resp1]

    scraper = Scraper()
    result = scraper.fetch_and_save("https://example.com/start")

    assert result is None
    assert mock_session.get.call_count == 1 # Only the first request is made
