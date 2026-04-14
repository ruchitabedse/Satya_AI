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

## 2024-05-23 - Mtime-based directory caching
**Learning:** For flat-file storage, checking directory `mtime` is a reliable and extremely fast way to validate an in-memory cache of file-based entities (like tasks), reducing list latency from ~16ms to < 1ms.
**Action:** Implement `mtime` validation in core storage `list` functions and ensure `deepcopy` is used on cache return to prevent mutation leaks.
