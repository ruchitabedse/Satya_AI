import os
import json
import fcntl
import logging
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

SATYA_DIR = "satya_data"
TASKS_DIR = os.path.join(SATYA_DIR, "tasks")
TRUTH_DIR = os.path.join(SATYA_DIR, "truth")
AGENTS_DIR = os.path.join(SATYA_DIR, "agents")

# ⚡ Bolt Optimization: In-memory cache to prevent redundant disk I/O
_tasks_cache: Dict[str, Any] = {}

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

                # ⚡ Bolt: Update cache after successful write
                abs_path = os.path.abspath(filepath)
                _tasks_cache[abs_path] = (os.path.getmtime(filepath), data)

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

def load_json(filepath: str, mtime: Optional[float] = None) -> Dict[str, Any]:
    abs_path = os.path.abspath(filepath)
    if not os.path.exists(filepath):
        _tasks_cache.pop(abs_path, None)
        return {}

    # ⚡ Bolt: Use cache if mtime is provided and matches
    if mtime is not None and abs_path in _tasks_cache:
        cached_mtime, cached_data = _tasks_cache[abs_path]
        if cached_mtime == mtime:
            return cached_data

    lock_filepath = filepath + ".lock"

    try:
        # We need to lock while reading to avoid reading an incomplete file
        # Even with atomic rename, it's safer to acquire a shared lock
        with open(lock_filepath, 'a+') as lock_f:
            fcntl.flock(lock_f, fcntl.LOCK_SH)
            try:
                with open(filepath, 'r') as f:
                    data = json.load(f)

                    # ⚡ Bolt: Update cache after reading
                    _tasks_cache[abs_path] = (os.path.getmtime(filepath), data)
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
    List all tasks by scanning the tasks directory.

    ⚡ Bolt Optimization:
    Uses os.scandir to get mtimes in a single pass and leverages _tasks_cache
    to avoid redundant JSON parsing and lock acquisition for unchanged files.
    """
    if not os.path.exists(TASKS_DIR):
        return []
    tasks = []
    abs_tasks_dir = os.path.abspath(TASKS_DIR)
    current_paths = set()

    with os.scandir(TASKS_DIR) as it:
        for entry in it:
            if entry.is_file() and entry.name.endswith('.json'):
                mtime = entry.stat().st_mtime
                data = load_json(entry.path, mtime=mtime)
                tasks.append(data)
                current_paths.add(os.path.abspath(entry.path))

    # ⚡ Bolt: Prune cache of files no longer on disk
    for path in list(_tasks_cache.keys()):
        if path.startswith(abs_tasks_dir) and path not in current_paths:
            _tasks_cache.pop(path, None)

    return tasks

def delete_task_file(task_id: str) -> bool:
    filepath = get_task_path(task_id)
    if os.path.exists(filepath):
        os.remove(filepath)
        # ⚡ Bolt: Update cache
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
