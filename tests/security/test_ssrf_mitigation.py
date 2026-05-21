import pytest
import threading
import http.server
import socketserver
import time
from satya.core.scraper import Scraper

PORT = 8998

class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

def run_server():
    with socketserver.TCPServer(("", PORT), QuietHandler) as httpd:
        httpd.serve_forever()

@pytest.fixture(scope="module", autouse=True)
def local_server():
    server_thread = threading.Thread(target=run_server, daemon=True)
    server_thread.start()
    time.sleep(0.5)
    yield
    # No easy way to stop TCPServer without more boilerplate,
    # but daemon thread will exit with the process.

def test_ssrf_blocked_for_localhost():
    scraper = Scraper()
    url = f"http://127.0.0.1:{PORT}/README.md"
    result = scraper.fetch_and_save(url, title="SSRF Test")
    assert result is None

def test_ssrf_blocked_for_invalid_scheme():
    scraper = Scraper()
    url = "file:///etc/passwd"
    result = scraper.fetch_and_save(url, title="SSRF Test")
    assert result is None

def test_ssrf_blocked_for_private_ip():
    scraper = Scraper()
    # Testing a private IP range that won't resolve but should be caught by ip_address(ip_str).is_global
    # Use a direct IP to trigger the check
    url = "http://192.168.1.1/index.html"
    result = scraper.fetch_and_save(url, title="SSRF Test")
    assert result is None
