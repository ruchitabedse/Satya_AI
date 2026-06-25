## 2026-03-09 - [Time Formatting Robustness]
**Learning:** Naive datetime comparisons against parsed ISO timestamps (which are often offset-aware) lead to TypeErrors, causing UI elements like relative time strings ("X min ago") to fail silently or crash the app. Additionally, the 'Z' suffix in ISO strings is not always handled consistently across Python versions.
**Action:** Always use `datetime.now(timezone.utc)` when comparing against parsed ISO strings. Implement a robust parsing helper that handles 'Z' and offset-aware strings gracefully to ensure UX elements relying on time are always functional.

## 2026-03-10 - [Accessible Custom HTML Components]
**Learning:** In Streamlit, custom interactive components created with `st.markdown(unsafe_allow_html=True)` are often inaccessible to keyboard users and lack clear focus states. This creates a disjointed experience for users navigating via Tab.
**Action:** For all custom HTML interactive elements, explicitly add `tabindex="0"`, `role="button"`, and `aria-label`. Use CSS `:focus-visible` to provide clear, high-contrast focus indicators. Implement `onkeydown` handlers for `Enter` and `Space` to ensure keyboard functionality parity with mouse clicks.
