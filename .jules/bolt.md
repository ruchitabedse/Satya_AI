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

## 2024-05-23 - Mtime-validated Caching for Flat-file Storage
**Learning:** In a flat-file architecture,  operations become extremely expensive as the number of files grows because every file is read and parsed. Implementing an mtime-validated in-memory cache at the storage layer reduces latency by ~80% for 1000 tasks without sacrificing data integrity.
**Action:** Use  for directory traversal and implement mtime checks +  for safe and fast in-memory caching in file-based storage systems.

## 2024-05-23 - Mtime-validated Caching for Flat-file Storage
**Learning:** In a flat-file architecture, `list_all` operations become extremely expensive as the number of files grows because every file is read and parsed. Implementing an mtime-validated in-memory cache at the storage layer reduces latency by ~80% for 1000 tasks without sacrificing data integrity.
**Action:** Use `os.scandir` for directory traversal and implement mtime checks + `copy.deepcopy` for safe and fast in-memory caching in file-based storage systems.
