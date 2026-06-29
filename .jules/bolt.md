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

## 2024-05-23 - Mtime-validated Caching for Flat Files
**Learning:** In flat-file systems, frequent reads of the same files (e.g. in a render loop or watchdog scan) can be optimized by caching JSON content in-memory with 'mtime' validation. This avoids disk I/O and parsing overhead for unchanged files while maintaining consistency across processes.
**Action:** Use an in-memory cache that stores (data, mtime) pairs and use copy.deepcopy() to prevent mutation of the cached objects.
