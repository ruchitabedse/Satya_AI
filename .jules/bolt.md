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

## 2024-05-24 - Mtime-validated JSON cache
**Learning:** In flat-file systems, JSON parsing and disk I/O are the primary bottlenecks for list operations. Using `os.scandir` combined with an in-memory cache validated by file modification time (`os.stat().st_mtime`) provides O(1) read performance for unchanged data.
**Action:** Use `os.scandir` for directory traversal and implement `mtime` checks to skip redundant parsing. Always `deepcopy` cached objects to prevent cross-call state pollution.
