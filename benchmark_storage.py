import os
import time
import json
import sys
from typing import List, Dict, Any

# Add src to sys.path for imports
sys.path.insert(0, os.path.join(os.getcwd(), 'src'))

from satya.core import storage

def setup_benchmark(num_tasks: int = 100):
    storage.ensure_satya_dirs()
    # Clear existing tasks
    for f in os.listdir(storage.TASKS_DIR):
        if f.endswith('.json'):
            os.remove(os.path.join(storage.TASKS_DIR, f))

    # Create dummy tasks
    for i in range(num_tasks):
        task_id = f"task_{i}"
        task_data = {
            "id": task_id,
            "title": f"Task {i}",
            "status": "queued",
            "priority": "Medium",
            "updated_at": "2024-05-23T12:00:00Z"
        }
        storage.save_json(storage.get_task_path(task_id), task_data)

def run_benchmark(iterations: int = 100) -> float:
    start_time = time.perf_counter()
    for _ in range(iterations):
        tasks = storage.list_tasks()
    end_time = time.perf_counter()

    total_time = end_time - start_time
    avg_time = total_time / iterations
    return avg_time

if __name__ == "__main__":
    num_tasks = 100
    if len(sys.argv) > 1:
        num_tasks = int(sys.argv[1])

    print(f"Setting up benchmark with {num_tasks} tasks...")
    setup_benchmark(num_tasks)

    print(f"Running benchmark (100 iterations)...")
    avg_latency = run_benchmark()

    print(f"Average latency for list_tasks with {num_tasks} tasks: {avg_latency:.6f} seconds")
