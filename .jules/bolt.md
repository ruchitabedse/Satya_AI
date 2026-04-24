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

## 2024-05-23 - mtime-based caching for flat-file directory
**Learning:** In a flat-file architecture where each entity is a separate file, `os.listdir` followed by multiple `load_json` calls is the primary bottleneck. Directory `mtime` changes whenever a file within it is created, deleted, or renamed (even if renamed to itself).
**Action:** Use directory `mtime` as a cache validator for the full list. Always return a `deepcopy` of the cached list to prevent mutation by callers (like the Streamlit render loop).
