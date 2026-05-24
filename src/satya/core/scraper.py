import requests
import socket
import ipaddress
import logging
from urllib.parse import urlparse, urljoin
from bs4 import BeautifulSoup
import markdownify
from . import storage
from .git_handler import GitHandler

logger = logging.getLogger(__name__)

class Scraper:
    def __init__(self, repo_path="."):
        self.repo_path = repo_path
        self.git_handler = GitHandler(repo_path)
        storage.ensure_satya_dirs()

    def _is_safe_url(self, url):
        try:
            parsed = urlparse(url)
            if parsed.scheme not in ('http', 'https'):
                return False
            hostname = parsed.hostname
            if not hostname:
                return False
            # Resolve all IPs for the hostname to prevent bypasses
            for info in socket.getaddrinfo(hostname, parsed.port or (80 if parsed.scheme == 'http' else 443)):
                ip = ipaddress.ip_address(info[4][0])
                if not ip.is_global:
                    logger.warning(f"Blocked SSRF attempt to non-global IP: {ip}")
                    return False
            return True
        except Exception:
            return False

    def fetch_and_save(self, url, title=None):
        try:
            current_url = url
            response = None
            for _ in range(5): # Max 5 redirects
                if not self._is_safe_url(current_url):
                    return None
                response = requests.get(current_url, timeout=10, allow_redirects=False)
                if response.is_redirect:
                    current_url = urljoin(current_url, response.headers.get('Location', ''))
                else:
                    break

            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')
            title = title or (soup.title.string.strip() if soup.title else "untitled_page")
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
