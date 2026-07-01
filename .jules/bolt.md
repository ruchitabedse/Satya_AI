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

## 2024-05-23 - Mtime-validated JSON caching
**Learning:** In multi-agent flat-file systems, a per-process cache validated by `os.path.getmtime` provides significant speedups for repeated reads while ensuring consistency when external agents modify files.
**Action:** Use mtime-based validation for in-memory caches of shared flat-file data to balance performance and correctness.
