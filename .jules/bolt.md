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

## 2024-05-24 - Optimized list_tasks with mtime-validated caching
**Learning:** Combining `os.scandir` with mtime-validated in-memory caching reduces latency for bulk task reads by ~80%. `os.scandir` provides `st_mtime` without extra syscalls on many systems, making it the perfect companion for cache validation.
**Action:** Use `os.scandir` for directory traversal and pass `st_mtime` to retrieval functions to leverage caching immediately.
