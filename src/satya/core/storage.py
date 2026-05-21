import os
import json
import fcntl
import logging
from typing import Any, Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)

SATYA_DIR = "satya_data"
TASKS_DIR = os.path.join(SATYA_DIR, "tasks")
TRUTH_DIR = os.path.join(SATYA_DIR, "truth")
AGENTS_DIR = os.path.join(SATYA_DIR, "agents")

# In-memory cache for tasks to avoid redundant disk I/O
# Format: { abs_filepath: (mtime, data_dict) }
_tasks_cache: Dict[str, Tuple[float, Dict[str, Any]]] = {}

def ensure_satya_dirs() -> None:
    os.makedirs(TASKS_DIR, exist_ok=True)
    os.makedirs(TRUTH_DIR, exist_ok=True)
    os.makedirs(AGENTS_DIR, exist_ok=True)

def save_json(filepath: str, data: Any) -> bool:
    tmp_filepath = filepath + ".tmp"
    lock_filepath = filepath + ".lock"

    try:
        # Create a separate lock file
        with open(lock_filepath, 'w') as lock_f:
            # Acquire exclusive lock
            fcntl.flock(lock_f, fcntl.LOCK_EX)
            try:
                # Write to temp file
                with open(tmp_filepath, 'w') as tmp_f:
                    json.dump(data, tmp_f, indent=4)

                # Atomic rename
                os.rename(tmp_filepath, filepath)
                return True
            finally:
                # Release lock
                fcntl.flock(lock_f, fcntl.LOCK_UN)
    except Exception as e:
        logger.error(f"Error saving JSON to {filepath}: {e}")
        # Clean up tmp file if rename failed
        if os.path.exists(tmp_filepath):
            try:
                os.remove(tmp_filepath)
            except Exception:
                pass
        return False

def load_json(filepath: str) -> Dict[str, Any]:
    if not os.path.exists(filepath):
        return {}

    lock_filepath = filepath + ".lock"

    try:
        # We need to lock while reading to avoid reading an incomplete file
        # Even with atomic rename, it's safer to acquire a shared lock
        with open(lock_filepath, 'a+') as lock_f:
            fcntl.flock(lock_f, fcntl.LOCK_SH)
            try:
                with open(filepath, 'r') as f:
                    return json.load(f)
            finally:
                fcntl.flock(lock_f, fcntl.LOCK_UN)
    except Exception as e:
        logger.error(f"Error loading JSON from {filepath}: {e}")
        return {}

def save_markdown(filename: str, content: str) -> Optional[str]:
    safe_filename = os.path.basename(filename)
    filepath = os.path.join(TRUTH_DIR, safe_filename)
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        return filepath
    except Exception as e:
        logger.error(f"Error saving markdown to {filepath}: {e}")
        return None

def list_truth_files() -> List[str]:
    if not os.path.exists(TRUTH_DIR):
        return []
    return [f for f in os.listdir(TRUTH_DIR) if f.endswith('.md')]

def get_task_path(task_id: str) -> str:
    safe_task_id = os.path.basename(task_id)
    return os.path.join(TASKS_DIR, f"{safe_task_id}.json")

def list_tasks() -> List[Dict[str, Any]]:
    """
    Lists all tasks, utilizing an mtime-validated in-memory cache to minimize disk I/O.
    ⚡ Bolt Optimization: Uses os.scandir for efficient directory traversal and stat access.
    """
    if not os.path.exists(TASKS_DIR):
        return []

    tasks = []
    current_paths = set()
    # Hoist abspath calculation outside the loop
    abs_tasks_dir = os.path.abspath(TASKS_DIR)

    # Use scandir as it provides DirEntry objects with pre-fetched stat info on some OSs
    with os.scandir(TASKS_DIR) as it:
        for entry in it:
            if entry.is_file() and entry.name.endswith('.json'):
                full_path = os.path.join(abs_tasks_dir, entry.name)
                current_paths.add(full_path)

                try:
                    mtime = entry.stat().st_mtime
                    cached_mtime, cached_data = _tasks_cache.get(full_path, (None, None))

                    if cached_mtime == mtime:
                        # Return a copy to avoid callers mutating the cached reference
                        tasks.append(cached_data.copy())
                    else:
                        data = load_json(entry.path)
                        _tasks_cache[full_path] = (mtime, data)
                        tasks.append(data.copy())
                except OSError:
                    # File might have been deleted between scandir and stat
                    continue

    # Prune stale entries from the cache
    # Iterate over a list of keys to avoid RuntimeError if cache is modified during iteration
    for p in list(_tasks_cache.keys()):
        if p not in current_paths:
            del _tasks_cache[p]

    return tasks

def delete_task_file(task_id: str) -> bool:
    filepath = get_task_path(task_id)
    if os.path.exists(filepath):
        os.remove(filepath)
        # Prune from cache if it exists
        abs_path = os.path.abspath(filepath)
        if abs_path in _tasks_cache:
            del _tasks_cache[abs_path]
        return True
    return False

def delete_truth_file(filename: str) -> bool:
    safe_filename = os.path.basename(filename)
    filepath = os.path.join(TRUTH_DIR, safe_filename)
    if os.path.exists(filepath):
        os.remove(filepath)
        return True
    return False
