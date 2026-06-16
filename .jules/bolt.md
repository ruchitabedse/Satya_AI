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

## 2024-05-24 - Mtime-validated caching for flat-file stores
**Learning:** Combining `os.scandir` with an in-memory cache validated by `st_mtime` significantly reduces latency in flat-file architectures by avoiding redundant disk reads and JSON parsing. Using `copy.deepcopy` is essential to prevent unintended state mutations across the app.
**Action:** Implement `load_json` with an optional `mtime` parameter to allow callers that already have file stats (from `scandir`) to bypass redundant `os.path.getmtime` calls.
