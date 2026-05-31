import os
import time
import json
import sys
import shutil

sys.path.insert(0, "src")
from satya.core import storage

def setup_tasks(n=500):
    storage.ensure_satya_dirs()
    # Clear existing tasks
    for f in os.listdir(storage.TASKS_DIR):
        if f.endswith(".json"):
            os.remove(os.path.join(storage.TASKS_DIR, f))

    for i in range(n):
        task_id = f"task_{i}"
        filepath = storage.get_task_path(task_id)
        data = {
            "id": task_id,
            "title": f"Task {i}",
            "status": "queued",
            "updated_at": "2024-01-01T00:00:00Z"
        }
        storage.save_json(filepath, data)

def benchmark():
    n_tasks = 500
    print(f"Setting up {n_tasks} tasks...")
    setup_tasks(n_tasks)

    print("Running cold benchmark...")
    start = time.perf_counter()
    tasks = storage.list_tasks()
    end = time.perf_counter()
    print(f"list_tasks took {(end - start) * 1000:.2f}ms for {len(tasks)} tasks")

    print("Running second benchmark (warm cache)...")
    start = time.perf_counter()
    tasks = storage.list_tasks()
    end = time.perf_counter()
    print(f"list_tasks took {(end - start) * 1000:.2f}ms for {len(tasks)} tasks")

if __name__ == "__main__":
    benchmark()
