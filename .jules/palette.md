## 2026-03-09 - [Time Formatting Robustness]
**Learning:** Naive datetime comparisons against parsed ISO timestamps (which are often offset-aware) lead to TypeErrors, causing UI elements like relative time strings ("X min ago") to fail silently or crash the app. Additionally, the 'Z' suffix in ISO strings is not always handled consistently across Python versions.
**Action:** Always use `datetime.now(timezone.utc)` when comparing against parsed ISO strings. Implement a robust parsing helper that handles 'Z' and offset-aware strings gracefully to ensure UX elements relying on time are always functional.

## 2026-07-04 - Delightful Onboarding Feedback
**Learning:** In complex configuration or onboarding flows (like the Main Owner setup), users experience higher satisfaction and a clearer sense of closure when met with immediate, high-visibility celebratory feedback (e.g., `st.balloons()`) upon completion.
**Action:** Always pair final onboarding steps or major milestone completions with celebratory visual feedback and a summary toast to reinforce the achievement.
