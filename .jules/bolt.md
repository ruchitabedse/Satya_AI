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

## 2026-02-07 - In-memory JSON caching and directory scan optimization
**Learning:** In a flat-file system, redundant disk I/O and JSON parsing are the primary bottlenecks. `os.scandir` is significantly faster than `os.listdir` when file metadata (mtime) is needed. `copy.deepcopy` is essential for cache integrity but adds overhead, yet the trade-off is highly positive.
**Action:** Use `os.scandir` for directory listings and implement simple `mtime`-validated caches for frequently accessed JSON data.
