## 2026-03-09 - [Time Formatting Robustness]
**Learning:** Naive datetime comparisons against parsed ISO timestamps (which are often offset-aware) lead to TypeErrors, causing UI elements like relative time strings ("X min ago") to fail silently or crash the app. Additionally, the 'Z' suffix in ISO strings is not always handled consistently across Python versions.
**Action:** Always use `datetime.now(timezone.utc)` when comparing against parsed ISO strings. Implement a robust parsing helper that handles 'Z' and offset-aware strings gracefully to ensure UX elements relying on time are always functional.

## 2026-05-29 - [Accessible Interactive Divs]
**Learning:** Custom HTML elements like `div` cards used for navigation are invisible to screen readers as interactive elements and unreachable via keyboard if they lack proper ARIA roles, `tabindex`, and keyboard event listeners. Simply adding an `onclick` is insufficient for accessibility.
**Action:** Always include `role="link"` (or `button`), `tabindex="0"`, and a keyboard listener (e.g., `onkeypress` for Enter/Space) when making non-semantic elements interactive. Ensure `focus-visible` styles are defined in CSS for visual feedback.
