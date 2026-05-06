## 2026-03-09 - [Time Formatting Robustness]
**Learning:** Naive datetime comparisons against parsed ISO timestamps (which are often offset-aware) lead to TypeErrors, causing UI elements like relative time strings ("X min ago") to fail silently or crash the app. Additionally, the 'Z' suffix in ISO strings is not always handled consistently across Python versions.
**Action:** Always use `datetime.now(timezone.utc)` when comparing against parsed ISO strings. Implement a robust parsing helper that handles 'Z' and offset-aware strings gracefully to ensure UX elements relying on time are always functional.

## 2026-03-09 - [Accessible Emojis in Dashboards]
**Learning:** Emojis used as status indicators or metric icons are often invisible or confusing to screen readers if not properly wrapped. Standard informative emojis should always be semantic.
**Action:** Wrap informative emojis in `<span>` tags with `role="img"` and a descriptive `aria-label`. This ensures that the visual "vibe" and "status" conveyed by the emoji is accessible to all users.
