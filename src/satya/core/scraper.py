import requests
import socket
import ipaddress
import logging
from urllib.parse import urlparse
from bs4 import BeautifulSoup
import markdownify
from . import storage
from .git_handler import GitHandler

logger = logging.getLogger(__name__)

def is_safe_url(url):
    """
    Validates that a URL is safe to fetch:
    1. Only http and https schemes allowed.
    2. Hostname must not resolve to private, loopback, or reserved IP addresses.
    """
    try:
        parsed = urlparse(url)
        if parsed.scheme not in ('http', 'https'):
            return False

        hostname = parsed.hostname
        if not hostname:
            return False

        # Resolve all IP addresses for the hostname to prevent DNS rebinding or
        # accessing local services via hostname.
        addr_info = socket.getaddrinfo(hostname, None)
        for family, _, _, _, sockaddr in addr_info:
            ip_str = sockaddr[0]
            # Handle IPv6 addresses that might have flow info or scope ID
            if '%' in ip_str:
                ip_str = ip_str.split('%')[0]

            ip = ipaddress.ip_address(ip_str)
            if (ip.is_loopback or
                ip.is_private or
                ip.is_link_local or
                ip.is_multicast or
                ip.is_reserved or
                ip.is_unspecified):
                return False

        return True
    except Exception as e:
        logger.error(f"Error validating URL {url}: {e}")
        return False

class Scraper:
    def __init__(self, repo_path="."):
        self.repo_path = repo_path
        self.git_handler = GitHandler(repo_path)
        storage.ensure_satya_dirs()

    def fetch_and_save(self, url, title=None):
        """
        Fetches a URL and saves it as a Markdown file in the Truth Source.
        Includes SSRF protection by validating URLs and following redirects manually.
        """
        try:
            current_url = url
            max_redirects = 5
            session = requests.Session()
            response = None

            for i in range(max_redirects + 1):
                if not is_safe_url(current_url):
                    logger.warning(f"Blocked unsafe or invalid URL: {current_url}")
                    return None

                # Fetch without following redirects automatically
                response = session.get(current_url, timeout=10, allow_redirects=False)

                if response.is_redirect or response.is_permanent_redirect:
                    next_url = response.headers.get('Location')
                    if not next_url:
                        break

                    # Handle relative redirects
                    if not urlparse(next_url).netloc:
                        current_url = requests.compat.urljoin(current_url, next_url)
                    else:
                        current_url = next_url
                else:
                    response.raise_for_status()
                    break
            else:
                logger.warning(f"Too many redirects for URL: {url}")
                return None

            if not response:
                return None

            # For scraping, we use the final URL in the chain for the source link
            final_url = current_url

            soup = BeautifulSoup(response.content, 'html.parser')
            if not title:
                if soup.title and soup.title.string:
                    title = str(soup.title.string).strip()
                else:
                    title = "untitled_page"

            safe_title = "".join([c for c in title if c.isalnum() or c in (' ', '-', '_')]).strip().replace(' ', '_')
            if not safe_title:
                safe_title = "untitled_page"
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
