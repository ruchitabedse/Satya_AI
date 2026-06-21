import requests
from bs4 import BeautifulSoup
import markdownify
import socket
import ipaddress
import urllib.parse
from . import storage
from .git_handler import GitHandler

class Scraper:
    def __init__(self, repo_path="."):
        self.repo_path = repo_path
        self.git_handler = GitHandler(repo_path)
        storage.ensure_satya_dirs()

    def _is_safe_url(self, url):
        """Validates that the URL is safe to fetch (SSRF protection)."""
        try:
            parsed = urllib.parse.urlparse(url)
            if parsed.scheme not in ('http', 'https'):
                return False

            hostname = parsed.hostname
            if not hostname:
                return False

            # Resolve all IP addresses for the hostname
            # socket.getaddrinfo returns a list of 5-tuples
            addr_info = socket.getaddrinfo(hostname, None)
            for info in addr_info:
                ip_str = info[4][0]
                ip_addr = ipaddress.ip_address(ip_str)
                if not ip_addr.is_global:
                    return False
            return True
        except Exception:
            return False

    def fetch_and_save(self, url, title=None):
        try:
            current_url = url
            max_redirects = 5
            response = None

            for _ in range(max_redirects):
                if not self._is_safe_url(current_url):
                    print(f"SSRF Protection: Blocked unsafe URL {current_url}")
                    return None

                # allow_redirects=False to manually validate each hop
                response = requests.get(current_url, timeout=10, allow_redirects=False)

                if 300 <= response.status_code < 400 and 'Location' in response.headers:
                    current_url = urllib.parse.urljoin(current_url, response.headers['Location'])
                    continue

                response.raise_for_status()
                break
            else:
                print(f"Error: Max redirects reached for {url}")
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
