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

## 2025-01-24 - Task list retrieval bottleneck
**Learning:** In a flat-file architecture,  (which calls  for every file) becomes a major bottleneck as the number of tasks grows, due to redundant disk I/O and JSON parsing.
**Action:** Implement in-memory caching validated by file `mtime`. Using `os.scandir` allows retrieving `mtime` during directory traversal, minimizing syscalls and avoiding unnecessary reads of unchanged files. Always return deep copies of cached data to prevent accidental mutation by callers.

## 2025-01-24 - Task list retrieval bottleneck
**Learning:** In a flat-file architecture, `list_tasks` (which calls `load_json` for every file) becomes a major bottleneck as the number of tasks grows, due to redundant disk I/O and JSON parsing.
**Action:** Implement in-memory caching validated by file `mtime`. Using `os.scandir` allows retrieving `mtime` during directory traversal, minimizing syscalls and avoiding unnecessary reads of unchanged files. Always return deep copies of cached data to prevent accidental mutation by callers.
