import os
import json
import fcntl
import logging
import copy
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

# ⚡ Bolt Optimization: Mtime-validated caching
# We cache JSON data in memory to avoid redundant disk I/O.
# Before returning cached data, we verify the file's mtime (passed from list_tasks via os.scandir).
_json_cache: Dict[str, Dict[str, Any]] = {}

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

                # ⚡ Bolt Optimization: Cache update/invalidation
                mtime = os.path.getmtime(filepath)
                _json_cache[filepath] = {"mtime": mtime, "data": copy.deepcopy(data)}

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
    if not os.path.exists(filepath):
        if filepath in _json_cache:
            del _json_cache[filepath]
        return {}

    # Check cache if mtime is provided
    if mtime is not None:
        cached_entry = _json_cache.get(filepath)
        if cached_entry and cached_entry.get("mtime") == mtime:
            return copy.deepcopy(cached_entry["data"])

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
                if mtime is None:
                    mtime = os.path.getmtime(filepath)
                _json_cache[filepath] = {"mtime": mtime, "data": copy.deepcopy(data)}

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
    # ⚡ Bolt Optimization: os.scandir is faster than os.listdir + os.path.getmtime
    # It retrieves file metadata during the directory scan.
    with os.scandir(TASKS_DIR) as it:
        for entry in it:
            if entry.is_file() and entry.name.endswith('.json'):
                tasks.append(load_json(entry.path, mtime=entry.stat().st_mtime))
    return tasks

def delete_task_file(task_id: str) -> bool:
    filepath = get_task_path(task_id)
    if os.path.exists(filepath):
        os.remove(filepath)
        # ⚡ Bolt Optimization: Cache invalidation
        if filepath in _json_cache:
            del _json_cache[filepath]
        return True
    return False

def delete_truth_file(filename: str) -> bool:
    safe_filename = os.path.basename(filename)
    filepath = os.path.join(TRUTH_DIR, safe_filename)
    if os.path.exists(filepath):
        os.remove(filepath)
        return True
    return False
