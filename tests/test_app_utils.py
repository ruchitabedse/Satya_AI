import pytest
import html
from datetime import datetime, timezone
import sys
import os

# The logic from app.py
def parse_iso(iso_str):
    """Robust ISO parser that handles Z and ensures timezone awareness."""
    if not iso_str:
        return None
    try:
        # Handle cases like '2023-10-27T10:00:00+00:00Z'
        if isinstance(iso_str, str) and iso_str.endswith('Z'):
            clean_iso = iso_str.replace('Z', '+00:00')
        else:
            clean_iso = iso_str

        dt = datetime.fromisoformat(clean_iso)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt
    except:
        return None

def format_date(iso_str):
    """Safely format an ISO date string for display, escaping any invalid input."""
    dt = parse_iso(iso_str)
    if not dt:
        return html.escape(str(iso_str or "N/A"))
    return dt.strftime("%b %d, %Y %H:%M")

def format_time_ago(iso_str):
    """Safely format an ISO date string as 'time ago', escaping any invalid input."""
    dt = parse_iso(iso_str)
    if not dt:
        return html.escape(str(iso_str or ""))

    diff = datetime.now(timezone.utc) - dt
    seconds = int(diff.total_seconds())

    if seconds < 0:
        return "Just now"
    if seconds < 60:
        return f"{seconds}s ago"
    if seconds < 3600:
        return f"{seconds // 60}m ago"
    if seconds < 86400:
        return f"{seconds // 3600}h ago"
    if diff.days < 30:
        return f"{diff.days}d ago"
    if diff.days < 365:
        return f"{diff.days // 30}mo ago"
    return f"{diff.days // 365}y ago"

def test_parse_iso():
    # Valid ISO
    assert isinstance(parse_iso("2024-05-18T12:00:00Z"), datetime)
    assert parse_iso("2024-05-18T12:00:00Z").tzinfo == timezone.utc

    # Invalid ISO
    assert parse_iso("not a date") is None

    # None/Empty
    assert parse_iso(None) is None
    assert parse_iso("") is None

def test_format_date():
    # Valid
    assert "May 18, 2024 12:00" in format_date("2024-05-18T12:00:00Z")

    # Invalid - should be escaped
    assert "not a date" in format_date("not a date")
    assert "&lt;script&gt;" in format_date("<script>alert(1)</script>")

    # None
    assert format_date(None) == "N/A"

def test_format_time_ago():
    # Valid
    now_iso = datetime.now(timezone.utc).isoformat()
    # Check for both formats as seconds might tick over
    res = format_time_ago(now_iso)
    assert "Just now" in res or "s ago" in res

    # Invalid - should be escaped
    assert "bad input" in format_time_ago("bad input")
    assert "&lt;img" in format_time_ago("<img src=x onerror=alert(1)>")

    # None
    assert format_time_ago(None) == ""
