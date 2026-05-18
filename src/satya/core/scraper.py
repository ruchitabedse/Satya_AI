import requests, socket, ipaddress, logging
from bs4 import BeautifulSoup
import markdownify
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
        """Validates that the URL resolves to a global IP address to prevent SSRF."""
        try:
            p = urlparse(url)
            if p.scheme not in ('http', 'https') or not p.hostname: return False
            # Resolve all IPs for the host and verify they are global
            for info in socket.getaddrinfo(p.hostname, None):
                if not ipaddress.ip_address(info[4][0]).is_global:
                    logger.warning(f"Blocked internal IP: {info[4][0]} for {url}")
                    return False
            return True
        except Exception: return False

    def fetch_and_save(self, url, title=None):
        try:
            curr, redirects = url, 0
            while redirects <= 5:
                if not self._is_safe_url(curr):
                    logger.error(f"SSRF blocked: {curr}")
                    return None
                resp = requests.get(curr, timeout=10, allow_redirects=False)
                if resp.status_code in (301, 302, 303, 307, 308) and 'Location' in resp.headers:
                    curr = urljoin(curr, resp.headers['Location'])
                    redirects += 1
                else:
                    resp.raise_for_status()
                    break
            else: return None

            soup = BeautifulSoup(resp.content, 'html.parser')
            title = title or (soup.title.string.strip() if soup.title else "untitled_page")
            safe_title = "".join([c for c in title if c.isalnum() or c in (' ', '-', '_')]).strip().replace(' ', '_')
            filename = f"{safe_title}.md"
            markdown_content = markdownify.markdownify(resp.text, heading_style="ATX")
            full_content = f"# {title}\n\nSource: {url}\n\n---\n\n{markdown_content}"
            saved_path = storage.save_markdown(filename, full_content)

            if saved_path:
                self.git_handler.commit_and_push([saved_path], f"Added Truth Source: {title}")
                return filename
        except Exception as e:
            logger.error(f"Error scraping {url}: {e}")
        return None

    def list_sources(self):
        return storage.list_truth_files()
