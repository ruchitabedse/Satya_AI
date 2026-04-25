import pytest
import os
from unittest.mock import patch, MagicMock
from src.satya.core.scraper import Scraper
import src.satya.core.storage as storage

@pytest.fixture(autouse=True)
def setup_storage(tmp_path):
    """Ensure we use a temporary directory for storage during tests."""
    original_satya_dir = storage.SATYA_DIR
    original_tasks_dir = storage.TASKS_DIR
    original_truth_dir = storage.TRUTH_DIR
    original_agents_dir = storage.AGENTS_DIR

    test_satya_dir = tmp_path / "satya_data"
    storage.SATYA_DIR = str(test_satya_dir)
    storage.TASKS_DIR = str(test_satya_dir / "tasks")
    storage.TRUTH_DIR = str(test_satya_dir / "truth")
    storage.AGENTS_DIR = str(test_satya_dir / "agents")
    storage.ensure_satya_dirs()

    yield

    storage.SATYA_DIR = original_satya_dir
    storage.TASKS_DIR = original_tasks_dir
    storage.TRUTH_DIR = original_truth_dir
    storage.AGENTS_DIR = original_agents_dir

def test_fetch_and_save_blocks_local_ip():
    """Test that fetching a local IP is blocked."""
    scraper = Scraper()
    with patch('src.satya.core.scraper.requests.get') as mock_get:
        # Mocking requests.get to return a dummy response in case it's called
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.text = "<html><title>Internal</title><body>Secret</body></html>"
        mock_response.content = mock_response.text.encode()
        mock_get.return_value = mock_response

        # This should return None because it's an SSRF attempt
        result = scraper.fetch_and_save("http://127.0.0.1/admin")

        assert result is None, "Scraper should block local IP 127.0.0.1"
        mock_get.assert_not_called()

def test_fetch_and_save_blocks_localhost():
    """Test that fetching localhost is blocked."""
    scraper = Scraper()
    with patch('src.satya.core.scraper.requests.get') as mock_get:
        result = scraper.fetch_and_save("http://localhost/config")

        assert result is None, "Scraper should block localhost"
        mock_get.assert_not_called()

def test_fetch_and_save_blocks_private_range():
    """Test that fetching private IP ranges is blocked."""
    scraper = Scraper()
    with patch('src.satya.core.scraper.requests.get') as mock_get:
        result = scraper.fetch_and_save("http://192.168.1.1/metadata")

        assert result is None, "Scraper should block private IP 192.168.1.1"
        mock_get.assert_not_called()

def test_fetch_and_save_blocks_redirect_to_local():
    """Test that redirects to local IPs are blocked."""
    scraper = Scraper()

    # We'll need to mock requests.get to return a redirect response
    # But currently scraper.py doesn't handle redirects manually,
    # it lets requests handle it. We want to fix that.

    with patch('src.satya.core.scraper.requests.get') as mock_get:
        # Mocking a response that redirects to 127.0.0.1
        # In a real scenario with allow_redirects=True (default),
        # requests.get would follow it and return the final response.

        # For now, let's just see if we can catch the initial call
        # After fix, we will check if it stops before following.
        pass
