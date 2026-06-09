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

## 2026-06-09 - Mtime-validated caching for flat-file storage
**Learning:** In a flat-file architecture,  operations that perform N file reads and JSON parses per render cycle become a significant bottleneck as the number of tasks grows (~20ms for 200 tasks).
**Action:** Use  to retrieve file metadata (mtime) in a single syscall and implement a module-level cache that only re-parses JSON if the mtime has changed. Combined with  for state isolation, this reduced latency by ~85%.

## 2024-05-23 - Mtime-validated caching for flat-file storage
**Learning:** In a flat-file architecture, list_tasks operations that perform N file reads and JSON parses per render cycle become a significant bottleneck as the number of tasks grows (~20ms for 200 tasks).
**Action:** Use os.scandir() to retrieve file metadata (mtime) in a single syscall and implement a module-level cache that only re-parses JSON if the mtime has changed. Combined with copy.deepcopy() for state isolation, this reduced latency by ~85%.
