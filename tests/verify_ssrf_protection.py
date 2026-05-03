import sys
import os
import unittest
from unittest.mock import patch, MagicMock

# Add src to sys.path
sys.path.insert(0, os.path.abspath("src"))

from satya.core.scraper import Scraper

class TestSSRFProtection(unittest.TestCase):
    def setUp(self):
        # Mock storage.save_markdown to avoid creating files
        with patch('satya.core.storage.save_markdown') as mock_save:
            mock_save.return_value = "mock_path.md"
            self.scraper = Scraper()

    @patch('requests.get')
    def test_ssrf_protection_local(self, mock_get):
        # We want to see if the scraper blocks local IPs
        url = "http://127.0.0.1/secret"
        result = self.scraper.fetch_and_save(url)

        # If protected, it should return None and NOT call requests.get
        self.assertIsNone(result)
        mock_get.assert_not_called()

    @patch('requests.get')
    def test_ssrf_protection_private(self, mock_get):
        url = "http://192.168.1.1/admin"
        result = self.scraper.fetch_and_save(url)

        self.assertIsNone(result)
        mock_get.assert_not_called()

    @patch('requests.get')
    def test_ssrf_protection_metadata(self, mock_get):
        url = "http://169.254.169.254/latest/meta-data/"
        result = self.scraper.fetch_and_save(url)

        self.assertIsNone(result)
        mock_get.assert_not_called()

if __name__ == "__main__":
    unittest.main()
