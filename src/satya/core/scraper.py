import requests
import socket
import ipaddress
from urllib.parse import urlparse, urljoin
from bs4 import BeautifulSoup
import markdownify
from . import storage
from .git_handler import GitHandler

def validate_url(url):
    """
    Validates that a URL is safe to fetch (SSRF protection).
    - Checks scheme (only http/https)
    - Resolves hostname and ensures all IPs are global (public)
    """
    parsed = urlparse(url)
    if parsed.scheme not in ('http', 'https'):
        raise ValueError(f"Invalid scheme: {parsed.scheme}")

    hostname = parsed.hostname
    if not hostname:
        raise ValueError("No hostname in URL")

    try:
        # Resolve hostname to all associated IP addresses
        addr_info = socket.getaddrinfo(hostname, None)
        for res in addr_info:
            ip_str = res[4][0]
            ip = ipaddress.ip_address(ip_str)
            if not ip.is_global:
                raise ValueError(f"Access to non-public IP is blocked: {ip_str}")
    except socket.gaierror:
        # Fallback for hostnames that don't resolve easily in some environments
        # but if we can't resolve it, we can't guarantee its safety.
        raise ValueError(f"Could not resolve hostname: {hostname}")

    return True

class Scraper:
    def __init__(self, repo_path="."):
        self.repo_path = repo_path
        self.git_handler = GitHandler(repo_path)
        storage.ensure_satya_dirs()

    def fetch_and_save(self, url, title=None):
        current_url = url
        max_redirects = 5
        try:
            # Manual redirect handling to validate each hop
            for _ in range(max_redirects):
                validate_url(current_url)
                response = requests.get(current_url, timeout=10, allow_redirects=False)

                if response.is_redirect:
                    next_url = response.headers.get('Location')
                    if not next_url:
                        break
                    # Handle relative redirects
                    current_url = urljoin(current_url, next_url)
                else:
                    break
            else:
                raise ValueError("Too many redirects")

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
