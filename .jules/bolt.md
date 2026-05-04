# Bolt's Performance Journal

BOLT'S PHILOSOPHY:
- Speed is a feature
- Every millisecond counts
- Measure first, optimize second
- Don't sacrifice readability for micro-optimizations

## Critical Learnings

## 2026-05-04 - Metadata-based In-Memory Caching
**Learning:** In a flat-file storage system, reading and parsing hundreds of JSON files per request is a major bottleneck. Validating cache freshness using `os.scandir()` to check `st_mtime` provides a massive speedup (~75-95% reduction in latency) while maintaining the simplicity of the flat-file architecture.
**Action:** Use `os.scandir()` for directory sweeps to get metadata without extra `stat` calls, and implement per-file mtime caching. Always return `copy.deepcopy()` to protect the cache from mutation.

## 2024-05-23 - Flat-file N+1 file reads
**Learning:** In a flat-file architecture, calling functions that scan the entire data directory (like `get_stale_tasks` or `list_all`) multiple times per request leads to an N+1 disk I/O problem.
**Action:** Always allow passing already-loaded data into secondary checkers or metrics calculators to reuse in-memory state.
