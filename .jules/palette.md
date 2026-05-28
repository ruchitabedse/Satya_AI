## 2026-03-09 - [Time Formatting Robustness]
**Learning:** Naive datetime comparisons against parsed ISO timestamps (which are often offset-aware) lead to TypeErrors, causing UI elements like relative time strings ("X min ago") to fail silently or crash the app. Additionally, the 'Z' suffix in ISO strings is not always handled consistently across Python versions.
**Action:** Always use `datetime.now(timezone.utc)` when comparing against parsed ISO strings. Implement a robust parsing helper that handles 'Z' and offset-aware strings gracefully to ensure UX elements relying on time are always functional.

## 2025-05-14 - Robust Timestamp Rendering and ARIA Label Safety
**Learning:** Returning `None` from parsing utilities (like `parse_iso`) ensures that formatting functions can handle fallback values and HTML escaping independently, preventing double-encoding. Additionally, applying `aria-label` to elements with visible text completely overrides that text for screen readers; labels must include both context and value (e.g., "Assignee: {name}") to remain accessible.
**Action:** Always ensure parsing failures are handled gracefully with `None` and verify that `aria-label` enhancements do not inadvertently silence visible content.
