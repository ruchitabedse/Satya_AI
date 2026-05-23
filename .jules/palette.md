## 2026-03-09 - [Time Formatting Robustness]
**Learning:** Naive datetime comparisons against parsed ISO timestamps (which are often offset-aware) lead to TypeErrors, causing UI elements like relative time strings ("X min ago") to fail silently or crash the app. Additionally, the 'Z' suffix in ISO strings is not always handled consistently across Python versions.
**Action:** Always use `datetime.now(timezone.utc)` when comparing against parsed ISO strings. Implement a robust parsing helper that handles 'Z' and offset-aware strings gracefully to ensure UX elements relying on time are always functional.

## 2026-03-09 - [Navigation & ARIA Synchronization]
**Learning:** In Streamlit applications using custom HTML alongside native widgets, navigation state (like query parameters) must be perfectly synchronized with widget options and internal links. Even a small mismatch (e.g., "Main Owner Guide" vs "Main Owner") breaks deep-linking. Furthermore, custom HTML components injected via `st.markdown` require explicit ARIA roles and labels to maintain the accessibility tree that Streamlit's native widgets usually handle automatically.
**Action:** Always verify that `nav_options` exactly match `st.radio` options and that all internal links use the same strings. Explicitly add `role="status"`, `role="article"`, and `aria-label` to any custom HTML card or metric component.
