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

## 2024-05-24 - Directory Scanning with Cache
**Learning:** For flat-file storage, using `os.scandir` combined with an mtime-validated in-memory cache provides an order of magnitude performance boost (from ~50ms to ~5ms for 500 files) by skipping redundant JSON parsing.
**Action:** Use mtime-based caching for any frequently read directory of flat files to keep the UI snappy as the data grows.
