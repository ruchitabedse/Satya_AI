## 2026-03-09 - [Time Formatting Robustness]
**Learning:** Naive datetime comparisons against parsed ISO timestamps (which are often offset-aware) lead to TypeErrors, causing UI elements like relative time strings ("X min ago") to fail silently or crash the app. Additionally, the 'Z' suffix in ISO strings is not always handled consistently across Python versions.
**Action:** Always use `datetime.now(timezone.utc)` when comparing against parsed ISO strings. Implement a robust parsing helper that handles 'Z' and offset-aware strings gracefully to ensure UX elements relying on time are always functional.

## 2026-03-10 - [Streamlit Navigation State Sync]
**Learning:** In Streamlit, using `st.radio` for navigation can lead to state desynchronization if the page is reloaded with query parameters or redirected internally. The `index` parameter must be explicitly set based on the current page state to ensure the sidebar UI reflects the actual active page.
**Action:** Pre-calculate the `default_index` for `st.radio` by matching the current page (e.g., from `st.query_params`) against the navigation options list.
