import requests
import socket
import ipaddress
from urllib.parse import urlparse
from bs4 import BeautifulSoup
import markdownify
from . import storage
from .git_handler import GitHandler

class Scraper:
    def __init__(self, repo_path="."):
        self.repo_path = repo_path
        self.git_handler = GitHandler(repo_path)
        storage.ensure_satya_dirs()

    def _is_safe_url(self, url):
        """Check if a URL is safe from SSRF."""
        parsed = urlparse(url)
        if parsed.scheme not in ('http', 'https'):
            return False

        hostname = parsed.hostname
        if not hostname:
            return False

        try:
            # Resolve all IP addresses for the hostname
            addr_info = socket.getaddrinfo(hostname, None)
            for item in addr_info:
                ip = ipaddress.ip_address(item[4][0])
                # Block private, loopback, link-local, etc.
                if any([
                    ip.is_private,
                    ip.is_loopback,
                    ip.is_link_local,
                    ip.is_multicast,
                    ip.is_reserved,
                    ip.is_unspecified
                ]):
                    return False
            return True
        except Exception:
            return False

    def fetch_and_save(self, url, title=None):
        try:
            # SSRF Protection: Validate initial URL
            if not self._is_safe_url(url):
                print(f"SSRF Protection: Blocked unsafe URL {url}")
                return None

            # Manually handle redirects to ensure every hop is safe
            session = requests.Session()
            max_redirects = 5
            current_url = url

            for _ in range(max_redirects):
                response = session.get(current_url, timeout=10, allow_redirects=False)

                if 300 <= response.status_code < 400 and 'Location' in response.headers:
                    redirect_url = response.headers['Location']
                    # Handle relative redirects
                    if not urlparse(redirect_url).netloc:
                        redirect_url = requests.compat.urljoin(current_url, redirect_url)

                    if not self._is_safe_url(redirect_url):
                        print(f"SSRF Protection: Blocked unsafe redirect to {redirect_url}")
                        return None
                    current_url = redirect_url
                else:
                    break
            else:
                print("Too many redirects")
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
            print(f"Error scraping {url}: {e}")
            return None

    def list_sources(self):
        return storage.list_truth_files()
