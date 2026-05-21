import requests
from bs4 import BeautifulSoup
import markdownify
import logging
import socket
import ipaddress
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
        """Validates that a URL uses http/https and resolves to a global IP."""
        parsed = urlparse(url)
        if parsed.scheme not in ('http', 'https'):
            logger.warning(f"Blocked SSRF attempt: Invalid scheme {parsed.scheme} in {url}")
            return False

        hostname = parsed.hostname
        if not hostname:
            return False

        try:
            # Resolve all IP addresses for the hostname to prevent bypasses
            addr_info = socket.getaddrinfo(hostname, None)
            for item in addr_info:
                ip_str = item[4][0]
                ip = ipaddress.ip_address(ip_str)
                if not ip.is_global:
                    logger.warning(f"Blocked SSRF attempt: Local/Private IP {ip_str} for {url}")
                    return False
            return True
        except Exception as e:
            logger.error(f"Error validating URL {url}: {e}")
            return False

    def fetch_and_save(self, url, title=None):
        try:
            current_url = url
            session = requests.Session()
            max_redirects = 5
            redirect_count = 0

            while redirect_count <= max_redirects:
                if not self._is_safe_url(current_url):
                    return None

                # Perform the request without automatic redirects to allow validation of each hop
                response = session.get(current_url, timeout=10, allow_redirects=False)

                if response.is_redirect:
                    redirect_count += 1
                    location = response.headers.get('Location')
                    if not location:
                        break
                    current_url = urljoin(current_url, location)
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

            logger.error(f"Too many redirects for {url}")
            return None

        except Exception as e:
            logger.error(f"Error scraping {url}: {e}")
            return None

    def list_sources(self):
        return storage.list_truth_files()
