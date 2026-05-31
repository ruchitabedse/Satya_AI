import html
from datetime import datetime, timezone

def parse_iso(iso_str):
    """Robust ISO parser that handles Z and ensures timezone awareness."""
    if not iso_str:
        return None
    try:
        # Handle common ISO formats and edge cases like '2023-10-27T10:00:00+00:00Z'
        clean_iso = iso_str
        if clean_iso.endswith('Z'):
            # If it already has an offset, just remove the Z
            if '+' in clean_iso or '-' in clean_iso.split('T')[-1]:
                clean_iso = clean_iso[:-1]
            else:
                clean_iso = clean_iso.replace('Z', '+00:00')

        dt = datetime.fromisoformat(clean_iso)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt
    except:
        return None

def format_date(iso_str):
    """Format ISO string to a human-readable date."""
    dt = parse_iso(iso_str)
    if not dt:
        return html.escape(str(iso_str or "N/A"))
    return dt.strftime("%b %d, %Y %H:%M")

def format_time_ago(iso_str):
    """Format ISO string to a relative 'time ago' string."""
    dt = parse_iso(iso_str)
    if not dt:
        return html.escape(str(iso_str or ""))

    try:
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
    except Exception:
        return html.escape(str(iso_str or ""))
