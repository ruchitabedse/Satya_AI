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

    def _is_safe_url(self, url: str) -> bool:
        """
        Validate that the URL is safe to fetch (prevents SSRF).
        Checks:
        1. Scheme is http or https.
        2. Hostname resolves to global/public IP addresses only.
        """
        parsed = urlparse(url)
        if parsed.scheme not in ('http', 'https'):
            logger.warning(f"Blocked URL with unsafe scheme: {url}")
            return False

        hostname = parsed.hostname
        if not hostname:
            return False

        try:
            # Resolve hostname to all possible IP addresses
            addr_info = socket.getaddrinfo(hostname, None)
            for info in addr_info:
                ip_str = info[4][0]
                ip = ipaddress.ip_address(ip_str)
                if not ip.is_global:
                    logger.warning(f"Blocked URL resolving to non-global IP {ip_str}: {url}")
                    return False
            return True
        except Exception as e:
            logger.error(f"Error validating URL {url}: {e}")
            return False

    def fetch_and_save(self, url, title=None):
        try:
            current_url = url
            max_redirects = 5
            redirect_count = 0

            while redirect_count <= max_redirects:
                if not self._is_safe_url(current_url):
                    return None

                response = requests.get(current_url, timeout=10, allow_redirects=False)

                if 300 <= response.status_code < 400:
                    redirect_url = response.headers.get('Location')
                    if not redirect_url:
                        break

                    # Handle relative redirects robustly
                    current_url = urljoin(current_url, redirect_url)
                    redirect_count += 1
                    continue

                response.raise_for_status()
                break
            else:
                logger.warning(f"Too many redirects for URL: {url}")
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
