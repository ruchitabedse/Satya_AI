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

## 2024-05-24 - Mtime-validated caching with os.scandir
**Learning:** Combining `os.scandir` with an mtime-validated cache significantly reduces disk I/O overhead in flat-file systems. `os.scandir` retrieves file metadata (like mtime) during the initial directory traversal, which can be passed to a loading function to bypass redundant `os.stat` calls.
**Action:** Use `os.scandir` for directory listings that require file metadata, and implement `copy.deepcopy` on cached objects to maintain state isolation between callers.
