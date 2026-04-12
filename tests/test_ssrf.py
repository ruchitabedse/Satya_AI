import pytest
from satya.core.scraper import Scraper
from unittest.mock import patch, MagicMock
import requests
import socket

def test_ssrf_protection_loopback():
    scraper = Scraper()
    # This should fail if SSRF protection is working
    result = scraper.fetch_and_save("http://127.0.0.1/admin")
    assert result is None

def test_ssrf_protection_private_ip():
    scraper = Scraper()
    result = scraper.fetch_and_save("http://192.168.1.1/config")
    assert result is None

def test_ssrf_protection_metadata_service():
    scraper = Scraper()
    result = scraper.fetch_and_save("http://169.254.169.254/latest/meta-data/")
    assert result is None

def test_ssrf_protection_dns_resolution():
    scraper = Scraper()
    # Assuming 'localhost' resolves to 127.0.0.1 or ::1
    result = scraper.fetch_and_save("http://localhost/info")
    assert result is None

@patch('satya.core.scraper.requests.Session.get')
def test_legitimate_url_passes(mock_get):
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.content = b"<html><title>Test</title><body>Hello</body></html>"
    mock_response.text = "<html><title>Test</title><body>Hello</body></html>"
    mock_response.is_redirect = False
    mock_get.return_value = mock_response

    scraper = Scraper()
    # Use a URL that we know resolves to a global IP in this environment
    result = scraper.fetch_and_save("https://www.google.com")
    assert result is not None

@patch('satya.core.scraper.requests.Session.get')
def test_ssrf_redirect_bypass_blocked(mock_get):
    # First response is a redirect to a private IP
    mock_redirect = MagicMock()
    mock_redirect.status_code = 302
    mock_redirect.is_redirect = True
    mock_redirect.headers = {'Location': 'http://127.0.0.1/admin'}

    mock_get.return_value = mock_redirect

    scraper = Scraper()
    # Use a URL that we know resolves to a global IP
    result = scraper.fetch_and_save("https://www.google.com/redirect")
    assert result is None

    # Verify that it only made 1 request and then stopped because the redirect was unsafe
    assert mock_get.call_count == 1

@patch('satya.core.scraper.requests.Session.get')
def test_legitimate_redirect_passes(mock_get):
    # First response is a redirect to another public URL
    mock_redirect = MagicMock()
    mock_redirect.status_code = 302
    mock_redirect.is_redirect = True
    mock_redirect.headers = {'Location': 'https://www.google.com/search'}

    mock_final = MagicMock()
    mock_final.status_code = 200
    mock_final.is_redirect = False
    mock_final.content = b"<html><title>Final</title><body>Final</body></html>"
    mock_final.text = "<html><title>Final</title><body>Final</body></html>"

    mock_get.side_effect = [mock_redirect, mock_final]

    scraper = Scraper()
    result = scraper.fetch_and_save("https://www.google.com/redirect")
    assert result is not None
    assert mock_get.call_count == 2
