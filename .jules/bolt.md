# Bolt's Performance Journal

BOLT'S PHILOSOPHY:
- Speed is a feature
- Every millisecond counts
- Measure first, optimize second
- Don't sacrifice readability for micro-optimizations

## Critical Learnings

## 2025-05-23 - mtime-validated caching for flat-files
**Learning:** For flat-file architectures where every read involves JSON parsing, an mtime-validated in-memory cache combined with `os.scandir()` provides a ~10x-20x speedup while maintaining data integrity across external edits.
**Action:** Use `os.scandir()` to get `mtime` and `copy.deepcopy()` when returning cached objects to prevent mutation of the shared state.

## 2024-05-23 - Flat-file N+1 file reads
**Learning:** In a flat-file architecture, calling functions that scan the entire data directory (like `get_stale_tasks` or `list_all`) multiple times per request leads to an N+1 disk I/O problem.
**Action:** Always allow passing already-loaded data into secondary checkers or metrics calculators to reuse in-memory state.
