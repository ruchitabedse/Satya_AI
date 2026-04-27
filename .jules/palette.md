## 2026-03-09 - [Time Formatting Robustness]
**Learning:** Naive datetime comparisons against parsed ISO timestamps (which are often offset-aware) lead to TypeErrors, causing UI elements like relative time strings ("X min ago") to fail silently or crash the app. Additionally, the 'Z' suffix in ISO strings is not always handled consistently across Python versions.
**Action:** Always use `datetime.now(timezone.utc)` when comparing against parsed ISO strings. Implement a robust parsing helper that handles 'Z' and offset-aware strings gracefully to ensure UX elements relying on time are always functional.

## 2026-03-09 - [Semantic Time and ARIA Accessibility]
**Learning:** Using the semantic `<time>` tag with `datetime` and `title` attributes provides better accessibility for screen readers and helpful hover information for sighted users. Additionally, wrapping decorative emojis in `<span>` with `role="img"` and `aria-label` ensures that the UI remains informative and non-confusing for users relying on assistive technology.
**Action:** Default to using `<time>` for all timestamp displays and always provide ARIA labels for iconic/emoji-based UI elements.
