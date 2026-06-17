## 2026-03-09 - [Time Formatting Robustness]
**Learning:** Naive datetime comparisons against parsed ISO timestamps (which are often offset-aware) lead to TypeErrors, causing UI elements like relative time strings ("X min ago") to fail silently or crash the app. Additionally, the 'Z' suffix in ISO strings is not always handled consistently across Python versions.
**Action:** Always use `datetime.now(timezone.utc)` when comparing against parsed ISO strings. Implement a robust parsing helper that handles 'Z' and offset-aware strings gracefully to ensure UX elements relying on time are always functional.

## 2026-06-17 - [Standardized Date Formatting and XSS Protection]
**Learning:** In projects with multiple time-based UI elements (Audit Trails, Task Boards), inconsistent or missing date utility functions lead to `NameError` regressions and fragile UI. Furthermore, rendering these dates within `unsafe_allow_html=True` blocks requires mandatory escaping to prevent XSS from malformed or malicious timestamp strings.
**Action:** Centralize timestamp parsing in a robust helper (like `parse_iso`) and provide standardized, escaped formatting functions (`format_date`, `format_time_ago`) to be used across all UI components.
