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

## 2025-05-23 - Mtime-validated caching for flat files
**Learning:** For apps using flat-file JSON storage, even small file reads add up. Implementing a simple `(data, mtime)` cache in the storage layer can reduce latency by 80-90% for repeated reads.
**Action:** Use `os.scandir` to get `mtime` and filenames in one syscall, and use `copy.deepcopy` when returning cached objects to prevent shared-state mutations.
