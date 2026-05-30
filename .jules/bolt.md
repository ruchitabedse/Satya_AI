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

## 2024-05-23 - Mtime-validated caching for flat-file storage
**Learning:** For applications using flat-file storage (one JSON per task), implementing an in-memory cache validated by file `mtime` and switching to `os.scandir` can reduce read latency by over 75%.
**Action:** Use `os.scandir` for efficient directory traversal and always `copy.deepcopy` cached objects to prevent inadvertent shared state mutation.
