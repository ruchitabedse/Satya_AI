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

## 2026-05-14 - In-memory Caching with mtime validation
**Learning:** For zero-database architectures, in-memory caching in the storage layer using `os.scandir` and `mtime` validation can reduce task listing latency by ~85% while maintaining filesystem integrity.
**Action:** Implement per-file cache invalidation in storage drivers to avoid full directory re-reads on every access.
