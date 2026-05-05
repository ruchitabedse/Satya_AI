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

## 2024-05-24 - Efficient mtime-based caching for flat-file storage
**Learning:** In flat-file storage, using `os.scandir` to retrieve both filename and `mtime` in a single system call allows for extremely efficient in-memory caching. Validating the cache against `mtime` ensures freshness without the overhead of full file reads or JSON parsing.
**Action:** When performing batch operations on many small files (like `list_tasks`), use `scandir` + `mtime` validation. Always return `copy.deepcopy` of cached objects to prevent callers from accidentally mutating the internal cache state.
