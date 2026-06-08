import requests
import socket
import ipaddress
from urllib.parse import urlparse, urljoin
from bs4 import BeautifulSoup
import markdownify
from . import storage
from .git_handler import GitHandler

def is_safe_url(url):
    """
    Checks if a URL is safe from SSRF by validating that it resolves to a global IP.
    """
    parsed = urlparse(url)
    if parsed.scheme not in ('http', 'https'):
        return False

    host = parsed.hostname
    if not host:
        return False

    try:
        # Resolve hostname to IP addresses
        addr_info = socket.getaddrinfo(host, parsed.port or (80 if parsed.scheme == 'http' else 443))
        for info in addr_info:
            ip_str = info[4][0]
            ip = ipaddress.ip_address(ip_str)
            # Block private, loopback, and reserved IP ranges
            if not ip.is_global:
                return False
        return True
    except Exception:
        return False

class Scraper:
    def __init__(self, repo_path="."):
        self.repo_path = repo_path
        self.git_handler = GitHandler(repo_path)
        storage.ensure_satya_dirs()

    def fetch_and_save(self, url, title=None):
        try:
            # SSRF Protection: Handle redirects manually to validate every hop
            current_url = url
            response = None
            max_redirects = 5

            for _ in range(max_redirects + 1):
                if not is_safe_url(current_url):
                    print(f"Blocked unsafe URL: {current_url}")
                    return None

                response = requests.get(current_url, timeout=10, allow_redirects=False)

                if response.is_redirect:
                    next_url = response.headers.get('Location')
                    if not next_url:
                        break
                    current_url = urljoin(current_url, next_url)
                else:
                    break

            if not response:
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
