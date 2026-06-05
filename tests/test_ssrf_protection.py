import http.server
import socketserver
import threading
import os
import sys
import shutil

# Add src to sys.path
sys.path.insert(0, os.path.join(os.getcwd(), 'src'))

from satya.core.scraper import Scraper
from satya.core import storage

PORT = 8888

class Handler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"<html><head><title>Internal Page</title></head><body>Sensitive Internal Info</body></html>")
    def log_message(self, format, *args):
        return

def run_test():
    # Setup
    if os.path.exists("satya_data"):
        shutil.rmtree("satya_data")
    storage.ensure_satya_dirs()

    httpd = socketserver.TCPServer(("127.0.0.1", PORT), Handler)
    thread = threading.Thread(target=httpd.serve_forever)
    thread.daemon = True
    thread.start()

    scraper = Scraper()
    url = f"http://127.0.0.1:{PORT}/"

    filename = scraper.fetch_and_save(url)

    # Shutdown server
    httpd.shutdown()
    httpd.server_close()

    if filename:
        return False # Vulnerable
    else:
        return True # Protected

if __name__ == "__main__":
    protected = run_test()
    if protected:
        print("SSRF Protection Verified")
        sys.exit(0)
    else:
        print("SSRF Protection Failed")
        sys.exit(1)
