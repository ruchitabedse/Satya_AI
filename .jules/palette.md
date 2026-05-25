## 2026-03-09 - [Time Formatting Robustness]
**Learning:** Naive datetime comparisons against parsed ISO timestamps (which are often offset-aware) lead to TypeErrors, causing UI elements like relative time strings ("X min ago") to fail silently or crash the app. Additionally, the 'Z' suffix in ISO strings is not always handled consistently across Python versions.
**Action:** Always use `datetime.now(timezone.utc)` when comparing against parsed ISO strings. Implement a robust parsing helper that handles 'Z' and offset-aware strings gracefully to ensure UX elements relying on time are always functional.

## 2026-03-10 - [Accessibility and Navigation Polish]
**Learning:** Decorative emojis in custom HTML strings are announced by screen readers by default, creating "noise" for visually impaired users. Additionally, mismatches between navigation labels and URL query parameters lead to fragile routing and poor deep-linking UX.
**Action:** Always use `aria-hidden="true"` for decorative icons in HTML strings. Ensure navigation option lists are unified and include legacy mappings to maintain backward compatibility when renaming pages.
