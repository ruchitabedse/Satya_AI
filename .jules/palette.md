## 2026-03-09 - [Time Formatting Robustness]
**Learning:** Naive datetime comparisons against parsed ISO timestamps (which are often offset-aware) lead to TypeErrors, causing UI elements like relative time strings ("X min ago") to fail silently or crash the app. Additionally, the 'Z' suffix in ISO strings is not always handled consistently across Python versions.
**Action:** Always use `datetime.now(timezone.utc)` when comparing against parsed ISO strings. Implement a robust parsing helper that handles 'Z' and offset-aware strings gracefully to ensure UX elements relying on time are always functional.

## 2026-03-09 - [Accessible Interactive Containers]
**Learning:** Using `onclick` on `div` or `section` elements for navigation without providing keyboard support and ARIA roles creates a major accessibility barrier for screen reader and keyboard-only users. Furthermore, Streamlit's `st.radio` navigation can be made more intuitive by unifying labels and enabling deep-linking via query parameters.
**Action:** For interactive `st.markdown` containers, always add `role="button"`, `tabindex="0"`, and an `onkeydown` handler for Enter/Space. Ensure navigation labels are consistent across promotional cards and the sidebar, and use `st.query_params` to set the initial state of navigation components.
