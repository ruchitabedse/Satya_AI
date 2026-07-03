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

## 2026-02-07 - Mtime-validated Caching for Flat Files
**Learning:** For flat-file JSON storage, implementing an in-memory cache validated by `os.path.getmtime` and using `os.scandir` instead of `os.listdir` can reduce read latency by ~80% in high-frequency environments like Streamlit.
**Action:** Use a global dictionary cache with `mtime` keys and `copy.deepcopy` to ensure data integrity and skip redundant disk I/O when metadata hasn't changed.
