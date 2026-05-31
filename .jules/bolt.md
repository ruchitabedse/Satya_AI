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

## 2024-05-24 - Storage Cache and Reference Leaks
**Learning:** Implementing a module-level cache for parsed JSON files can reduce load latency by >80% in I/O-bound flat-file systems. However, returning raw cached objects causes "reference leaks" where accidental mutation of a returned object corrupts the cache for all subsequent callers.
**Action:** Always use `copy.deepcopy()` when returning objects from a shared cache to ensure state isolation. Consolidate file existence and modification checks using `os.stat()` to minimize redundant system calls.
