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

## 2024-05-23 - Directory-mtime based in-memory caching
**Learning:** In flat-file systems, directory modification time (`os.path.getmtime(TASKS_DIR)`) serves as a reliable and low-cost cache invalidation signal. However, implementing this in Python modules requires explicit `global` variable management across all mutation (`save_json`, `delete_task_file`) and retrieval (`list_tasks`) functions.
**Action:** Use directory mtime for coarse-grained cache validation; always return `copy.deepcopy()` from the cache to prevent callers from accidentally mutating the module-level state.
