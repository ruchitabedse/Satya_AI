## 2025-05-14 - Primary Color Contrast and CSS Escaping
**Learning:** The default brand primary color (#6C5CE7) failed WCAG AA contrast standards (3.11:1) against dark backgrounds. Standardizing to #5A4BD1 ensures >= 4.5:1 ratio while maintaining brand identity. Additionally, when injecting CSS via Streamlit f-strings, double-braces {{ }} are required to prevent Python KeyError or rendering failures.
**Action:** Use #5A4BD1 for primary brand elements and always double-escape CSS brackets in Streamlit f-strings.
