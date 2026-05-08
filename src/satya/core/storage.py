import os
import json
import fcntl
import logging
import copy
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

SATYA_DIR = "satya_data"
TASKS_DIR = os.path.join(SATYA_DIR, "tasks")
TRUTH_DIR = os.path.join(SATYA_DIR, "truth")
AGENTS_DIR = os.path.join(SATYA_DIR, "agents")

# In-memory cache for tasks: { absolute_path: (data, mtime) }
_tasks_cache: Dict[str, tuple] = {}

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
                # Invalidate cache on write
                _tasks_cache.pop(os.path.abspath(filepath), None)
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
                    data = json.load(f)
                    # Update cache on successful load
                    abs_path = os.path.abspath(filepath)
                    try:
                        mtime = os.path.getmtime(filepath)
                        _tasks_cache[abs_path] = (data, mtime)
                    except (OSError, IOError):
                        pass
                    return data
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
    Returns a list of all tasks, using an mtime-validated in-memory cache.
    ⚡ Bolt Optimization: Uses os.scandir() and mtime validation to avoid redundant I/O.
    """
    if not os.path.exists(TASKS_DIR):
        return []

    tasks = []
    current_paths = set()

    # Use scandir for efficient metadata retrieval
    with os.scandir(TASKS_DIR) as entries:
        for entry in entries:
            if entry.is_file() and entry.name.endswith('.json'):
                # Always use absolute path as key for robustness
                abs_path = os.path.abspath(entry.path)
                current_paths.add(abs_path)

                mtime = entry.stat().st_mtime
                cached_data, cached_mtime = _tasks_cache.get(abs_path, (None, None))

                if cached_data is not None and cached_mtime == mtime:
                    # Cache hit
                    tasks.append(copy.deepcopy(cached_data))
                else:
                    # Cache miss or stale
                    data = load_json(entry.path)
                    if data:
                        _tasks_cache[abs_path] = (data, mtime)
                        tasks.append(copy.deepcopy(data))

    # Clean up cache for deleted files
    stale_cache_keys = set(_tasks_cache.keys()) - current_paths
    for key in stale_cache_keys:
        if key.startswith(os.path.abspath(TASKS_DIR)):
            _tasks_cache.pop(key, None)

    return tasks

def delete_task_file(task_id: str) -> bool:
    filepath = get_task_path(task_id)
    if os.path.exists(filepath):
        os.remove(filepath)
        # Invalidate cache on delete
        _tasks_cache.pop(os.path.abspath(filepath), None)
        return True
    return False

def delete_truth_file(filename: str) -> bool:
    safe_filename = os.path.basename(filename)
    filepath = os.path.join(TRUTH_DIR, safe_filename)
    if os.path.exists(filepath):
        os.remove(filepath)
        return True
    return False
