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

## 2024-05-24 - Efficient Flat-File Caching with mtime
**Learning:** Re-reading and parsing hundreds of JSON files on every request is expensive. Using `os.scandir()` provides file metadata (mtime) with the directory listing, allowing for a highly efficient validity check before hitting the disk.
**Action:** Implement `mtime`-validated caching for file-based storage. Use `copy.deepcopy()` on cache hits to ensure callers don't mutate the shared state.
