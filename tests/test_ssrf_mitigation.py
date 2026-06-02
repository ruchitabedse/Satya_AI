import sys
import os
sys.path.insert(0, os.path.join(os.getcwd(), 'src'))

from satya.core.scraper import _is_safe_url, Scraper

def test_ssrf_mitigation():
    print("Testing SSRF Mitigation...")

    # Test cases: (URL, Expected result)
    test_cases = [
        ("http://127.0.0.1", False),
        ("http://localhost", False),
        ("http://169.254.169.254", False),  # AWS Metadata
        ("http://192.168.1.1", False),
        ("http://10.0.0.1", False),
        ("https://google.com", True),
        ("https://github.com", True),
    ]

    for url, expected in test_cases:
        result = _is_safe_url(url)
        print(f"URL: {url:25} Expected: {expected!s:6} Result: {result!s:6}")
        assert result == expected, f"SSRF Mitigation failed for {url}"

    print("\nTesting Scraper.fetch_and_save with internal IP...")
    scraper = Scraper()
    # This should be blocked before making any request
    result = scraper.fetch_and_save("http://127.0.0.1/admin")
    assert result is None, "Scraper should have blocked internal IP"
    print("Scraper correctly blocked internal IP.")

if __name__ == "__main__":
    try:
        test_ssrf_mitigation()
        print("\nAll SSRF mitigation tests passed!")
    except AssertionError as e:
        print(f"\nTest FAILED: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\nAn error occurred: {e}")
        sys.exit(1)
