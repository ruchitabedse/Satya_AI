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

## 2024-05-24 - mtime-based in-memory caching
**Learning:** In flat-file storage architectures on Linux, directory `mtime` only changes on file creation or deletion, not content updates. Reliable caching requires per-file `mtime` validation using `os.scandir` for efficient metadata retrieval in a single pass.
**Action:** Implement per-file mtime validation in a global cache and return deep copies of objects to prevent mutation of the cache by callers.
