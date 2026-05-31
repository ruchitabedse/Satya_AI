import pytest
import html
from datetime import datetime, timezone, timedelta
from satya.core.ux import parse_iso, format_date, format_time_ago

def test_parse_iso_standard():
    iso = "2023-10-27T10:00:00Z"
    dt = parse_iso(iso)
    assert dt.year == 2023
    assert dt.month == 10
    assert dt.day == 27
    assert dt.tzinfo == timezone.utc

def test_parse_iso_with_redundant_z():
    iso = "2023-10-27T10:00:00+00:00Z"
    dt = parse_iso(iso)
    assert dt.year == 2023
    assert dt.tzinfo is not None

def test_parse_iso_invalid():
    assert parse_iso("not-a-date") is None
    assert parse_iso("") is None

def test_format_date():
    iso = "2023-10-27T10:00:00Z"
    formatted = format_date(iso)
    assert "Oct 27, 2023 10:00" in formatted

def test_format_date_invalid():
    val = "invalid"
    assert format_date(val) == html.escape(val)

def test_format_time_ago():
    now = datetime.now(timezone.utc).isoformat()
    # Handle both "Just now" and "Xs ago" depending on timing
    res = format_time_ago(now)
    assert res == "Just now" or "s ago" in res

    past = (datetime.now(timezone.utc) - timedelta(minutes=5)).isoformat()
    assert format_time_ago(past) == "5m ago"
