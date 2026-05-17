import requests
from bs4 import BeautifulSoup
import markdownify
from . import storage
from .git_handler import GitHandler
import socket
import ipaddress
from urllib.parse import urlparse, urljoin
import logging

logger = logging.getLogger(__name__)

class Scraper:
    def __init__(self, repo_path="."):
        self.repo_path = repo_path
        self.git_handler = GitHandler(repo_path)
        storage.ensure_satya_dirs()

    def _is_safe_url(self, url):
        """
        Validates that the URL uses an allowed scheme and resolves to a global IP address.
        This prevents SSRF attacks against internal network resources.
        """
        try:
            parsed = urlparse(url)
            if parsed.scheme not in ('http', 'https'):
                return False

            host = parsed.hostname
            if not host:
                return False

            # Resolve all IP addresses for the host to prevent DNS rebinding or redirection to local IPs
            addr_info = socket.getaddrinfo(host, None)
            for info in addr_info:
                ip_str = info[4][0]
                ip = ipaddress.ip_address(ip_str)
                if not ip.is_global:
                    logger.warning(f"🛡️ Sentinel: Blocked SSRF attempt to non-global IP: {ip_str} for host: {host}")
                    return False
            return True
        except Exception as e:
            logger.error(f"Error validating URL {url}: {e}")
            return False

    def fetch_and_save(self, url, title=None):
        current_url = url
        max_redirects = 5
        redirect_count = 0

        try:
            session = requests.Session()
            response = None

            while redirect_count <= max_redirects:
                if not self._is_safe_url(current_url):
                    return None

                # Disable automatic redirects to validate each hop
                response = session.get(current_url, timeout=10, allow_redirects=False)

                # Check for redirection (301, 302, 303, 307, 308)
                if response.status_code in (301, 302, 303, 307, 308) and 'Location' in response.headers:
                    current_url = urljoin(current_url, response.headers['Location'])
                    redirect_count += 1
                    continue

                response.raise_for_status()
                break
            else:
                logger.error(f"Too many redirects for URL: {url}")
                return None

            if not response:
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
