import requests
from bs4 import BeautifulSoup
import markdownify
import socket
import ipaddress
import logging
from urllib.parse import urlparse, urljoin
from . import storage
from .git_handler import GitHandler

logger = logging.getLogger(__name__)

class Scraper:
    def __init__(self, repo_path="."):
        self.repo_path = repo_path
        self.git_handler = GitHandler(repo_path)
        storage.ensure_satya_dirs()

    def _is_safe_url(self, url):
        """Validates that the URL is safe to fetch (prevents SSRF)."""
        try:
            parsed = urlparse(url)
            if parsed.scheme not in ('http', 'https'):
                logger.warning(f"Blocked request to invalid scheme: {parsed.scheme}")
                return False

            hostname = parsed.hostname
            if not hostname:
                return False

            # Resolve all IP addresses for the hostname
            addr_info = socket.getaddrinfo(hostname, parsed.port or (80 if parsed.scheme == 'http' else 443))
            for family, _, _, _, sockaddr in addr_info:
                ip_str = sockaddr[0]
                ip = ipaddress.ip_address(ip_str)

                # Check if the IP is global (not private, loopback, link-local, etc.)
                if not ip.is_global:
                    logger.warning(f"Blocked SSRF attempt to non-global IP: {ip_str} for hostname: {hostname}")
                    return False

            return True
        except Exception as e:
            logger.error(f"Error validating URL {url}: {e}")
            return False

    def fetch_and_save(self, url, title=None):
        max_redirects = 5
        current_url = url

        try:
            for _ in range(max_redirects + 1):
                if not self._is_safe_url(current_url):
                    return None

                response = requests.get(current_url, timeout=10, allow_redirects=False)

                if response.is_redirect:
                    next_url = response.headers.get('Location')
                    if not next_url:
                        break

                    # Use urljoin to handle relative and absolute redirects correctly
                    current_url = urljoin(current_url, next_url)
                    continue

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

            logger.warning(f"Too many redirects or no location header for {url}")
            return None

        except Exception as e:
            logger.error(f"Error scraping {url}: {e}")
            return None

    def list_sources(self):
        return storage.list_truth_files()
