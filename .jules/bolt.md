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

## 2024-05-24 - Directory Mtime for Cache Validation
**Learning:** `os.path.getmtime()` on a directory is a lightweight way to detect if files within it have been added, removed, or modified (via atomic rename) on POSIX systems. This is ideal for validating in-memory caches in flat-file architectures.
**Action:** Use directory mtime to guard cache-heavy operations like `list_all` to avoid redundant disk I/O while maintaining consistency.
