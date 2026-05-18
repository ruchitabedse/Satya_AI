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

## 2026-05-18 - mtime-based task caching
**Learning:** For flat-file databases where directory listing is frequent, using `os.scandir` to retrieve `st_mtime` in a single pass allows for an efficient in-memory cache that avoids redundant JSON parsing and file locking.
**Action:** Implement a persistent cache keyed by absolute path that stores `(mtime, data)` and validates against `entry.stat().st_mtime` during directory scans.
