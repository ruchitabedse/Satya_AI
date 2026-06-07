import pytest
from satya.core.scraper import Scraper

def test_is_safe_url():
    scraper = Scraper()

    # Safe URLs
    assert scraper.is_safe_url("https://www.google.com") is True
    assert scraper.is_safe_url("http://example.com") is True

    # Unsafe URLs (Scheme)
    assert scraper.is_safe_url("ftp://example.com") is False
    assert scraper.is_safe_url("file:///etc/passwd") is False

    # Unsafe URLs (Localhost / Private IP)
    assert scraper.is_safe_url("http://localhost") is False
    assert scraper.is_safe_url("http://127.0.0.1") is False
    assert scraper.is_safe_url("http://192.168.1.1") is False
    assert scraper.is_safe_url("http://10.0.0.1") is False
    assert scraper.is_safe_url("http://169.254.169.254") is False

def test_fetch_and_save_blocks_ssrf(monkeypatch):
    scraper = Scraper()

    # Try to scrape an unsafe URL
    result = scraper.fetch_and_save("http://127.0.0.1:8501")
    assert result is None
