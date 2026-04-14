import pytest
import requests
from unittest.mock import MagicMock, patch
from satya.core.scraper import Scraper

@pytest.fixture
def scraper():
    return Scraper()

def test_is_safe_url_valid_schemes(scraper):
    assert scraper._is_safe_url("http://google.com") is True
    assert scraper._is_safe_url("https://google.com") is True
    assert scraper._is_safe_url("ftp://google.com") is False
    assert scraper._is_safe_url("file:///etc/passwd") is False

@patch("socket.getaddrinfo")
def test_is_safe_url_blocked_ips(mock_getaddrinfo, scraper):
    # Loopback
    mock_getaddrinfo.return_value = [(None, None, None, None, ("127.0.0.1",))]
    assert scraper._is_safe_url("http://localhost") is False

    # Private (Class A)
    mock_getaddrinfo.return_value = [(None, None, None, None, ("10.0.0.1",))]
    assert scraper._is_safe_url("http://10.0.0.1") is False

    # Private (Class C)
    mock_getaddrinfo.return_value = [(None, None, None, None, ("192.168.1.1",))]
    assert scraper._is_safe_url("http://192.168.1.1") is False

    # IPv6 Loopback
    mock_getaddrinfo.return_value = [(None, None, None, None, ("::1",))]
    assert scraper._is_safe_url("http://[::1]") is False

    # Public IP
    mock_getaddrinfo.return_value = [(None, None, None, None, ("8.8.8.8",))]
    assert scraper._is_safe_url("http://8.8.8.8") is True

@patch("satya.core.scraper.requests.Session.get")
@patch("satya.core.scraper.Scraper._is_safe_url")
def test_fetch_and_save_ssrf_initial_url_blocked(mock_is_safe, mock_get, scraper):
    mock_is_safe.return_value = False
    result = scraper.fetch_and_save("http://malicious.com")
    assert result is None
    mock_get.assert_not_called()

@patch("satya.core.scraper.requests.Session")
@patch("satya.core.scraper.Scraper._is_safe_url")
def test_fetch_and_save_ssrf_redirect_blocked(mock_is_safe, mock_session_class, scraper):
    # Initial URL is safe, redirect is not
    mock_is_safe.side_effect = [True, False]

    # We must use a real int for status_code because of the comparison in scraper.py
    mock_session = mock_session_class.return_value
    mock_response = MagicMock()
    mock_response.status_code = 302
    mock_response.headers = {"Location": "http://localhost/admin"}
    mock_session.get.return_value = mock_response

    result = scraper.fetch_and_save("http://safe.com")
    assert result is None
    # If the first hop worked, get should be called once
    assert mock_session.get.call_count == 1
