import socket
import ipaddress
from urllib.parse import urlparse, urljoin
import requests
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
        """Validates that the URL is safe from SSRF by checking scheme and IP address."""
        try:
            parsed = urlparse(url)
            if parsed.scheme not in ('http', 'https'):
                return False

            hostname = parsed.hostname
            if not hostname:
                return False

            # Resolve hostname to IP addresses
            # Use socket.getaddrinfo to handle both IPv4 and IPv6
            addr_info = socket.getaddrinfo(hostname, parsed.port or (80 if parsed.scheme == 'http' else 443))
            for family, kind, proto, canonname, sockaddr in addr_info:
                ip = sockaddr[0]
                if not ipaddress.ip_address(ip).is_global:
                    return False
            return True
        except Exception:
            return False

    def fetch_and_save(self, url, title=None):
        try:
            current_url = url
            max_redirects = 5
            redirect_count = 0

            # Manual redirect handling to ensure each hop is validated against SSRF protection
            while redirect_count <= max_redirects:
                if not self._is_safe_url(current_url):
                    print(f"SSRF Protection: Blocked unsafe or non-global URL: {current_url}")
                    return None

                response = requests.get(current_url, timeout=10, allow_redirects=False)

                if response.is_redirect or response.is_permanent_redirect:
                    redirect_count += 1
                    if redirect_count > max_redirects:
                        print(f"Error scraping {url}: Too many redirects")
                        return None

                    next_url = response.headers.get('Location')
                    if not next_url:
                        break
                    current_url = urljoin(current_url, next_url)
                    continue

                response.raise_for_status()
                break
            else:
                # This part is technically unreachable due to the while condition and internal checks,
                # but kept for robustness.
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
