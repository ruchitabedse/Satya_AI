## 2026-03-09 - [Time Formatting Robustness]
**Learning:** Naive datetime comparisons against parsed ISO timestamps (which are often offset-aware) lead to TypeErrors, causing UI elements like relative time strings ("X min ago") to fail silently or crash the app. Additionally, the 'Z' suffix in ISO strings is not always handled consistently across Python versions.
**Action:** Always use `datetime.now(timezone.utc)` when comparing against parsed ISO strings. Implement a robust parsing helper that handles 'Z' and offset-aware strings gracefully to ensure UX elements relying on time are always functional.

## 2026-03-09 - [Streamlit Deep-Linking & Navigation Stability]
**Learning:** In Streamlit, `st.radio` for navigation will reset to the first option on rerun unless an explicit `index` is provided. To support deep-linking via query parameters, you must calculate the target index before rendering. Mapping legacy parameters (e.g., "Main Owner Guide" -> "Main Owner") prevents broken UX for users with old bookmarks.
**Action:** Always derive the `index` for navigation components from query parameters and implement a mapping layer for backward compatibility when renaming core routes.
