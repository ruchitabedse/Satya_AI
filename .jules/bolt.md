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

## 2026-05-08 - Task List Caching with mtime Validation
**Learning:** For flat-file storage,  followed by multiple  calls is a major bottleneck as the number of files grows. In Streamlit, this is amplified by frequent script reruns.
**Action:** Implement an in-memory cache validated by  and . This reduces warm-read latency by >90% (e.g., 100ms to 10ms for 500 tasks) while maintaining consistency.

## 2026-05-08 - Task List Caching with mtime Validation
**Learning:** For flat-file storage, `os.listdir()` followed by multiple `load_json()` calls is a major bottleneck as the number of files grows. In Streamlit, this is amplified by frequent script reruns.
**Action:** Implement an in-memory cache validated by `os.scandir()` and `st_mtime`. This reduces warm-read latency by >90% (e.g., 100ms to 10ms for 500 tasks) while maintaining consistency.
