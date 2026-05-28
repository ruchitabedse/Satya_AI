# Bolt's Performance Journal

BOLT'S PHILOSOPHY:
- Speed is a feature
- Every millisecond counts
- Measure first, optimize second
- Don't sacrifice readability for micro-optimizations

## Critical Learnings

## 2024-05-23 - Flat-file N+1 file reads
**Learning:** In a flat-file architecture, calling functions that scan the entire data directory (like `get_stale_tasks` or `list_all`) multiple times per request leads to an N+1 disk I/O problem.
**Action:** Always allow passing already-loaded data into secondary checkers or metrics calculators to reuse in-memory state.

## 2025-05-15 - Mtime-validated Caching for Flat Files
**Learning:** Repeatedly reading and parsing hundreds of small JSON files in a flat-file storage system creates significant I/O and CPU overhead during dashboard renders.
**Action:** Implement an mtime-validated in-memory cache to skip disk I/O and parsing when files haven't changed. Use `copy.deepcopy()` to ensure cached objects remain immutable for callers.
