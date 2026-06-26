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

## 2024-05-23 - Mtime-validated Caching for Flat-file JSON
**Learning:** For flat-file JSON storage, `os.scandir()` provides `st_mtime` without extra syscalls, enabling extremely efficient in-memory caching that only re-reads files when they change on disk.
**Action:** Use `os.scandir()` to batch-check mtimes and use a global in-memory cache to bypass `json.load()` and file locking for unchanged files.
