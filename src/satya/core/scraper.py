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
            addr_info = socket.getaddrinfo(parsed.hostname, parsed.port or (80 if parsed.scheme == 'http' else 443))
            return all(ipaddress.ip_address(addr[4][0]).is_global for addr in addr_info)
        except Exception:
            return False

    def fetch_and_save(self, url, title=None):
        try:
            curr = url
            for _ in range(6): # Max 5 redirects
                if not self._is_safe_url(curr):
                    logger.error(f"SSRF Protection: Blocked {curr}")
                    return None
                resp = requests.get(curr, timeout=10, allow_redirects=False)
                if resp.is_redirect or resp.is_permanent_redirect:
                    curr = urljoin(curr, resp.headers.get('Location', ''))
                else:
                    resp.raise_for_status()
                    break
            else: return None

            soup = BeautifulSoup(resp.content, 'html.parser')
            title = title or (soup.title.string.strip() if soup.title else "untitled_page")
            safe_title = "".join([c for c in title if c.isalnum() or c in (' ', '-', '_')]).strip().replace(' ', '_')
            filename = f"{safe_title}.md"
            content = f"# {title}\n\nSource: {url}\n\n---\n\n{markdownify.markdownify(resp.text, heading_style='ATX')}"

            saved_path = storage.save_markdown(filename, content)
            if saved_path:
                self.git_handler.commit_and_push([saved_path], f"Added Truth Source: {title}")
                return filename
        except Exception as e:
            logger.error(f"Error scraping {url}: {e}")
        return None

    def list_sources(self):
        return storage.list_truth_files()
