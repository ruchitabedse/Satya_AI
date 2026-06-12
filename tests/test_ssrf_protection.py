import sys
import os
import requests
import socket
import ipaddress
from urllib.parse import urlparse

sys.path.insert(0, os.path.join(os.getcwd(), "src"))
from satya.core.scraper import Scraper

def test_ssrf_protection():
    scraper = Scraper()

    # List of URLs to test
    test_urls = [
        ("http://127.0.0.1:5000", False),
        ("http://localhost:5000", False),
        ("http://169.254.169.254/latest/meta-data/", False),
        ("https://www.google.com", True),
    ]

    print("Testing SSRF Protection:")
    for url, expected_safe in test_urls:
        is_safe = scraper._is_safe_url(url)
        status = "PASS" if is_safe == expected_safe else "FAIL"
        print(f"  {url} -> Safe: {is_safe} (Expected: {expected_safe}) - {status}")

        if not is_safe:
            result = scraper.fetch_and_save(url)
            if result is None:
                print(f"    Correctly blocked in fetch_and_save: {url}")
            else:
                print(f"    ERROR: fetch_and_save should have blocked: {url}")
        elif expected_safe:
            # We don't want to actually scrape google in a test if we can avoid it,
            # but let's just check the _is_safe_url logic
            pass

if __name__ == "__main__":
    test_ssrf_protection()
