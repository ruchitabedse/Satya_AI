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

## 2024-05-24 - Storage Latency in Flat-File Systems
**Learning:** Reading hundreds of JSON files from disk during every render cycle (via `list_tasks`) creates significant latency.
**Action:** Implement mtime-validated in-memory caching and use `os.scandir` to reduce metadata syscalls. This combination reduced latency by ~80% (from ~9ms to ~1.7ms for 100 tasks).
