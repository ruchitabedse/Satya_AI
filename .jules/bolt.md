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

## 2024-05-24 - Mtime-validated Caching with Mutation Safety
**Learning:** When implementing an in-memory cache for mutable data (like task JSON), returning direct references to the cache can lead to "phantom" mutations if the caller modifies the object.
**Action:** Always use `copy.deepcopy()` when returning objects from a shared global cache to ensure the source of truth remains pristine.
