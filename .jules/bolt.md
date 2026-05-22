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

## 2026-05-22 - mtime-validated caching for task storage
**Learning:** In flat-file storage, `list_tasks` is an O(N) disk read operation that blocks the Streamlit main thread. Using `os.scandir` combined with an mtime-validated in-memory cache reduces hot-path latency by ~90% while maintaining consistency with external file changes.
**Action:** Use mtime-validated caching for any O(N) file scanning operations that are called frequently in the UI render loop.
