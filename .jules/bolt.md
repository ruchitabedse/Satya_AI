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

## 2025-02-07 - Mtime-validated JSON caching
**Learning:** In flat-file architectures where JSON files are frequently read (e.g., Streamlit reruns), an in-memory cache validated by `os.path.getmtime` significantly reduces I/O overhead. Combined with `os.scandir` to fetch mtime during directory listing, it avoids redundant `stat` calls.
**Action:** Implement `(data, mtime)` caching in core storage modules and use `copy.deepcopy` to prevent side effects from cached object mutation.
