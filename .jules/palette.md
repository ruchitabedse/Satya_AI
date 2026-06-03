## 2026-03-09 - [Time Formatting Robustness]
**Learning:** Naive datetime comparisons against parsed ISO timestamps (which are often offset-aware) lead to TypeErrors, causing UI elements like relative time strings ("X min ago") to fail silently or crash the app. Additionally, the 'Z' suffix in ISO strings is not always handled consistently across Python versions.
**Action:** Always use `datetime.now(timezone.utc)` when comparing against parsed ISO strings. Implement a robust parsing helper that handles 'Z' and offset-aware strings gracefully to ensure UX elements relying on time are always functional.

## 2026-06-03 - [Accessible Custom Components]
**Learning:** When using raw HTML in Streamlit via `st.markdown(..., unsafe_allow_html=True)`, standard accessibility features like keyboard focus and screen reader labels are lost. Navigational labels in `st.query_params` must perfectly match the internal page identifiers to maintain a synchronized UI state.
**Action:** Always wrap interactive custom HTML in elements with `role="button"`, `tabindex="0"`, and an `onkeypress` listener. Use `aria-hidden="true"` on visual-only sub-elements of an ARIA-labeled container to avoid redundant screen reader announcements.
