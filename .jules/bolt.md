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

## 2024-06-12 - Directory mtime and Per-file Caching
**Learning:** In many filesystems, a directory's `mtime` only changes when files are added or deleted, not when their content is updated. Reliable caching in a flat-file store requires checking each file's `mtime`.
**Action:** Use `os.scandir` to efficiently retrieve both filenames and `stat` info in a single pass, then validate cache entries against individual file `mtimes`. Use `copy.deepcopy` to prevent callers from corrupting the internal cache.
