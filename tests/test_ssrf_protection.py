import pytest
from unittest.mock import MagicMock, patch
from satya.core.scraper import Scraper

@pytest.fixture
def scraper():
    return Scraper()

def test_is_safe_url_localhost(scraper):
    assert scraper._is_safe_url("http://localhost:8501") is False
    assert scraper._is_safe_url("http://127.0.0.1") is False

def test_is_safe_url_private_ip(scraper):
    assert scraper._is_safe_url("http://192.168.1.1") is False
    assert scraper._is_safe_url("http://10.0.0.1") is False
    assert scraper._is_safe_url("http://172.16.0.1") is False

def test_is_safe_url_public_ip(scraper):
    # 8.8.8.8 is a global public IP
    assert scraper._is_safe_url("http://8.8.8.8") is True

def test_is_safe_url_invalid_scheme(scraper):
    assert scraper._is_safe_url("file:///etc/passwd") is False
    assert scraper._is_safe_url("ftp://example.com") is False

@patch("satya.core.scraper.requests.get")
def test_fetch_and_save_blocks_unsafe(mock_get, scraper):
    result = scraper.fetch_and_save("http://localhost:8501")
    assert result is None
    mock_get.assert_not_called()

@patch("satya.core.scraper.requests.get")
@patch("satya.core.storage.save_markdown")
@patch("satya.core.git_handler.GitHandler.commit_and_push")
def test_fetch_and_save_allows_safe(mock_commit, mock_save, mock_get, scraper):
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.content = b"<html><title>Test</title><body>Hello</body></html>"
    mock_response.text = "<html><title>Test</title><body>Hello</body></html>"
    mock_get.return_value = mock_response

    mock_save.return_value = "test.md"
    mock_commit.return_value = True

    # 93.184.216.34 is example.com
    # Use a title so it doesn't try to parse it from the mock response
    result = scraper.fetch_and_save("http://93.184.216.34", title="Test Page")
    assert result == "Test_Page.md"
    mock_get.assert_called_once()
