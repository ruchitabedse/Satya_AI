import requests
from bs4 import BeautifulSoup
import markdownify
import socket
import ipaddress
import logging
from urllib.parse import urlparse
from . import storage
from .git_handler import GitHandler

logger = logging.getLogger(__name__)

class Scraper:
    def __init__(self, repo_path="."):
        self.repo_path = repo_path
        self.git_handler = GitHandler(repo_path)
        storage.ensure_satya_dirs()

    def _is_safe_url(self, url):
        """Validates that the URL and its resolved IPs (v4 & v6) are global/public."""
        try:
            parsed = urlparse(url)
            if parsed.scheme not in ('http', 'https'):
                logger.warning(f"Blocked SSRF: Invalid scheme '{parsed.scheme}'")
                return False
            if not parsed.hostname:
                return False

            # Resolve all IPs for the hostname to prevent IPv6 bypasses and catch DNS rebinding attempts
            for res in socket.getaddrinfo(parsed.hostname, parsed.port or (443 if parsed.scheme == 'https' else 80)):
                ip = res[4][0]
                if not ipaddress.ip_address(ip).is_global:
                    logger.warning(f"Blocked SSRF: Non-global IP {ip} for {parsed.hostname}")
                    return False
            return True
        except Exception as e:
            logger.error(f"URL validation error: {e}")
            return False

    def fetch_and_save(self, url, title=None):
        try:
            current_url = url
            max_redirects = 5
            response = None

            for _ in range(max_redirects):
                if not self._is_safe_url(current_url):
                    return None

                # Manual redirect handling to ensure each hop is validated
                response = requests.get(current_url, timeout=10, allow_redirects=False)

                if 300 <= response.status_code < 400:
                    location = response.headers.get('Location')
                    if not location: break
                    current_url = requests.compat.urljoin(current_url, location)
                else:
                    break
            else:
                logger.error(f"Too many redirects for {url}")
                return None

            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')
            if not title:
                title = soup.title.string.strip() if soup.title else "untitled_page"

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
