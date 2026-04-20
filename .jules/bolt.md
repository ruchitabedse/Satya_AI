# Bolt's Performance Journal

BOLT'S PHILOSOPHY:
- Speed is a feature
- Every millisecond counts
- Measure first, optimize second
- Don't sacrifice readability for micro-optimizations

## Critical Learnings

## 2025-02-07 - Task List Cache with Directory MTime
**Learning:** In a flat-file architecture, caching the list of files based on the directory's modification time (`os.path.getmtime`) provides a cheap and reliable invalidation signal for read-heavy workloads like the Streamlit dashboard.
**Action:** Use directory mtime to cache file lists; ensure cache returns deep copies to prevent mutation of shared state, and explicitly reset mtime on writes/deletes for robustness.

## 2024-05-23 - Flat-file N+1 file reads
**Learning:** In a flat-file architecture, calling functions that scan the entire data directory (like `get_stale_tasks` or `list_all`) multiple times per request leads to an N+1 disk I/O problem.
**Action:** Always allow passing already-loaded data into secondary checkers or metrics calculators to reuse in-memory state.
