import os
import time
import sys
import shutil
from typing import List, Dict, Any

# Ensure we can import from src
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from satya.core import storage

def setup_tasks(num_tasks: int):
    print(f"Setting up {num_tasks} tasks...")
    storage.ensure_satya_dirs()
    # Clean up existing tasks
    for f in os.listdir(storage.TASKS_DIR):
        if f.endswith('.json'):
            os.remove(os.path.join(storage.TASKS_DIR, f))

    for i in range(num_tasks):
        task_id = f"task_{i:04d}"
        task_data = {
            "id": task_id,
            "title": f"Task {i}",
            "description": "Some description " * 10,
            "status": "queued",
            "created_at": "2023-10-27T10:00:00Z",
            "updated_at": "2023-10-27T10:00:00Z"
        }
        storage.save_json(storage.get_task_path(task_id), task_data)

def run_benchmark(iterations: int = 5):
    print(f"Running benchmark ({iterations} iterations)...")
    times = []
    for i in range(iterations):
        start_time = time.perf_counter()
        tasks = storage.list_tasks()
        end_time = time.perf_counter()
        elapsed = end_time - start_time
        times.append(elapsed)
        print(f"Iteration {i+1}: {elapsed:.4f}s (found {len(tasks)} tasks)")

    avg_time = sum(times) / len(times)
    print(f"Average time: {avg_time:.4f}s")
    return avg_time

if __name__ == "__main__":
    num_tasks = 500
    if len(sys.argv) > 1:
        num_tasks = int(sys.argv[1])

    try:
        setup_tasks(num_tasks)
        run_benchmark()
    finally:
        # Optional: clean up
        # shutil.rmtree(storage.SATYA_DIR)
        pass
