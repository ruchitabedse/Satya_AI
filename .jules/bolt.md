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

## 2024-05-23 - Shared Mutable State in Caches
**Learning:** Returning references to cached mutable objects (like dicts) allows callers to modify the cache indirectly, leading to bugs.
**Action:** Always return copies (e.g., `data.copy()`) when serving from an in-memory cache to ensure object isolation.

## 2024-05-23 - Dictionary Mutation During Iteration
**Learning:** Deleting keys from a dictionary while iterating over its keys directly causes a `RuntimeError`.
**Action:** Always iterate over a list of keys (e.g., `list(dict.keys())`) when performing cache pruning or any operation that removes items during the loop.
