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

## 2026-02-07 - File System Caching with mtime validation
**Learning:** For zero-database architectures relying on flat-file JSON storage, redundant disk I/O and JSON parsing are primary bottlenecks. Using `os.scandir` combined with a module-level cache validated by `st_mtime` provides a significant (~80%+) speed boost for read-heavy workloads like dashboard rendering.
**Action:** Implement transparent caching in the storage layer that uses file modification times to ensure data freshless while minimizing I/O.
