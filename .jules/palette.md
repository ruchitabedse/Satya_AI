## 2026-03-09 - [Time Formatting Robustness]
**Learning:** Naive datetime comparisons against parsed ISO timestamps (which are often offset-aware) lead to TypeErrors, causing UI elements like relative time strings ("X min ago") to fail silently or crash the app. Additionally, the 'Z' suffix in ISO strings is not always handled consistently across Python versions.
**Action:** Always use `datetime.now(timezone.utc)` when comparing against parsed ISO strings. Implement a robust parsing helper that handles 'Z' and offset-aware strings gracefully to ensure UX elements relying on time are always functional.

### 2026-06-10 - Main Owner UX Optimization
- **Improved Navigation Consistency**: Standardized "Main Owner Guide" to "Main Owner" across all UI components and routing logic to ensure deep-linking via query parameters works reliably.
- **Responsive Promo Variants**: Implemented three responsive card sizes (Hero, Compact, Mobile Tile) with hover/active states and accessibility-compliant contrast ratios (4.5:1).
- **A/B Testing Infrastructure**: Integrated time-based A/B variants for headlines and CTAs to allow performance measurement of different copy versions.
- **Centralized Visual Assets**: Defined critical SVG icons (MAIN_OWNER_ICON) globally to prevent rendering failures and ensure visual consistency across the dashboard.
