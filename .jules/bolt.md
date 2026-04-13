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

## 2025-05-14 - Directory MTime Caching for Flat-File Storage
**Learning:** Repeatedly reading and parsing hundreds of JSON files in a flat-file architecture (like `storage.list_tasks()`) creates a significant I/O bottleneck during dashboard renders. Using the directory's `mtime` as a cache validator allows for extremely fast warm reads.
**Action:** Implement module-level caching in storage layers, validated by filesystem metadata, and ensure cache isolation using `copy.deepcopy()` to prevent accidental mutations by callers.
