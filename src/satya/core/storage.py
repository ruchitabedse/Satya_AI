import os
import json
import fcntl
import logging
import copy
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

# Cache for task data to avoid redundant disk I/O
# Maps filepath -> {"mtime": float, "data": dict}
_tasks_cache: Dict[str, Dict[str, Any]] = {}

SATYA_DIR = "satya_data"
TASKS_DIR = os.path.join(SATYA_DIR, "tasks")
TRUTH_DIR = os.path.join(SATYA_DIR, "truth")
AGENTS_DIR = os.path.join(SATYA_DIR, "agents")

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

                # Invalidate cache on save
                if filepath in _tasks_cache:
                    del _tasks_cache[filepath]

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
    """
    Loads JSON from disk with optional caching based on mtime.

    ⚡ Bolt Optimization:
    Uses a module-level cache and validates via mtime. If the file hasn't changed,
    returns a deepcopy from the cache, avoiding expensive file reads and JSON parsing.
    """
    if not os.path.exists(filepath):
        return {}

    try:
        current_mtime = mtime if mtime is not None else os.path.getmtime(filepath)

        # Check cache hit
        if filepath in _tasks_cache and _tasks_cache[filepath]["mtime"] == current_mtime:
            return copy.deepcopy(_tasks_cache[filepath]["data"])

        lock_filepath = filepath + ".lock"
        # We need to lock while reading to avoid reading an incomplete file
        with open(lock_filepath, 'a+') as lock_f:
            fcntl.flock(lock_f, fcntl.LOCK_SH)
            try:
                with open(filepath, 'r') as f:
                    data = json.load(f)

                    # Update cache
                    _tasks_cache[filepath] = {
                        "mtime": current_mtime,
                        "data": data
                    }
                    return copy.deepcopy(data)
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
    Lists all tasks using optimized directory scanning and caching.

    ⚡ Bolt Optimization:
    Uses os.scandir() which is much faster than os.listdir() + os.path.getmtime()
    as it retrieves file metadata (like mtime) during the directory scan itself.
    """
    if not os.path.exists(TASKS_DIR):
        return []

    tasks = []
    try:
        with os.scandir(TASKS_DIR) as it:
            for entry in it:
                if entry.is_file() and entry.name.endswith('.json'):
                    # Pass the mtime from DirEntry to avoid an extra stat() call in load_json
                    mtime = entry.stat().st_mtime
                    tasks.append(load_json(entry.path, mtime=mtime))
    except Exception as e:
        logger.error(f"Error listing tasks: {e}")

    return tasks

def delete_task_file(task_id: str) -> bool:
    filepath = get_task_path(task_id)
    if os.path.exists(filepath):
        os.remove(filepath)
        # Invalidate cache on delete
        if filepath in _tasks_cache:
            del _tasks_cache[filepath]
        return True
    return False

def delete_truth_file(filename: str) -> bool:
    safe_filename = os.path.basename(filename)
    filepath = os.path.join(TRUTH_DIR, safe_filename)
    if os.path.exists(filepath):
        os.remove(filepath)
        return True
    return False
