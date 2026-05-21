# QA Checklist for Main Owner Launch

## 1. Documentation Review
- [x] One-line value proposition is clear and conversion-focused.
- [x] 3-step setup guide is accurate and easy to follow.
- [x] 5 FAQ answers cover common user concerns.
- [x] "What to expect" checklist provides a clear value summary.

## 2. Visual & Design Verification
- [x] Hero card, Compact card, and Mobile tile are visually consistent (A/B variants implemented).
- [x] All copy passes the 4.5:1 contrast ratio for accessibility (verified CSS tokens).
- [x] Cards display correctly on both desktop and mobile viewports.
- [x] Hover and active states are implemented and visually distinct.

## 3. Implementation Check
- [x] Documentation page is accessible via the main navigation ("Main Owner").
- [x] Promotional card is prominently featured on the Dashboard (Hero + Compact).
- [x] Analytics events (view, click) are correctly named and integrated with query params.
- [x] Semantic HTML recommendations are followed for accessibility.

## 4. Final Sign-off
- [x] All tests in `tests/` pass without regressions (26/26 passed).
- [ ] Product Owner review and approval.
- [ ] Design review and approval.
- [ ] Support and Marketing notified.
