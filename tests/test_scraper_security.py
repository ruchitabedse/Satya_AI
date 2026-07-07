import pytest
from unittest.mock import MagicMock, patch
from src.satya.core.scraper import is_safe_url, Scraper

def test_is_safe_url_valid():
    assert is_safe_url("https://www.google.com") is True
    assert is_safe_url("http://example.com") is True

def test_is_safe_url_invalid_scheme():
    assert is_safe_url("ftp://example.com") is False
    assert is_safe_url("file:///etc/passwd") is False
    assert is_safe_url("gopher://example.com") is False

def test_is_safe_url_private_ips():
    assert is_safe_url("http://127.0.0.1") is False
    assert is_safe_url("http://localhost") is False
    assert is_safe_url("http://192.168.1.1") is False
    assert is_safe_url("http://10.0.0.1") is False
    assert is_safe_url("http://172.16.0.1") is False
    assert is_safe_url("http://169.254.169.254") is False

def test_scraper_blocks_unsafe_url(tmp_path):
    scraper = Scraper(repo_path=str(tmp_path))
    result = scraper.fetch_and_save("http://127.0.0.1/admin")
    assert result is None

def test_scraper_blocks_redirects(tmp_path):
    scraper = Scraper(repo_path=str(tmp_path))

    with patch('src.satya.core.scraper.requests.get') as mock_get:
        # Mock a 302 response
        mock_response = MagicMock()
        mock_response.status_code = 302
        mock_get.return_value = mock_response

        result = scraper.fetch_and_save("http://example.com/redirect")

        # Verify it was called with allow_redirects=False
        mock_get.assert_called_with("http://example.com/redirect", timeout=10, allow_redirects=False)
        assert result is None
