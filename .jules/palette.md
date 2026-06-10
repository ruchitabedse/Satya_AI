## 2026-03-09 - [Time Formatting Robustness]
**Learning:** Naive datetime comparisons against parsed ISO timestamps (which are often offset-aware) lead to TypeErrors, causing UI elements like relative time strings ("X min ago") to fail silently or crash the app. Additionally, the 'Z' suffix in ISO strings is not always handled consistently across Python versions.
**Action:** Always use `datetime.now(timezone.utc)` when comparing against parsed ISO strings. Implement a robust parsing helper that handles 'Z' and offset-aware strings gracefully to ensure UX elements relying on time are always functional.

## 2026-06-10 - [Keyboard Accessibility for Custom Interactive Elements]
**Learning:** In Streamlit or custom HTML components, using `onclick` on a `div` is not sufficient for accessibility. Keyboard users cannot focus on the element or trigger it without additional attributes.
**Action:** For all interactive `div` elements, always include `tabindex="0"`, `role="button"`, and an `onkeypress` listener that handles 'Enter' and ' ' (Space) to ensure they are keyboard-navigable and accessible to screen readers.
