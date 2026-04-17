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

## 2025-02-07 - Directory mtime as cache validator
**Learning:** For flat-file stores where files are added/removed/renamed, the parent directory's `mtime` is a reliable and high-performance signal for cache invalidation. This avoids scanning the directory or checking every file's `mtime`.
**Action:** Use `os.path.getmtime(DIR)` to validate in-memory caches of file lists, ensuring write operations explicitly reset the tracked `mtime` if filesystem resolution is a concern.
