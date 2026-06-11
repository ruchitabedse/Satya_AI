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

## 2024-05-23 - Mtime-validated JSON caching
**Learning:** os.scandir allows fetching metadata (mtime) during directory traversal, which can be used to validate an in-memory cache without extra syscalls. Crucially, cached mutable objects (dicts) must be deep-copied before returning to avoid cache corruption from subsequent mutations.
**Action:** Use os.scandir for directory-wide reads and always copy.deepcopy cached data structures in the storage layer.
