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

## 2025-05-15 - Directory mtime as Cache Validator
**Learning:** In-memory caching for directory-based flat-file storage can be effectively validated using the parent directory's modification time (`mtime`). This avoids expensive O(N) I/O operations for repeated reads. Using `copy.deepcopy` is essential to prevent callers from accidentally mutating the shared cache state.
**Action:** Use directory mtime as a cache validator for other flat-file collections (like truth sources or logs) if they become performance bottlenecks.
