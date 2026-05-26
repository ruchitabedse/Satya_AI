## 2026-03-09 - [Time Formatting Robustness]
**Learning:** Naive datetime comparisons against parsed ISO timestamps (which are often offset-aware) lead to TypeErrors, causing UI elements like relative time strings ("X min ago") to fail silently or crash the app. Additionally, the 'Z' suffix in ISO strings is not always handled consistently across Python versions.
**Action:** Always use `datetime.now(timezone.utc)` when comparing against parsed ISO strings. Implement a robust parsing helper that handles 'Z' and offset-aware strings gracefully to ensure UX elements relying on time are always functional.

## 2026-03-09 - [A11y in Custom HTML Components]
**Learning:** Custom HTML components injected into Streamlit via `unsafe_allow_html=True` bypass standard accessibility features. Explicit ARIA roles (e.g., `role="progressbar"`) and labels (e.g., `aria-label`) are essential to ensure these elements are perceivable by assistive technologies.
**Action:** Always include semantic ARIA attributes when using custom HTML for critical UI elements like progress bars or interactive cards.

## 2026-03-09 - [Synchronized Navigation via Query Params]
**Learning:** When using query parameters for navigation in Streamlit, ensuring that the selection component (e.g., `st.radio`) explicitly sets its `index` based on the URL state prevents "state flickers" and broken deep links where the URL changes but the UI remains on the previous page.
**Action:** Always synchronize navigation components with `st.query_params` by calculating the `index` before rendering the component.
