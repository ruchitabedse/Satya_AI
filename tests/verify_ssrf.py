import sys
import os

sys.path.insert(0, os.path.join(os.getcwd(), "src"))

from satya.core.scraper import is_safe_url, Scraper

def test_ssrf_protection():
    test_cases = [
        ("http://127.0.0.1", False),
        ("http://localhost", False),
        ("http://169.254.169.254", False),
        ("http://192.168.1.1", False),
        ("http://10.0.0.1", False),
        ("https://google.com", True),
        ("http://google.com", True),
        ("ftp://google.com", False),
    ]

    for url, expected in test_cases:
        result = is_safe_url(url)
        print(f"URL: {url}, Expected: {expected}, Result: {result}")
        assert result == expected, f"Failed for {url}"

    print("is_safe_url tests passed!")

    scraper = Scraper()
    # Mocking requests.get to avoid actual network calls for the success cases if needed,
    # but here we mainly want to see it block the unsafe ones before calling requests.

    result = scraper.fetch_and_save("http://127.0.0.1")
    assert result is None, "Should have blocked 127.0.0.1"
    print("Scraper blocked 127.0.0.1 as expected.")

if __name__ == "__main__":
    try:
        test_ssrf_protection()
        print("All SSRF verification tests passed!")
    except Exception as e:
        print(f"Tests failed: {e}")
        sys.exit(1)
