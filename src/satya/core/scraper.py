import requests
from bs4 import BeautifulSoup
import markdownify
from . import storage
from .git_handler import GitHandler
import socket
import ipaddress
import logging
from urllib.parse import urlparse, urljoin

logger = logging.getLogger(__name__)

class Scraper:
    def __init__(self, repo_path="."):
        self.repo_path = repo_path
        self.git_handler = GitHandler(repo_path)
        storage.ensure_satya_dirs()

    def _is_safe_url(self, url):
        """Check if a URL is safe to scrape by verifying its scheme and IP address."""
        parsed = urlparse(url)
        if parsed.scheme not in ('http', 'https'):
            logger.warning(f"Blocked request with invalid scheme: {parsed.scheme}")
            return False

        hostname = parsed.hostname
        if not hostname:
            return False

        try:
            # Resolve all associated IP addresses for the hostname
            addr_info = socket.getaddrinfo(hostname, None)
            for addr in addr_info:
                ip_str = addr[4][0]
                ip = ipaddress.ip_address(ip_str)
                if not ip.is_global:
                    logger.warning(f"Blocked request to non-global IP: {ip_str} ({hostname})")
                    return False
            return True
        except socket.gaierror:
            logger.error(f"Could not resolve hostname: {hostname}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error validating URL {url}: {e}")
            return False

    def fetch_and_save(self, url, title=None):
        try:
            current_url = url
            # Manually handle redirects to ensure every hop is validated
            for _ in range(5): # Max 5 redirects
                if not self._is_safe_url(current_url):
                    return None

                response = requests.get(current_url, timeout=10, allow_redirects=False)
                if response.is_redirect:
                    next_url = response.headers.get('location')
                    if not next_url:
                        break
                    current_url = urljoin(current_url, next_url)
                    continue

                response.raise_for_status()
                break
            else:
                logger.error(f"Too many redirects for URL: {url}")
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
