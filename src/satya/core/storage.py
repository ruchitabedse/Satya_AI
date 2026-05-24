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

_tasks_cache: Dict[str, Tuple[Dict[str, Any], float]] = {}

def list_tasks() -> List[Dict[str, Any]]:
    """
    List all tasks with an in-memory cache validated by file modification times.
    Uses os.scandir for efficient directory traversal and attribute retrieval.
    """
    if not os.path.exists(TASKS_DIR):
        return []

    tasks = []
    seen_files = set()

    try:
        # Use scandir to get both filename and entry stats in one go
        with os.scandir(TASKS_DIR) as entries:
            for entry in entries:
                if entry.is_file() and entry.name.endswith('.json'):
                    path = entry.path
                    seen_files.add(path)

                    try:
                        mtime = entry.stat().st_mtime

                        # Check cache: if path exists and mtime matches, use cached version
                        cached_entry = _tasks_cache.get(path)
                        if cached_entry:
                            cached_data, cached_mtime = cached_entry
                            if cached_mtime == mtime:
                                tasks.append(copy.deepcopy(cached_data))
                                continue

                        # Cache miss or stale: load from disk
                        data = load_json(path)
                        if data is not None:
                            _tasks_cache[path] = (data, mtime)
                            tasks.append(copy.deepcopy(data))
                    except OSError:
                        # File might have been deleted between scandir and stat
                        continue
    except OSError as e:
        logger.error(f"Error listing tasks directory: {e}")
        return []

    # Prune cache: remove entries for files that no longer exist
    for path in list(_tasks_cache.keys()):
        if path not in seen_files:
            del _tasks_cache[path]

    return tasks

def delete_task_file(task_id: str) -> bool:
    filepath = get_task_path(task_id)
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
