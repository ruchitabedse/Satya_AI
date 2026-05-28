import pytest
from unittest.mock import patch, MagicMock
from satya.core.scraper import Scraper
import requests

@pytest.fixture
def scraper(tmp_path):
    with patch('satya.core.storage.TRUTH_DIR', str(tmp_path / "truth")), \
         patch('satya.core.storage.ensure_satya_dirs'):
        return Scraper(repo_path=str(tmp_path))

def test_is_safe_url_valid_http(scraper):
    with patch('socket.gethostbyname', return_value='93.184.216.34'): # example.com
        assert scraper._is_safe_url("http://example.com") is True

def test_is_safe_url_valid_https(scraper):
    with patch('socket.gethostbyname', return_value='93.184.216.34'):
        assert scraper._is_safe_url("https://example.com") is True

def test_is_safe_url_invalid_scheme(scraper):
    assert scraper._is_safe_url("ftp://example.com") is False
    assert scraper._is_safe_url("file:///etc/passwd") is False

def test_is_safe_url_loopback(scraper):
    with patch('socket.gethostbyname', return_value='127.0.0.1'):
        assert scraper._is_safe_url("http://localhost") is False

def test_is_safe_url_private_ip(scraper):
    with patch('socket.gethostbyname', return_value='192.168.1.1'):
        assert scraper._is_safe_url("http://internal.site") is False

def test_fetch_and_save_blocks_ssrf(scraper):
    with patch('socket.gethostbyname', return_value='127.0.0.1'):
        result = scraper.fetch_and_save("http://localhost/secret")
        assert result is None

def test_fetch_and_save_blocks_redirect_ssrf(scraper):
    # Hop 1 is safe, but redirects to an unsafe hop
    hop1_url = "http://safe.com"
    hop2_url = "http://127.0.0.1/admin"

    mock_response1 = MagicMock()
    mock_response1.is_redirect = True
    mock_response1.headers = {'Location': hop2_url}

    def side_effect(url, **kwargs):
        if url == hop1_url:
            return mock_response1
        return MagicMock() # Should not be reached for hop2 if blocked

    with patch('socket.gethostbyname') as mock_gethostbyname, \
         patch('satya.core.scraper.requests.get', side_effect=side_effect):

        # example.com IP for safe.com
        mock_gethostbyname.side_effect = lambda hostname: '93.184.216.34' if hostname == 'safe.com' else '127.0.0.1'

        result = scraper.fetch_and_save(hop1_url)
        assert result is None
