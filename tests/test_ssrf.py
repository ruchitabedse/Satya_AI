import unittest
from unittest.mock import patch, MagicMock
from satya.core.scraper import Scraper
import requests

class TestSSRF(unittest.TestCase):
    def setUp(self):
        self.scraper = Scraper()

    @patch('satya.core.scraper.requests.get')
    def test_fetch_and_save_local_url(self, mock_get):
        url = "http://127.0.0.1:5000/dashboard"
        result = self.scraper.fetch_and_save(url)
        self.assertIsNone(result)

    @patch('satya.core.scraper.requests.get')
    def test_fetch_and_save_private_url(self, mock_get):
        url = "http://192.168.1.1/admin"
        result = self.scraper.fetch_and_save(url)
        self.assertIsNone(result)

    @patch('satya.core.scraper.requests.get')
    def test_fetch_and_save_file_scheme(self, mock_get):
        url = "file:///etc/passwd"
        result = self.scraper.fetch_and_save(url)
        self.assertIsNone(result)

    @patch('satya.core.storage.save_markdown')
    @patch('satya.core.scraper.requests.get')
    def test_fetch_and_save_safe_url(self, mock_get, mock_save):
        mock_get.return_value.status_code = 200
        mock_get.return_value.content = b"<html><title>Safe</title><body>Safe</body></html>"
        mock_get.return_value.text = "<html><title>Safe</title><body>Safe</body></html>"
        mock_get.return_value.is_redirect = False
        mock_save.return_value = "mocked_path.md"

        url = "http://93.184.216.34" # example.com
        result = self.scraper.fetch_and_save(url)
        self.assertIsNotNone(result)
        mock_save.assert_called_once()

if __name__ == '__main__':
    unittest.main()
