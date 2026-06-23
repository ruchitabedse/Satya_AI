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

## 2026-02-07 - mtime-validated caching with os.scandir
**Learning:** For flat-file JSON stores, `os.scandir` combined with an in-memory `mtime` cache provides massive speedups for "list all" operations. `os.scandir` yields file metadata during iteration, allowing the cache to be validated without extra `os.stat` calls.
**Action:** Use `os.scandir` to fetch mtimes during listing and pass them to the JSON loader to bypass redundant disk I/O.
