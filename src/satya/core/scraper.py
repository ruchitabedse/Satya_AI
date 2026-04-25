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

    def is_safe_url(self, url):
        """
        Validates that the URL does not resolve to a local or private IP address.
        """
        try:
            parsed = urlparse(url)
            if parsed.scheme not in ('http', 'https'):
                logger.warning(f"Blocked unsafe scheme: {parsed.scheme}")
                return False

            host = parsed.hostname
            if not host:
                return False

            # Resolve host to IP
            ip_info = socket.getaddrinfo(host, parsed.port or (80 if parsed.scheme == 'http' else 443))
            for family, _, _, _, sockaddr in ip_info:
                ip_str = sockaddr[0]
                ip = ipaddress.ip_address(ip_str)
                if not ip.is_global:
                    logger.warning(f"Blocked unsafe IP: {ip_str} for host {host}")
                    return False
            return True
        except Exception as e:
            logger.error(f"Error validating URL {url}: {e}")
            return False

    def fetch_and_save(self, url, title=None):
        try:
            current_url = url
            # Manual redirect handling to validate each hop
            for _ in range(5): # Max 5 hops
                if not self.is_safe_url(current_url):
                    return None

                response = requests.get(current_url, timeout=10, allow_redirects=False)

                if 300 <= response.status_code < 400:
                    location = response.headers.get('Location')
                    if not location:
                        break
                    current_url = urljoin(current_url, location)
                else:
                    break
            else:
                logger.warning(f"Too many redirects for URL: {url}")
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
