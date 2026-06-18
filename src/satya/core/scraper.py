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
        """Security: Validates that the URL is public and not a local/private IP (SSRF protection)."""
        try:
            parsed = urlparse(url)
            if parsed.scheme not in ('http', 'https'):
                return False
            host = parsed.hostname
            if not host:
                return False
            # Resolve all IP addresses for the hostname
            addr_info = socket.getaddrinfo(host, parsed.port or (80 if parsed.scheme == 'http' else 443))
            for family, _, _, _, sockaddr in addr_info:
                ip_addr = ipaddress.ip_address(sockaddr[0])
                if not ip_addr.is_global:
                    return False
            return True
        except Exception:
            return False

    def fetch_and_save(self, url, title=None):
        try:
            # SSRF Protection: Validate initial URL and handle redirects manually
            current_url = url
            session = requests.Session()
            session.max_redirects = 0

            for _ in range(6): # Max 5 redirects
                if not self._is_safe_url(current_url):
                    logger.warning(f"Blocked unsafe URL: {current_url}")
                    return None
                response = session.get(current_url, timeout=10, allow_redirects=False)
                if response.is_redirect:
                    current_url = urljoin(current_url, response.headers.get('Location', ''))
                else:
                    response.raise_for_status()
                    break
            else:
                logger.error(f"Too many redirects for {url}")
                return None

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
