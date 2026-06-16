## 2026-03-09 - [Time Formatting Robustness]
**Learning:** Naive datetime comparisons against parsed ISO timestamps (which are often offset-aware) lead to TypeErrors, causing UI elements like relative time strings ("X min ago") to fail silently or crash the app. Additionally, the 'Z' suffix in ISO strings is not always handled consistently across Python versions.
**Action:** Always use `datetime.now(timezone.utc)` when comparing against parsed ISO strings. Implement a robust parsing helper that handles 'Z' and offset-aware strings gracefully to ensure UX elements relying on time are always functional.

## 2026-06-16 - [Keyboard Accessibility for Custom Interactive Elements]
**Learning:** Custom UI components built with `st.markdown` (like `.promo-card` divs) are invisible to screen readers and keyboard users by default. Simply adding an `onclick` handler is insufficient for accessibility.
**Action:** Always include `tabindex="0"`, `role="button"`, and `aria-label` on interactive divs. Additionally, implement an `onkeypress` listener that handles 'Enter' and ' ' (Space) to ensure full keyboard parity with native button elements.
