## 2026-03-09 - [Time Formatting Robustness]
**Learning:** Naive datetime comparisons against parsed ISO timestamps (which are often offset-aware) lead to TypeErrors, causing UI elements like relative time strings ("X min ago") to fail silently or crash the app. Additionally, the 'Z' suffix in ISO strings is not always handled consistently across Python versions.
**Action:** Always use `datetime.now(timezone.utc)` when comparing against parsed ISO strings. Implement a robust parsing helper that handles 'Z' and offset-aware strings gracefully to ensure UX elements relying on time are always functional.

## 2026-06-20 - [Keyboard Accessibility for Custom HTML]
**Learning:** In Streamlit apps, interactive elements created via `st.markdown(unsafe_allow_html=True)` (like promotional cards) are inaccessible to keyboard and screen-reader users by default. They lack focus indicators, roles, and keyboard trigger support.
**Action:** Always apply `role="button"`, `tabindex="0"`, and an `onkeypress` handler (e.g., `this.click()` or `window.location.href`) to custom HTML interactive components. Complement this with `:focus-visible` styles in CSS to ensure visual feedback for keyboard navigation.
