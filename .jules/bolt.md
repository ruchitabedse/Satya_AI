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

## 2024-04-16 - Directory mtime as flat-file cache validator
**Learning:** In systems using atomic renames (temp file -> final file) for updates, the parent directory's modification time (mtime) changes on every create, rename, and delete. This provides a lightweight (1)$ way to validate an in-memory cache of the directory contents without scanning the filesystem.
**Action:** Use directory mtime to implement transparent caching for file-based listing operations.
