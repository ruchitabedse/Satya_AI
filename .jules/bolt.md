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

## 2024-05-23 - Mtime-Validated Cache for Flat-Files
**Learning:** For flat-file storage, directory scanning (`os.listdir`) and file parsing (`json.load`) are the primary bottlenecks. Validating a memory cache against file modification time (`os.stat().st_mtime`) provides a massive performance boost while maintaining consistency. `os.scandir` is significantly faster than `os.listdir` for directories with many files as it yields `DirEntry` objects with cached stat info.
**Action:** Implement `_tasks_cache` with `st_mtime` validation in `storage.py` and use `os.scandir` for directory traversal.
