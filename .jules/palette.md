## 2026-03-09 - [Time Formatting Robustness]
**Learning:** Naive datetime comparisons against parsed ISO timestamps (which are often offset-aware) lead to TypeErrors, causing UI elements like relative time strings ("X min ago") to fail silently or crash the app. Additionally, the 'Z' suffix in ISO strings is not always handled consistently across Python versions.
**Action:** Always use `datetime.now(timezone.utc)` when comparing against parsed ISO strings. Implement a robust parsing helper that handles 'Z' and offset-aware strings gracefully to ensure UX elements relying on time are always functional.
## 2026-06-15 - Optimize documentation and promotional cards for Main Owner
**Learning:** Centralizing UI copy and assets in a dictionary (e.g., MAIN_OWNER_COPY) simplifies multi-variant testing (A/B) and ensures consistency across responsive components (Hero, Compact, Mobile). Darkening brand colors slightly can resolve WCAG contrast issues without significantly changing the aesthetic.
**Action:** Implemented MAIN_OWNER_COPY and MAIN_OWNER_ICON in app.py, refactored promo cards and documentation page, and updated brand color to #5A4BD1 for accessibility.
