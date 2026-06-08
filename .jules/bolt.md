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

## 2026-06-08 - Efficient Flat-File Directory Scanning
**Learning:** Using `os.scandir` instead of `os.listdir` allows retrieving file metadata (like `mtime`) during the initial scan, avoiding redundant `os.stat` calls when implementing a validated cache.
**Action:** Combine `os.scandir` with an mtime-validated in-memory cache to minimize Disk I/O in flat-file storage layers.
