import unittest
from unittest.mock import patch, MagicMock
from satya.core.scraper import Scraper

class TestSSRFProtection(unittest.TestCase):
    @patch('satya.core.scraper.requests.get')
    def test_ssrf_protection_blocks_local_ip(self, mock_get):
        scraper = Scraper()

        # Test with loopback IP
        url = "http://127.0.0.1:8501"
        result = scraper.fetch_and_save(url)

        self.assertIsNone(result, "Should block loopback IP")
        mock_get.assert_not_called()

    @patch('satya.core.scraper.requests.get')
    def test_ssrf_protection_blocks_private_ip(self, mock_get):
        scraper = Scraper()

        # Test with private network IP
        url = "http://192.168.1.1"
        result = scraper.fetch_and_save(url)

        self.assertIsNone(result, "Should block private IP")
        mock_get.assert_not_called()

    @patch('satya.core.scraper.requests.get')
    def test_ssrf_protection_allows_public_ip(self, mock_get):
        # Setup mock for a safe URL
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.is_redirect = False
        mock_response.content = b"<html><head><title>Public Page</title></head><body>Public Data</body></html>"
        mock_response.text = "<html><head><title>Public Page</title></head><body>Public Data</body></html>"
        mock_get.return_value = mock_response

        scraper = Scraper()

        # 8.8.8.8 is a public Google DNS IP
        url = "http://8.8.8.8"
        # Since we use BeautifulSoup to extract the title from response.content,
        # let's ensure it matches what Scraper expects.
        with patch('satya.core.storage.save_markdown', return_value="Public_Page.md"):
            result = scraper.fetch_and_save(url, title="Public Page")

        self.assertIsNotNone(result, "Should allow public IP")
        self.assertEqual(result, "Public_Page.md")

    @patch('satya.core.scraper.requests.get')
    def test_ssrf_protection_blocks_malicious_redirect(self, mock_get):
        scraper = Scraper()

        # Setup mock for a redirect to internal IP
        mock_redirect_response = MagicMock()
        mock_redirect_response.is_redirect = True
        mock_redirect_response.headers = {'Location': 'http://127.0.0.1/admin'}

        mock_get.return_value = mock_redirect_response

        url = "http://8.8.8.8/safe-path"
        result = scraper.fetch_and_save(url)

        self.assertIsNone(result, "Should block redirect to loopback IP")
        # Should be called once for the safe URL, but not for the second (unsafe) URL
        self.assertEqual(mock_get.call_count, 1)
