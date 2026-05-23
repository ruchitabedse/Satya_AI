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

## 2024-05-23 - Mtime-validated Caching for Flat Files
**Learning:** For zero-database architectures, implementing an in-memory cache validated by `os.scandir` mtime checks provides near-database performance for read-heavy operations (e.g., listing tasks in a Streamlit render loop) while maintaining the simplicity of flat-file storage. Shallow copying returned data from the cache is necessary to prevent inadvertent mutation of the global state by callers.
**Action:** Use `os.scandir` and `st_mtime` to build transparent caching layers for frequently accessed directory-based data.
