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

## 2026-02-07 - mtime-validated caching with os.scandir
**Learning:** Combining `os.scandir` (which fetches file stats in one call) with an in-memory `mtime`-validated cache reduces warm-path latency for bulk file reads by over 75% while maintaining data consistency.
**Action:** Use `os.scandir` to pre-fetch `mtime` and pass it to cached loaders to skip redundant `os.stat` calls during directory listings.
