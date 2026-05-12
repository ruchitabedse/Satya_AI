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

## 2024-05-24 - Mtime-based JSON caching
**Learning:** Using `os.scandir` combined with `mtime` validation allows for an efficient in-memory cache that remains consistent with external file modifications. Hoisting directory path resolutions out of loops in the pruning phase is a micro-optimization that fits the Bolt philosophy.
**Action:** Use `os.scandir` for directory traversal when file attributes like `mtime` are needed, and implement per-file cache validation.
