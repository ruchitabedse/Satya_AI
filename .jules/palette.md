## 2026-03-09 - [Time Formatting Robustness]
**Learning:** Naive datetime comparisons against parsed ISO timestamps (which are often offset-aware) lead to TypeErrors, causing UI elements like relative time strings ("X min ago") to fail silently or crash the app. Additionally, the 'Z' suffix in ISO strings is not always handled consistently across Python versions.
**Action:** Always use `datetime.now(timezone.utc)` when comparing against parsed ISO strings. Implement a robust parsing helper that handles 'Z' and offset-aware strings gracefully to ensure UX elements relying on time are always functional.

## 2026-03-10 - [Dashboard Accessibility and Robustness]
**Learning:** Missing helper functions for date formatting (like `format_date`) can cause silent NameErrors in Streamlit apps that only manifest during certain interactions or data states, leading to a broken user experience. Furthermore, standard Streamlit components often lack semantic depth for complex data visualizations; using custom HTML with ARIA roles (`status`, `article`) and descriptive labels significantly improves accessibility for screen reader users.
**Action:** Always verify that all referenced helper functions in `st.markdown` blocks are defined early in the script. Incorporate semantic ARIA roles and labels in all custom HTML templates to ensure a high-fidelity, inclusive interface.
