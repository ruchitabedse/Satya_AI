## 2026-06-23 - SSRF Vulnerability in Scraper
**Vulnerability:** The `Scraper` class allowed fetching any URL, including internal network addresses and cloud metadata services (e.g., 169.254.169.254), via both direct requests and redirects.
**Learning:** Defaulting to `allow_redirects=True` in `requests` bypasses initial URL validation if the server redirects to a private IP. Robust protection requires manual redirect handling and validating every resolved IP address for each hop.
**Prevention:** Always disable automatic redirects when fetching user-provided URLs. Validate that the hostname resolves only to global IP addresses using `ipaddress.is_global` before every request in the redirect chain.
