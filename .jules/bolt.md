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

## 2026-04-23 - Directory-mtime Task Caching
**Learning:** In systems using atomic file renames (`os.rename`), the parent directory's modification time is a reliable and extremely cheap signal for cache invalidation when listing files. This eliminates the need for expensive file-by-file status checks or complex watcher logic.
**Action:** Use `os.path.getmtime(directory)` as a cache key for operations that aggregate data from multiple small files in a single flat-file directory.
