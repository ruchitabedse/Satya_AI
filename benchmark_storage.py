import os
import json
import time
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))
from satya.core import storage

def setup_tasks(n=200):
    storage.ensure_satya_dirs()
    # Clean up existing tasks first to have a clean benchmark
    if os.path.exists(storage.TASKS_DIR):
        for f in os.listdir(storage.TASKS_DIR):
            if f.endswith('.json'):
                os.remove(os.path.join(storage.TASKS_DIR, f))
                # Also remove lock files if any
                lock_file = os.path.join(storage.TASKS_DIR, f + ".lock")
                if os.path.exists(lock_file):
                    os.remove(lock_file)

    for i in range(n):
        task_id = f"task_{i:03d}"
        task = {"id": task_id, "title": f"Task {i}", "status": "queued"}
        storage.save_json(storage.get_task_path(task_id), task)

def benchmark():
    start = time.time()
    tasks = storage.list_tasks()
    end = time.time()
    return len(tasks), (end - start) * 1000

if __name__ == "__main__":
    n = 200
    setup_tasks(n)
    count, duration = benchmark()
    print(f"First run (cold): Loaded {count} tasks in {duration:.2f}ms")
    count, duration = benchmark()
    print(f"Second run: Loaded {count} tasks in {duration:.2f}ms")
