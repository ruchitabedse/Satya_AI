import os
import json
import fcntl
import logging
import copy
from typing import Any, Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)

SATYA_DIR = "satya_data"
TASKS_DIR = os.path.join(SATYA_DIR, "tasks")
TRUTH_DIR = os.path.join(SATYA_DIR, "truth")
AGENTS_DIR = os.path.join(SATYA_DIR, "agents")

# ⚡ Bolt Optimization:
# In-memory cache for JSON files to avoid redundant disk I/O and parsing.
# Stores (data, mtime) keyed by absolute filepath.
_tasks_cache: Dict[str, Tuple[Any, float]] = {}

def ensure_satya_dirs() -> None:
    os.makedirs(TASKS_DIR, exist_ok=True)
    os.makedirs(TRUTH_DIR, exist_ok=True)
    os.makedirs(AGENTS_DIR, exist_ok=True)

def save_json(filepath: str, data: Any) -> bool:
    # ⚡ Bolt: Invalidate cache on write
    _tasks_cache.pop(filepath, None)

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

def load_json(filepath: str, mtime: Optional[float] = None) -> Dict[str, Any]:
    # ⚡ Bolt: Mtime-validated caching
    try:
        if mtime is None:
            st = os.stat(filepath)
            mtime = st.st_mtime

        if filepath in _tasks_cache:
            cached_data, cached_mtime = _tasks_cache[filepath]
            if cached_mtime == mtime:
                # Return deep copy to prevent callers from corrupting the cache
                return copy.deepcopy(cached_data)
    except FileNotFoundError:
        return {}
    except Exception as e:
        logger.error(f"Error checking cache for {filepath}: {e}")
        # If stat failed, we must not use the cache or try to update it later with undefined mtime
        mtime = None

    lock_filepath = filepath + ".lock"

    try:
        # We need to lock while reading to avoid reading an incomplete file
        # Even with atomic rename, it's safer to acquire a shared lock
        with open(lock_filepath, 'a+') as lock_f:
            fcntl.flock(lock_f, fcntl.LOCK_SH)
            try:
                with open(filepath, 'r') as f:
                    data = json.load(f)
                    # ⚡ Bolt: Update cache only if we have a valid mtime
                    if mtime is not None:
                        _tasks_cache[filepath] = (data, mtime)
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
    if not os.path.exists(TASKS_DIR):
        return []
    tasks = []
    # ⚡ Bolt: Use os.scandir for better performance when listing files
    try:
        with os.scandir(TASKS_DIR) as it:
            for entry in it:
                if entry.is_file() and entry.name.endswith('.json'):
                    # ⚡ Bolt: Pass mtime from scandir entry to avoid redundant os.stat
                    mtime = entry.stat().st_mtime
                    tasks.append(load_json(entry.path, mtime=mtime))
    except Exception as e:
        logger.error(f"Error listing tasks: {e}")
    return tasks

def delete_task_file(task_id: str) -> bool:
    filepath = get_task_path(task_id)
    # ⚡ Bolt: Invalidate cache on delete
    _tasks_cache.pop(filepath, None)

    if os.path.exists(filepath):
        os.remove(filepath)
        return True
    return False

def delete_truth_file(filename: str) -> bool:
    safe_filename = os.path.basename(filename)
    filepath = os.path.join(TRUTH_DIR, safe_filename)
    if os.path.exists(filepath):
        os.remove(filepath)
        return True
    return False
