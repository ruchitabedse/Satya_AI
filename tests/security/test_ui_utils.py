import html
from datetime import datetime
from app import format_date, parse_iso

def test_format_date_valid():
    assert format_date('2024-05-20T12:00:00Z') == "May 20, 2024 12:00"

def test_format_date_invalid():
    # Should be escaped
    assert format_date('<b>oops</b>') == "&lt;b&gt;oops&lt;/b&gt;"

def test_format_date_none():
    assert format_date(None) == "N/A"

def test_parse_iso_robust():
    # Check if it handles 'Z' and +00:00 correctly
    dt = parse_iso('2024-05-20T12:00:00Z')
    assert dt is not None
    assert dt.hour == 12

    dt2 = parse_iso('2024-05-20T12:00:00+00:00Z')
    assert dt2 is not None
    assert dt2.hour == 12
