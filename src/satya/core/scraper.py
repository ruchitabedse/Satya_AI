import requests
from bs4 import BeautifulSoup
import markdownify
from . import storage
from .git_handler import GitHandler
import ipaddress
import socket
import logging
from urllib.parse import urlparse

logger = logging.getLogger(__name__)

def is_safe_url(url):
    """
    Validates that a URL is safe to fetch, preventing SSRF.
    Checks for:
    - Valid schemes (http, https)
    - Non-private/internal IP addresses (loopback, private, link-local)
    """
    try:
        parsed = urlparse(url)
        if parsed.scheme not in ('http', 'https'):
            return False

        hostname = parsed.hostname
        if not hostname:
            return False

        # Resolve IP addresses for the hostname
        # We check all returned addresses to be safe
        addr_info = socket.getaddrinfo(hostname, None)
        for item in addr_info:
            ip = item[4][0]
            ip_obj = ipaddress.ip_address(ip)
            if ip_obj.is_private or ip_obj.is_loopback or ip_obj.is_link_local:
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
            # Security Fix: Prevent SSRF by validating the URL before fetching
            if not is_safe_url(url):
                logger.warning(f"Security Warning: Blocked potentially unsafe URL: {url}")
                return None

            # Security Fix: Disable automatic redirects to prevent redirect-based SSRF bypass.
            # In a production environment, we should ideally validate each hop in a custom redirect handler.
            response = requests.get(url, timeout=10, allow_redirects=False)

            # We only accept 200 OK responses to avoid processing redirect pages or errors.
            if response.status_code != 200:
                logger.info(f"Scraper: Received non-200 status code: {response.status_code}")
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
            logger.error(f"Error scraping {url}: {e}")
            return None

    def list_sources(self):
        return storage.list_truth_files()
