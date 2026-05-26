import requests
from bs4 import BeautifulSoup
import markdownify
import ipaddress
import socket
from urllib.parse import urlparse, urljoin
import logging
from . import storage
from .git_handler import GitHandler

logger = logging.getLogger(__name__)

class Scraper:
    def __init__(self, repo_path="."):
        self.repo_path = repo_path
        self.git_handler = GitHandler(repo_path)
        storage.ensure_satya_dirs()

    def _is_safe_url(self, url):
        """Check if the URL is safe to fetch (prevents SSRF)."""
        parsed = urlparse(url)
        if parsed.scheme not in ('http', 'https'):
            logger.warning(f"Blocked invalid scheme: {parsed.scheme} in {url}")
            return False

        hostname = parsed.hostname
        if not hostname:
            return False

        try:
            # Resolve all IP addresses for the hostname to prevent DNS pinning/rebinding bypasses
            for info in socket.getaddrinfo(hostname, parsed.port or (80 if parsed.scheme == 'http' else 443)):
                ip_str = info[4][0]
                ip = ipaddress.ip_address(ip_str)
                if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_multicast:
                    logger.warning(f"Blocked internal/reserved IP: {ip_str} for {url}")
                    return False
        except (socket.gaierror, ValueError) as e:
            logger.error(f"DNS resolution failed for {hostname}: {e}")
            return False

        return True

    def fetch_and_save(self, url, title=None):
        try:
            current_url = url
            max_redirects = 5
            redirect_count = 0

            while redirect_count <= max_redirects:
                if not self._is_safe_url(current_url):
                    return None

                response = requests.get(current_url, timeout=10, allow_redirects=False)

                if response.is_redirect or response.is_permanent_redirect:
                    redirect_count += 1
                    location = response.headers.get('Location')
                    if not location:
                        break
                    current_url = urljoin(current_url, location)
                    continue

                response.raise_for_status()
                break
            else:
                logger.error(f"Too many redirects for {url}")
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
