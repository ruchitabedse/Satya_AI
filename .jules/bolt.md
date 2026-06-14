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

## 2026-06-14 - [N+1 Disk I/O Mitigation with In-Memory Caching]
**Learning:** In a flat-file architecture, repeated directory scans and JSON parsing lead to significant latency. Using `os.scandir` and a modification-time validated cache (`_json_cache`) can reduce warm-cache latency by over 80%.
**Action:** Implement `mtime`-aware caching for core storage modules and use `os.scandir` to batch file metadata retrieval.
