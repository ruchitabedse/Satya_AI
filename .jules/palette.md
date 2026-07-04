## 2026-03-09 - [Time Formatting Robustness]
**Learning:** Naive datetime comparisons against parsed ISO timestamps (which are often offset-aware) lead to TypeErrors, causing UI elements like relative time strings ("X min ago") to fail silently or crash the app. Additionally, the 'Z' suffix in ISO strings is not always handled consistently across Python versions.
**Action:** Always use `datetime.now(timezone.utc)` when comparing against parsed ISO strings. Implement a robust parsing helper that handles 'Z' and offset-aware strings gracefully to ensure UX elements relying on time are always functional.

## 2026-07-04 - Standardizing Promotional and Onboarding Flows
**Learning:** Consolidating interactive promotional elements into a single helper function with persisted session state ensures a consistent A/B testing experience and simplifies accessibility enforcement across different viewport sizes. Direct URL navigation with query parameters is a more robust verification strategy for Streamlit apps in automated tests.
**Action:** Use a centralized helper like `render_promo_card` for all cross-page promotional features and include ARIA roles/labels and keyboard event handlers by default.
