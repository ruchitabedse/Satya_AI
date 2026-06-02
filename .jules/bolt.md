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

## 2024-05-24 - Mtime-validated caching for flat-file JSON storage
**Learning:** Implementing an in-memory cache validated by `os.stat().st_mtime` drastically reduces latency for read-heavy operations like `list_tasks` (from ~43ms to ~7ms for 500 tasks, an ~84% improvement). Using `copy.deepcopy` is essential to maintain state isolation between the cache and callers.
**Action:** Use mtime-validated caching for any flat-file storage that is read frequently (e.g., every Streamlit rerun) but modified rarely.
