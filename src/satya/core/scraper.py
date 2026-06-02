import requests
import socket
import ipaddress
from urllib.parse import urlparse, urljoin
from bs4 import BeautifulSoup
import markdownify
from . import storage
from .git_handler import GitHandler

def _is_safe_url(url):
    """
    Validates if a URL is safe to scrape.
    Ensures the URL resolves to a global IP and not a private/internal address.
    """
    try:
        parsed = urlparse(url)
        if parsed.scheme not in ('http', 'https'):
            return False

        hostname = parsed.hostname
        if not hostname:
            return False

        # Resolve hostname to IP addresses
        # Using socket.getaddrinfo is more robust than socket.gethostbyname
        addr_info = socket.getaddrinfo(hostname, parsed.port or (80 if parsed.scheme == 'http' else 443))

        for info in addr_info:
            ip_str = info[4][0]
            ip = ipaddress.ip_address(ip_str)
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
            # SSRF Protection: Initial URL check
            if not _is_safe_url(url):
                print(f"Blocked unsafe URL: {url}")
                return None

            session = requests.Session()
            current_url = url
            response = None

            # Manual redirect handling with safety checks
            for _ in range(5):
                response = session.get(current_url, timeout=10, allow_redirects=False)

                if response.is_redirect or response.is_permanent_redirect:
                    next_url = response.headers.get('Location')
                    if not next_url:
                        break

                    # Resolve relative URLs
                    current_url = urljoin(current_url, next_url)

                    # SSRF Protection: Check each redirect target
                    if not _is_safe_url(current_url):
                        print(f"Blocked unsafe redirect URL: {current_url}")
                        return None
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
