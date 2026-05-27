import os
import json
import fcntl
import logging
import copy
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

# Global cache for tasks to avoid redundant disk I/O
# Format: { filepath: (task_data, last_mtime) }
_tasks_cache: Dict[str, tuple] = {}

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

def list_tasks() -> List[Dict[str, Any]]:
    """
    Lists all tasks, using an mtime-validated in-memory cache.
    ⚡ Bolt Optimization:
    Reduces disk I/O by only reloading files that have changed on disk.
    Uses os.scandir for faster directory traversal.
    """
    if not os.path.exists(TASKS_DIR):
        return []

    global _tasks_cache
    current_files = set()
    tasks = []

    try:
        # Use scandir for better performance (gets mtime without extra stat call on some systems)
        with os.scandir(TASKS_DIR) as it:
            for entry in it:
                if entry.is_file() and entry.name.endswith('.json'):
                    filepath = entry.path
                    current_files.add(filepath)

                    try:
                        mtime = entry.stat().st_mtime
                    except OSError:
                        # File might have been deleted between scandir and stat
                        continue

                    cached_data, cached_mtime = _tasks_cache.get(filepath, (None, -1))

                    if cached_data is None or mtime > cached_mtime:
                        # Cache miss or file updated
                        data = load_json(filepath)
                        if data:
                            _tasks_cache[filepath] = (data, mtime)
                            tasks.append(copy.deepcopy(data))
                    else:
                        # Cache hit
                        tasks.append(copy.deepcopy(cached_data))

        # Prune cache for deleted files
        stale_files = [f for f in _tasks_cache if f not in current_files]
        for f in stale_files:
            _tasks_cache.pop(f, None)

    except Exception as e:
        logger.error(f"Error listing tasks with cache: {e}")
        # Fallback to non-cached version if something goes wrong
        return [load_json(os.path.join(TASKS_DIR, f))
                for f in os.listdir(TASKS_DIR) if f.endswith('.json')]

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
