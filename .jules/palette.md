## 2026-03-09 - [Time Formatting Robustness]
**Learning:** Naive datetime comparisons against parsed ISO timestamps (which are often offset-aware) lead to TypeErrors, causing UI elements like relative time strings ("X min ago") to fail silently or crash the app. Additionally, the 'Z' suffix in ISO strings is not always handled consistently across Python versions.
**Action:** Always use `datetime.now(timezone.utc)` when comparing against parsed ISO strings. Implement a robust parsing helper that handles 'Z' and offset-aware strings gracefully to ensure UX elements relying on time are always functional.

## 2026-03-10 - [Selective Interactive Roles]
**Learning:** Adding `role="button"` and `tabindex="0"` to containers that only wrap interactive elements (like anchor tags) is redundant and can confuse screen readers by creating nested or empty interactive contexts. Additionally, `div` elements with `onclick` handlers still require keyboard event listeners (`onkeydown`) to be truly accessible.
**Action:** Only apply interactive roles to the specific elements intended for interaction. Prefer using semantic anchor tags (`<a>`) or button tags for navigation and actions to leverage native keyboard support.
