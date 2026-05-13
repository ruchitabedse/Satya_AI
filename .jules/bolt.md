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

## 2026-05-13 - In-memory Task Caching with mtime Validation
**Learning:** For flat-file storage architectures, the O(N) cost of directory scanning and JSON parsing on every request becomes a significant bottleneck as the task count grows.
**Action:** Implement an in-memory cache validated by file modification time (mtime). Use `os.scandir` to retrieve mtime efficiently during directory iteration to minimize syscalls.
