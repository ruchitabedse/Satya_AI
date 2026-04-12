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

def is_safe_url(url):
    """
    Security Fix: SSRF Protection
    Ensures the URL is http/https and resolves to only global/public IP addresses.
    Supports both IPv4 and IPv6.
    """
    try:
        parsed = urlparse(url)
        if parsed.scheme not in ('http', 'https'):
            return False

        hostname = parsed.hostname
        if not hostname:
            return False

        # Resolve hostname to all possible IP addresses (v4 and v6)
        # Using port 80/443 doesn't matter much here, we just need the IPs.
        addr_info = socket.getaddrinfo(hostname, None)

        if not addr_info:
            return False

        for family, socktype, proto, canonname, sockaddr in addr_info:
            ip_address = sockaddr[0]
            ip_obj = ipaddress.ip_address(ip_address)

            # If ANY resolved IP is not global, we block the URL.
            if not ip_obj.is_global:
                return False

        return True
    except Exception as e:
        logger.debug(f"is_safe_url check failed for {url}: {e}")
        return False

class Scraper:
    def __init__(self, repo_path="."):
        self.repo_path = repo_path
        self.git_handler = GitHandler(repo_path)
        storage.ensure_satya_dirs()

    def fetch_and_save(self, url, title=None):
        # Initial check
        if not is_safe_url(url):
            logger.warning(f"Blocked unsafe initial URL: {url}")
            return None

        try:
            # We handle redirects manually to ensure every URL in the chain is safe.
            # This prevents redirect-based SSRF bypass.
            session = requests.Session()
            current_url = url
            response = None
            max_redirects = 5

            for _ in range(max_redirects):
                response = session.get(current_url, timeout=10, allow_redirects=False)

                if response.is_redirect:
                    next_url = response.headers.get('Location')
                    if not next_url:
                        break

                    # Handle relative URLs
                    current_url = urljoin(current_url, next_url)

                    # Validate the next URL in the redirect chain
                    if not is_safe_url(current_url):
                        logger.warning(f"Blocked unsafe redirect URL: {current_url}")
                        return None
                else:
                    break

            if response is None:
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
            logger.error(f"Error scraping {url}: {e}")
            return None

    def list_sources(self):
        return storage.list_truth_files()
