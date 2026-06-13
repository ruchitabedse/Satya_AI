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

## 2026-06-13 - Mtime-validated caching for flat-file JSON storage
**Learning:** In a flat-file architecture, repeated JSON parsing and disk I/O for the same files can be avoided by caching data based on its modification time (mtime). Combining this with `os.scandir` allows for efficient bulk loading by retrieving mtime during directory traversal.
**Action:** Use an in-memory cache with mtime validation for read-heavy flat-file storage, and prefer `os.scandir` over `os.listdir` when file metadata is needed during iteration.
