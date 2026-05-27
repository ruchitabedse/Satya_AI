import requests
import socket
import ipaddress
import logging
from urllib.parse import urlparse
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
        """Validate URL to prevent SSRF by checking for public IP addresses."""
        try:
            parsed = urlparse(url)
            if parsed.scheme not in ('http', 'https'):
                return False

            hostname = parsed.hostname
            if not hostname:
                return False

            # Check if hostname is an IP address
            try:
                ip = ipaddress.ip_address(hostname)
            except ValueError:
                # If not an IP, resolve it
                ip = ipaddress.ip_address(socket.gethostbyname(hostname))

            return not (ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_multicast or ip.is_reserved)
        except Exception as e:
            logger.warning(f"Error validating URL {url}: {e}")
            return False

    def fetch_and_save(self, url, title=None):
        try:
            # SSRF Mitigation: Validate initial URL and handle redirects manually
            if not self._is_safe_url(url):
                logger.warning(f"Blocked SSRF attempt to unsafe URL: {url}")
                return None

            # We use a session and manual redirect handling to ensure every hop is validated
            session = requests.Session()
            response = session.get(url, timeout=10, allow_redirects=False)

            # Follow redirects manually up to 5 hops
            hops = 0
            while response.is_redirect and hops < 5:
                next_url = response.headers.get('Location')
                if not next_url:
                    break
                # Handle relative URLs
                if not urlparse(next_url).netloc:
                    next_url = requests.compat.urljoin(response.url, next_url)

                if not self._is_safe_url(next_url):
                    logger.warning(f"Blocked SSRF attempt to unsafe redirect URL: {next_url}")
                    return None

                response = session.get(next_url, timeout=10, allow_redirects=False)
                hops += 1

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
            logger.error(f"Error scraping {url}: {e}")
            return None

    def list_sources(self):
        return storage.list_truth_files()
