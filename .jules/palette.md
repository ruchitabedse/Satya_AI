## 2026-03-09 - [Time Formatting Robustness]
**Learning:** Naive datetime comparisons against parsed ISO timestamps (which are often offset-aware) lead to TypeErrors, causing UI elements like relative time strings ("X min ago") to fail silently or crash the app. Additionally, the 'Z' suffix in ISO strings is not always handled consistently across Python versions.
**Action:** Always use `datetime.now(timezone.utc)` when comparing against parsed ISO strings. Implement a robust parsing helper that handles 'Z' and offset-aware strings gracefully to ensure UX elements relying on time are always functional.

## 2026-05-24 - [Semantic Navigation & A11y]
**Learning:** Hardcoded navigation labels in UI widgets that mismatch backend deep-linking logic (e.g., query params) lead to broken user states. Furthermore, decorative emojis in custom HTML components without `aria-hidden="true"` create significant cognitive load for screen reader users by announcing irrelevant characters.
**Action:** Always synchronize navigation widgets with centralized option lists and ensure all decorative visual elements are explicitly hidden from accessibility trees. Use semantic ARIA roles (`status`, `progressbar`) for custom metrics components to provide clear context to assistive technologies.
