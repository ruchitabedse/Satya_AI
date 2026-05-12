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

    def _is_safe_url(self, url):
        """Validate that the URL points to a global, non-private IP address."""
        try:
            parsed = urlparse(url)
            if parsed.scheme not in ('http', 'https'):
                return False

            hostname = parsed.hostname
            if not hostname:
                return False

            # Use socket.getaddrinfo to resolve all possible IPs
            port = parsed.port or (80 if parsed.scheme == 'http' else 443)
            addr_infos = socket.getaddrinfo(hostname, port)

            for info in addr_infos:
                # info[4][0] is the IP address
                ip_addr = ipaddress.ip_address(info[4][0])
                if not ip_addr.is_global:
                    return False
            return True
        except Exception:
            return False

    def fetch_and_save(self, url, title=None):
        try:
            current_url = url
            max_redirects = 5
            session = requests.Session()

            for i in range(max_redirects + 1):
                if not self._is_safe_url(current_url):
                    logger.warning(f"SSRF Protection: Blocked unsafe URL {current_url}")
                    return None

                response = session.get(current_url, timeout=10, allow_redirects=False)

                if 300 <= response.status_code < 400:
                    if i == max_redirects:
                        logger.error(f"Max redirects ({max_redirects}) reached for {url}")
                        return None
                    location = response.headers.get('Location')
                    if not location:
                        break
                    current_url = urljoin(current_url, location)
                else:
                    break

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
