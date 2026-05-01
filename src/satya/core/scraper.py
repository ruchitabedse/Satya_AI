import requests
import socket
import ipaddress
import urllib.parse
import logging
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
            parsed_url = urllib.parse.urlparse(url)
            if parsed_url.scheme not in ('http', 'https'):
                return False

            hostname = parsed_url.hostname
            if not hostname:
                return False

            # Resolve all IPs for the hostname to prevent DNS rebinding and access to internal IPs
            try:
                addr_info = socket.getaddrinfo(hostname, None)
            except socket.gaierror:
                return False

            for info in addr_info:
                ip_str = info[4][0]
                ip = ipaddress.ip_address(ip_str)
                # Only allow global/public IP addresses
                if not ip.is_global:
                    return False
            return True
        except Exception:
            return False

    def fetch_and_save(self, url, title=None):
        try:
            current_url = url
            hop_count = 0
            max_hops = 5

            # Manual redirect handling with safety checks at each hop
            while hop_count < max_hops:
                if not self._is_safe_url(current_url):
                    logger.warning(f"Blocked unsafe URL: {current_url}")
                    return None

                response = requests.get(current_url, timeout=10, allow_redirects=False)

                if 300 <= response.status_code < 400:
                    hop_count += 1
                    location = response.headers.get('Location')
                    if not location:
                        break
                    # Handle both relative and absolute redirects
                    current_url = urllib.parse.urljoin(current_url, location)
                else:
                    response.raise_for_status()
                    break
            else:
                logger.warning(f"Too many redirects for {url}")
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
