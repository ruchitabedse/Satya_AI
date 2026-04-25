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

## 2026-04-25 - Directory Mtime for Cache Invalidation
**Learning:** For flat-file architectures where updates use atomic renames, the directory's modification time (`os.path.getmtime`) is a highly reliable and performant invalidation signal. It catches additions, deletions, and renames with a single `stat` call.
**Action:** Use directory `mtime` as a primary validator for in-memory collections of flat files to achieve ~90%+ speedups on warm reads.
