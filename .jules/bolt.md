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

## 2026-02-07 - Optimized directory scanning and JSON caching
**Learning:** Combining `os.scandir` with mtime-validated caching reduces warm-cache latency by ~75-80% in flat-file architectures. Passing pre-fetched `st_mtime` to the loader avoids redundant `stat` calls.
**Action:** Use `os.scandir` for directory listings and implement mtime-aware caches for frequently read data.
