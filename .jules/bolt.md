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

## 2026-05-16 - mtime-based Caching for Flat-file JSON
**Learning:** For flat-file JSON storage, directory-wide reads (list all) can be optimized by using `os.scandir` to fetch `mtime` in one call and using it to validate an in-memory cache. This avoids redundant `open()`, `read()`, and `json.loads()` calls.
**Action:** Use a global cache and `scandir` to skip loading unchanged files during batch operations.
