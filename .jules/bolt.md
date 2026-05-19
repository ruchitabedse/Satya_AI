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

## 2026-02-07 - Mtime-validated task caching
**Learning:** In flat-file architectures,  operations become a bottleneck as the number of files grows due to repeated disk I/O and JSON parsing.
**Action:** Implement a global in-memory cache validated by 's . This provides near-instant reads for unchanged files while maintaining consistency across updates.

## 2026-02-07 - Mtime-validated task caching
**Learning:** In flat-file architectures, task listing operations become a bottleneck as the number of files grows due to repeated disk I/O and JSON parsing.
**Action:** Implement a global in-memory cache validated by `os.scandir`'s `st_mtime`. This provides near-instant reads for unchanged files while maintaining consistency across updates.
