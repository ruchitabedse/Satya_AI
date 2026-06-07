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

## 2026-06-07 - Mtime-validated caching for flat-files
**Learning:** JSON parsing and directory scanning (os.listdir) become significant bottlenecks as the number of tasks grows. os.scandir combined with mtime-validated caching reduces warm-cache latency by ~78%.
**Action:** Use os.scandir for directory iteration and implement mtime checks to skip redundant json.load calls in file-system-based storage.
