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

## 2024-05-24 - Efficient Flat-File Listing with In-Memory Caching
**Learning:** Listing hundreds of flat files and parsing them (O(n) disk I/O) on every Streamlit rerun is a significant bottleneck. Standard `mtime` checks on the directory are an extremely cheap way to validate a cache for flat-file storage.
**Action:** Implement `mtime`-validated in-memory caches for directory-based listings. Use `copy.deepcopy()` to return cached data to prevent mutations from leaking back into the cache and causing state corruption.
