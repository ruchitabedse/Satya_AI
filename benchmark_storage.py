import os
import json
import time
import shutil
import sys
from typing import Any, Dict, List

# Setup path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from satya.core import storage

def create_dummy_tasks(count: int):
    storage.ensure_satya_dirs()
    for i in range(count):
        task_id = f"task_{i}"
        filepath = storage.get_task_path(task_id)
        data = {
            "id": task_id,
            "title": f"Task {i}",
            "status": "queued",
            "priority": "Medium",
            "updated_at": "2023-10-27T10:00:00Z"
        }
        with open(filepath, 'w') as f:
            json.dump(data, f)

def benchmark(iterations: int = 5):
    print(f"Benchmarking list_tasks with {len(os.listdir(storage.TASKS_DIR))} tasks...")

    times = []
    for i in range(iterations):
        start = time.perf_counter()
        tasks = storage.list_tasks()
        end = time.perf_counter()
        duration = (end - start) * 1000
        times.append(duration)
        print(f"Iteration {i+1}: {duration:.2f}ms")

    avg = sum(times) / iterations
    print(f"Average: {avg:.2f}ms")
    return avg

if __name__ == "__main__":
    # Clean up first
    if os.path.exists(storage.TASKS_DIR):
        shutil.rmtree(storage.TASKS_DIR)

    create_dummy_tasks(500)

    benchmark()

    # Cleanup after benchmark
    # shutil.rmtree(storage.TASKS_DIR)
