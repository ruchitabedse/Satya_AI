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

## 2025-05-15 - Mtime-based flat-file caching
**Learning:** In a flat-file architecture, `os.scandir` combined with `stat().st_mtime` provides an efficient way to implement an in-memory cache that remains consistent with external file changes. While `deepcopy` adds overhead, it is necessary to prevent accidental mutation of the cache by downstream callers in a shared memory environment like Streamlit.
**Action:** Use `os.scandir` for metadata-aware directory traversal and always `deepcopy` cached objects before returning them to ensure data integrity.
