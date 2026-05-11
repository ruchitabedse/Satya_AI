import os
import json
import fcntl
import logging
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

# Global cache to reduce disk I/O for task listing/loading
# Format: { absolute_filepath: {"data": dict, "mtime": float} }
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
    abs_path = os.path.abspath(filepath)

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

                # Update cache after successful write
                try:
                    mtime = os.path.getmtime(filepath)
                    _tasks_cache[abs_path] = {"data": data, "mtime": mtime}
                except Exception:
                    # If we can't get mtime for some reason, just clear the cache entry
                    _tasks_cache.pop(abs_path, None)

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

    abs_path = os.path.abspath(filepath)
    try:
        mtime = os.path.getmtime(filepath)
        if abs_path in _tasks_cache and _tasks_cache[abs_path]["mtime"] == mtime:
            return _tasks_cache[abs_path]["data"]
    except Exception:
        pass

    lock_filepath = filepath + ".lock"

    try:
        # We need to lock while reading to avoid reading an incomplete file
        # Even with atomic rename, it's safer to acquire a shared lock
        with open(lock_filepath, 'a+') as lock_f:
            fcntl.flock(lock_f, fcntl.LOCK_SH)
            try:
                with open(filepath, 'r') as f:
                    data = json.load(f)
                    # Update cache
                    try:
                        mtime = os.path.getmtime(filepath)
                        _tasks_cache[abs_path] = {"data": data, "mtime": mtime}
                    except Exception:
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
    if not os.path.exists(TASKS_DIR):
        return []
    tasks = []
    current_paths = set()

    # ⚡ Bolt Optimization: Use os.scandir for a single-pass metadata + filename retrieval
    # and leverage the in-memory cache to avoid redundant disk reads/JSON parsing.
    with os.scandir(TASKS_DIR) as it:
        for entry in it:
            if entry.is_file() and entry.name.endswith('.json'):
                filepath = entry.path
                abs_path = os.path.abspath(filepath)
                current_paths.add(abs_path)

                try:
                    mtime = entry.stat().st_mtime
                    if abs_path in _tasks_cache and _tasks_cache[abs_path]["mtime"] == mtime:
                        tasks.append(_tasks_cache[abs_path]["data"])
                    else:
                        # Fallback to load_json which will update the cache
                        tasks.append(load_json(filepath))
                except Exception:
                    tasks.append(load_json(filepath))

    # Prune stale entries from cache
    for cached_path in list(_tasks_cache.keys()):
        if cached_path.startswith(os.path.abspath(TASKS_DIR)) and cached_path not in current_paths:
            _tasks_cache.pop(cached_path, None)

    return tasks

def delete_task_file(task_id: str) -> bool:
    filepath = get_task_path(task_id)
    abs_path = os.path.abspath(filepath)
    if os.path.exists(filepath):
        os.remove(filepath)
        _tasks_cache.pop(abs_path, None)
        return True
    return False

def delete_truth_file(filename: str) -> bool:
    safe_filename = os.path.basename(filename)
    filepath = os.path.join(TRUTH_DIR, safe_filename)
    if os.path.exists(filepath):
        os.remove(filepath)
        return True
    return False
