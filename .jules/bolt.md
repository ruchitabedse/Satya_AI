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

## 2024-05-24 - Mtime-validated caching and os.scandir
**Learning:** In flat-file systems, redundant JSON parsing and os.stat calls are major bottlenecks. Combining os.scandir with an mtime-validated cache can reduce load times by over 90% for large file sets.
**Action:** Use os.scandir to retrieve file metadata and entry paths in a single pass, and implement state isolation with deepcopy when returning cached mutable objects.
