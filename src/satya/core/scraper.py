import requests
import socket
import ipaddress
from urllib.parse import urlparse, urljoin
from bs4 import BeautifulSoup
import markdownify
from . import storage
from .git_handler import GitHandler

class Scraper:
    def __init__(self, repo_path="."):
        self.repo_path = repo_path
        self.git_handler = GitHandler(repo_path)
        storage.ensure_satya_dirs()
        self.session = requests.Session()

    def _is_safe_url(self, url):
        """Check if URL resolves to a global/public IP address to prevent SSRF."""
        try:
            parsed = urlparse(url)
            if parsed.scheme not in ('http', 'https'):
                return False

            hostname = parsed.hostname
            if not hostname:
                return False

            # Resolve all IPs (IPv4 and IPv6) for the hostname
            # We use port 80/443 as defaults for the check if not specified
            port = parsed.port or (443 if parsed.scheme == 'https' else 80)
            addr_info = socket.getaddrinfo(hostname, port)

            for info in addr_info:
                ip_str = info[4][0]
                ip = ipaddress.ip_address(ip_str)
                if not ip.is_global:
                    return False
            return True
        except Exception:
            return False

    def fetch_and_save(self, url, title=None):
        try:
            current_url = url
            response = None

            # Manual redirect handling (up to 5 hops) to ensure each hop is validated
            for _ in range(5):
                if not self._is_safe_url(current_url):
                    print(f"SSRF Protection: Blocked access to non-global URL: {current_url}")
                    return None

                resp = self.session.get(current_url, timeout=10, allow_redirects=False)

                if 300 <= resp.status_code < 400:
                    location = resp.headers.get('Location')
                    if not location:
                        response = resp
                        break
                    current_url = urljoin(current_url, location)
                else:
                    response = resp
                    break
            else:
                print(f"Error: Too many redirects for {url}")
                return None

            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'html.parser')
            if not title:
                if soup.title:
                    title = soup.title.string.strip()
                else:
                    title = "untitled_page"

            safe_title = "".join([c for c in title if c.isalnum() or c in (' ', '-', '_')]).strip().replace(' ', '_')
            filename = f"{safe_title}.md"

            markdown_content = markdownify.markdownify(response.text, heading_style="ATX")

            full_content = f"# {title}\n\nSource: {url}\n\n---\n\n{markdown_content}"

            saved_path = storage.save_markdown(filename, full_content)

            if saved_path:
                self.git_handler.commit_and_push([saved_path], f"Added Truth Source: {title}")
                return filename
            return None

        except Exception as e:
            print(f"Error scraping {url}: {e}")
            return None

    def list_sources(self):
        return storage.list_truth_files()
