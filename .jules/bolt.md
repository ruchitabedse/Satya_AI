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

## 2024-05-24 - Single-pass metadata with os.scandir
**Learning:** When listing many files to read their content, `os.scandir` provides a significant performance boost over `os.listdir` because it retrieves file metadata (like `mtime`) in the same system call as the filename. Combining this with an in-memory cache keyed by `mtime` reduces disk I/O and JSON parsing by ~80% for read-heavy flat-file stores.
**Action:** Use `os.scandir` and `mtime`-based caching for all flat-file storage listing operations.
