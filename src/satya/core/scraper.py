import requests
import socket
import ipaddress
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
import markdownify
from . import storage
from .git_handler import GitHandler

class Scraper:
    def __init__(self, repo_path="."):
        self.repo_path = repo_path
        self.git_handler = GitHandler(repo_path)
        storage.ensure_satya_dirs()

    def is_safe_url(self, url):
        """Validates if a URL is safe to fetch (prevents SSRF)."""
        parsed = urlparse(url)
        if parsed.scheme not in ('http', 'https'):
            return False

        host = parsed.hostname
        if not host:
            return False

        try:
            # Resolve all IP addresses for the hostname
            for addr in socket.getaddrinfo(host, parsed.port or (80 if parsed.scheme == 'http' else 443)):
                ip = ipaddress.ip_address(addr[4][0])
                if not ip.is_global:
                    return False
            return True
        except Exception:
            return False

    def fetch_and_save(self, url, title=None):
        try:
            # SSRF Protection: Handle redirects manually and validate each URL
            current_url = url
            max_redirects = 5
            response = None

            for _ in range(max_redirects + 1):
                if not self.is_safe_url(current_url):
                    print(f"Blocked unsafe URL: {current_url}")
                    return None

                response = requests.get(current_url, timeout=10, allow_redirects=False)

                if response.is_redirect or response.is_permanent_redirect:
                    next_url = response.headers.get('Location')
                    if not next_url:
                        break
                    current_url = urljoin(current_url, next_url)
                else:
                    break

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
