import requests
import socket
import ipaddress
from urllib.parse import urlparse, urljoin
from bs4 import BeautifulSoup
import markdownify
from . import storage
from .git_handler import GitHandler

class Scraper:
    def _validate_url(self, url):
        """
        Validates URL to prevent SSRF by checking:
        1. Scheme is http or https
        2. Hostname resolves to global (non-internal) IP addresses
        """
        parsed = urlparse(url)
        if parsed.scheme not in ('http', 'https'):
            return False, f"Insecure scheme: {parsed.scheme}"

        hostname = parsed.hostname
        if not hostname:
            return False, "Missing hostname"

        try:
            # Resolve hostname to all associated IPs
            addr_info = socket.getaddrinfo(hostname, None)
            for info in addr_info:
                ip_str = info[4][0]
                ip = ipaddress.ip_address(ip_str)
                if not ip.is_global:
                    return False, f"Non-global IP address detected: {ip_str}"
            return True, None
        except Exception as e:
            return False, f"URL validation error: {str(e)}"

    def __init__(self, repo_path="."):
        self.repo_path = repo_path
        self.git_handler = GitHandler(repo_path)
        storage.ensure_satya_dirs()

    def fetch_and_save(self, url, title=None):
        try:
            # Manual redirect handling to prevent SSRF via redirects
            current_url = url
            max_redirects = 5
            for _ in range(max_redirects):
                is_valid, error = self._validate_url(current_url)
                if not is_valid:
                    print(f"URL validation failed for {current_url}: {error}")
                    return None

                response = requests.get(current_url, timeout=10, allow_redirects=False)
                if response.is_redirect:
                    current_url = response.headers.get('location')
                    if not current_url:
                        break
                    # Handle relative redirects
                    if not urlparse(current_url).netloc:
                        current_url = urljoin(response.url, current_url)
                    continue

                response.raise_for_status()
                break
            else:
                print(f"Too many redirects for {url}")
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
