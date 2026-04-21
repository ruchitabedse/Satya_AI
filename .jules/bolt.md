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

## 2024-04-21 - Directory MTime-based Task List Caching
**Learning:** For a flat-file storage system where many small JSON files are read frequently, in-memory caching keyed by the directory's `os.path.getmtime` significantly reduces disk I/O and JSON parsing overhead (~92% reduction for 200 tasks). `copy.deepcopy` is essential to prevent shared-state mutation by different parts of the application.
**Action:** Implement similar caching for other frequently read flat-file collections (like truth sources or logs) if they become a bottleneck.
