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

## 2026-05-09 - Efficient flat-file caching
**Learning:** In flat-file storage on Linux, the directory's `mtime` does not change when file contents are updated (only on creation/deletion). Reliable in-memory caching requires per-file `mtime` validation. Using `os.scandir()` is significantly faster than `os.listdir()` followed by `os.stat()` because it retrieves metadata during the directory stream.
**Action:** Use `os.scandir()` for batch file processing and validate cache integrity using individual file `mtime`.
