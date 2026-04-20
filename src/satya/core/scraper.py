import requests
import socket
import logging
import ipaddress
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
        """Validate URL to prevent SSRF by checking scheme and IP address."""
        parsed = urlparse(url)
        if parsed.scheme not in ('http', 'https'):
            return False

        hostname = parsed.hostname
        if not hostname:
            return False

        try:
            # Resolve the hostname to an IP address
            addr_info = socket.getaddrinfo(hostname, parsed.port or (80 if parsed.scheme == 'http' else 443))
            for res in addr_info:
                ip_addr = res[4][0]
                if self._is_private_ip(ip_addr):
                    return False
            return True
        except socket.gaierror:
            return False

    def _is_private_ip(self, ip):
        """Check if an IP address is private, loopback, or reserved."""
        try:
            addr = ipaddress.ip_address(ip)
            return addr.is_private or addr.is_loopback or addr.is_reserved or addr.is_link_local or addr.is_multicast or not addr.is_global
        except ValueError:
            return True

    def fetch_and_save(self, url, title=None):
        try:
            # Manual redirect handling for SSRF protection
            current_url = url
            max_redirects = 5
            redirect_count = 0

            while redirect_count <= max_redirects:
                if not self._is_safe_url(current_url):
                    logger.warning(f"Blocked unsafe URL: {current_url}")
                    return None

                response = requests.get(current_url, timeout=10, allow_redirects=False)

                if response.is_redirect:
                    redirect_url = response.headers.get('Location')
                    if not redirect_url:
                        break

                    # Handle relative redirects
                    if not urlparse(redirect_url).netloc:
                        parsed_current = urlparse(current_url)
                        redirect_url = f"{parsed_current.scheme}://{parsed_current.netloc}{redirect_url}"

                    current_url = redirect_url
                    redirect_count += 1
                else:
                    response.raise_for_status()
                    break

            if redirect_count > max_redirects:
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
            print(f"Error scraping {url}: {e}")
            return None

    def list_sources(self):
        return storage.list_truth_files()
