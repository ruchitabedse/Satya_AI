import unittest
from unittest.mock import patch, MagicMock
from satya.core.scraper import Scraper
import os

class TestScraperSecurity(unittest.TestCase):
    def setUp(self):
        self.scraper = Scraper(repo_path=".")

    @patch('satya.core.scraper.requests.get')
    def test_fetch_and_save_ssrf_local_ip(self, mock_get):
        # We want to prevent fetching from local IP
        url = "http://127.0.0.1/admin"
        result = self.scraper.fetch_and_save(url)
        self.assertIsNone(result, "Scraper should not fetch from local IP")
        mock_get.assert_not_called()

    @patch('satya.core.scraper.requests.get')
    def test_fetch_and_save_ssrf_private_ip(self, mock_get):
        # We want to prevent fetching from private IP
        url = "http://192.168.1.1/config"
        result = self.scraper.fetch_and_save(url)
        self.assertIsNone(result, "Scraper should not fetch from private IP")
        mock_get.assert_not_called()

    @patch('satya.core.scraper.requests.get')
    def test_fetch_and_save_invalid_scheme(self, mock_get):
        # We want to prevent fetching from non-http/https schemes
        url = "file:///etc/passwd"
        result = self.scraper.fetch_and_save(url)
        self.assertIsNone(result, "Scraper should not fetch from non-http/https schemes")
        mock_get.assert_not_called()

    @patch('satya.core.scraper.requests.get')
    @patch('satya.core.scraper.BeautifulSoup')
    def test_fetch_and_save_safe_url(self, mock_soup, mock_get):
        # We want to allow fetching from public IP
        url = "http://example.com"

        mock_response = MagicMock()
        mock_response.status_code = 200
        content = b"<html><head><title>Example Domain</title></head><body>Hello</body></html>"
        mock_response.content = content
        mock_response.text = content.decode('utf-8')
        mock_get.return_value = mock_response

        mock_soup_instance = mock_soup.return_value
        mock_soup_instance.title.string.strip.return_value = "Example Domain"

        # Mock storage.save_markdown to return a dummy path
        with patch('satya.core.storage.save_markdown', return_value="satya_data/truth/Example_Domain.md"):
            with patch.object(self.scraper.git_handler, 'commit_and_push', return_value=True):
                result = self.scraper.fetch_and_save(url)
                self.assertEqual(result, "Example_Domain.md")
                mock_get.assert_called_once()

if __name__ == '__main__':
    unittest.main()
