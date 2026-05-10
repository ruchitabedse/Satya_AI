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

## 2024-05-23 - Mtime-based Caching for Flat-Files
**Learning:** In flat-file storage,  +  creates an O(N) disk I/O bottleneck.  provides  without extra syscalls on most systems, enabling efficient cache validation.
**Action:** Use  and a module-level  with absolute path keys to skip re-reading unchanged files.

## 2024-05-23 - Mtime-based Caching for Flat-Files
**Learning:** In flat-file storage, os.listdir + json.load creates an O(N) disk I/O bottleneck. os.scandir provides st_mtime without extra syscalls on most systems, enabling efficient cache validation.
**Action:** Use os.scandir and a module-level _tasks_cache with absolute path keys to skip re-reading unchanged files.
