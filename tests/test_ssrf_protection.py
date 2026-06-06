import pytest
from src.satya.core.scraper import Scraper

def test_ssrf_protection():
    scraper = Scraper()

    # Test cases: URL and whether it should be blocked (None returned)
    # Note: We don't actually need a running server for the block cases
    # because they are blocked before any request is made.
    test_cases = [
        ("http://localhost:5000", True),
        ("http://127.0.0.1:5000", True),
        ("http://192.168.1.1", True),
        ("http://10.0.0.1", True),
        ("http://169.254.169.254", True),
    ]

    for url, should_block in test_cases:
        result = scraper.fetch_and_save(url)
        assert result is None, f"URL {url} should have been blocked"

def test_safe_url_validation():
    from src.satya.core.scraper import is_safe_url

    assert is_safe_url("https://google.com") is True
    assert is_safe_url("http://127.0.0.1") is False
    assert is_safe_url("http://localhost") is False
    assert is_safe_url("http://192.168.1.1") is False
    assert is_safe_url("http://10.0.0.1") is False
    assert is_safe_url("http://169.254.169.254") is False
    assert is_safe_url("ftp://google.com") is False # Unsupported scheme
