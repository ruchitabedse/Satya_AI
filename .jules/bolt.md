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

## 2024-05-23 - Mtime-validated Caching
**Learning:** Implementing a global in-memory cache validated by file modification time (mtime) significantly reduces latency for read-heavy flat-file operations (e.g., ~70% reduction for 100 tasks).
**Action:** Use `os.path.getmtime` for lightweight cache validation and `copy.deepcopy` to ensure cache-disk consistency and prevent accidental in-memory mutation.
