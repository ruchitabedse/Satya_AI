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

## 2025-01-24 - Directory mtime as Cache Validator
**Learning:** For flat-file architectures where every item is a separate JSON file, `os.path.getmtime()` on the containing directory is a extremely cheap O(1) way to validate an in-memory cache of the entire collection.
**Action:** Implement `list_tasks` caching using directory `mtime` as the primary key, but ensure explicit invalidation (setting mtime to -1) in `save` and `delete` functions within the same process to avoid race conditions or OS-level `mtime` resolution delays.
