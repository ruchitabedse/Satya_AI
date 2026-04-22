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

## 2025-02-11 - Directory MTime as Cache Validator
**Learning:** Using `os.path.getmtime()` on the tasks directory provides a low-overhead invalidation signal for in-memory caches. This avoids expensive re-scans of the filesystem while ensuring consistency, provided that all write operations are atomic (e.g., using `os.rename`).
**Action:** Implement directory-level mtime caching for read-heavy flat-file lookups; always use `copy.deepcopy()` when returning cached lists to prevent mutation of the internal state.
