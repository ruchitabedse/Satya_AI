import requests
from bs4 import BeautifulSoup
import markdownify
import socket
import ipaddress
import logging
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
        try:
            parsed = urlparse(url)
            if parsed.scheme not in ('http', 'https') or not parsed.hostname:
                return False

            # Resolve all IP addresses for the hostname (v4 and v6)
            for res in socket.getaddrinfo(parsed.hostname, parsed.port or (443 if parsed.scheme == 'https' else 80)):
                ip = ipaddress.ip_address(res[4][0])
                if not ip.is_global:
                    return False
            return True
        except Exception:
            return False

    def fetch_and_save(self, url, title=None):
        try:
            current_url, max_redirects = url, 5
            session = requests.Session()
            for _ in range(max_redirects + 1):
                if not self._is_safe_url(current_url):
                    logger.warning(f"SSRF Protection: Blocked unsafe URL: {current_url}")
                    return None

                response = session.get(current_url, timeout=10, allow_redirects=False)
                if 300 <= response.status_code < 400 and 'Location' in response.headers:
                    current_url = urljoin(current_url, response.headers['Location'])
                    continue

                response.raise_for_status()
                break
            else:
                return None

            soup = BeautifulSoup(response.content, 'html.parser')
            title = title or (soup.title.string.strip() if soup.title else "untitled_page")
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
