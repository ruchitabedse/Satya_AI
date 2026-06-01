## 2026-03-09 - [Time Formatting Robustness]
**Learning:** Naive datetime comparisons against parsed ISO timestamps (which are often offset-aware) lead to TypeErrors, causing UI elements like relative time strings ("X min ago") to fail silently or crash the app. Additionally, the 'Z' suffix in ISO strings is not always handled consistently across Python versions.
**Action:** Always use `datetime.now(timezone.utc)` when comparing against parsed ISO strings. Implement a robust parsing helper that handles 'Z' and offset-aware strings gracefully to ensure UX elements relying on time are always functional.

## 2026-02-07 - [Optimizing Main Owner Onboarding]
**Learning:** Responsive promotional cards with A/B testing variants and semantic HTML improve both user engagement and accessibility. Deep links with source parameters are essential for tracking conversion from specific UI components.
**Action:** Use CSS tokens for spacing and radius to ensure consistency; implement ARIA roles and labels for all custom interactive HTML components.
