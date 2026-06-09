import pytest
from satya.core.scraper import Scraper
from unittest.mock import patch, MagicMock

@pytest.fixture
def scraper():
    return Scraper()

def test_is_safe_url_google(scraper):
    assert scraper._is_safe_url("https://google.com") is True

def test_is_safe_url_localhost(scraper):
    assert scraper._is_safe_url("http://localhost:5000") is False
    assert scraper._is_safe_url("http://127.0.0.1:5000") is False

def test_is_safe_url_internal(scraper):
    assert scraper._is_safe_url("http://192.168.1.1") is False
    assert scraper._is_safe_url("http://10.0.0.1") is False

def test_is_safe_url_metadata(scraper):
    assert scraper._is_safe_url("http://169.254.169.254/latest/meta-data/") is False

def test_is_safe_url_invalid_scheme(scraper):
    assert scraper._is_safe_url("ftp://google.com") is False
    assert scraper._is_safe_url("file:///etc/passwd") is False

@patch('requests.get')
def test_fetch_and_save_blocks_ssrf(mock_get, scraper):
    result = scraper.fetch_and_save("http://localhost:5000")
    assert result is None
    mock_get.assert_not_called()

@patch('requests.get')
def test_fetch_and_save_blocks_redirect_to_ssrf(mock_get, scraper):
    # Mock first request to return a redirect to localhost
    mock_redirect = MagicMock()
    mock_redirect.is_redirect = True
    mock_redirect.is_permanent_redirect = False
    mock_redirect.headers = {'Location': 'http://localhost:5000'}

    # We only need to mock the first call
    mock_get.return_value = mock_redirect

    result = scraper.fetch_and_save("https://google.com")
    assert result is None
    # requests.get should have been called once for google.com
    assert mock_get.call_count == 1
    assert mock_get.call_args[0][0] == "https://google.com"
