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

## 2026-04-28 - Mtime-based Caching Consistency
**Learning:** Directory mtime on POSIX filesystems updates on file creation, deletion, and renames, but NOT on file content modification. Using it as a cache invalidator for file-content-based lists is only safe if modifications use an atomic rename strategy (write to .tmp then rename).
**Action:** Always complement directory mtime checks with explicit `invalidate_cache()` calls in write/delete operations for defense-in-depth.
