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

    def _is_safe_url(self, url):
        """
        Validate that the URL is safe and doesn't point to local/private network.
        """
        try:
            parsed = urlparse(url)
            if parsed.scheme not in ('http', 'https'):
                return False

            host = parsed.hostname
            if not host:
                return False

            # Resolve the host to IP addresses
            # We use getaddrinfo to get all possible IPs (IPv4 and IPv6)
            addr_info = socket.getaddrinfo(host, parsed.port or (80 if parsed.scheme == 'http' else 443))

            for family, _, _, _, sockaddr in addr_info:
                ip_str = sockaddr[0]
                # Handle IPv6 addresses that might have a scope ID
                if '%' in ip_str:
                    ip_str = ip_str.split('%')[0]

                ip = ipaddress.ip_address(ip_str)

                # Block non-global addresses (private, loopback, link-local, etc.)
                if not ip.is_global:
                    return False

            return True
        except Exception:
            return False

    def fetch_and_save(self, url, title=None):
        try:
            current_url = url
            max_redirects = 5
            session = requests.Session()

            response = None
            for _ in range(max_redirects):
                if not self._is_safe_url(current_url):
                    print(f"Blocked unsafe URL: {current_url}")
                    return None

                # We must disable automatic redirects to validate each step
                response = session.get(current_url, timeout=10, allow_redirects=False)

                if 300 <= response.status_code < 400:
                    location = response.headers.get('Location')
                    if not location:
                        break
                    current_url = urljoin(current_url, location)
                else:
                    response.raise_for_status()
                    break
            else:
                if response and 300 <= response.status_code < 400:
                    print(f"Too many redirects for {url}")
                    return None

            if not response:
                return None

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
