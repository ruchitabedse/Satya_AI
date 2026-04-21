import os
import time
import shutil
import sys
from datetime import datetime, timezone

# Add src to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from satya.core import storage

def setup_benchmark_data(num_tasks=200):
    print(f"Setting up {num_tasks} tasks...")
    storage.ensure_satya_dirs()
    # Clear existing tasks
    for f in os.listdir(storage.TASKS_DIR):
        if f.endswith(".json"):
            os.remove(os.path.join(storage.TASKS_DIR, f))

    for i in range(num_tasks):
        task_id = f"task_{i:04d}"
        task_data = {
            "id": task_id,
            "title": f"Task {i}",
            "description": "Some task description for benchmarking purposes",
            "status": "queued",
            "priority": "Medium",
            "assignee": "Agent",
            "created_at": datetime.now(timezone.utc).isoformat() + "Z",
            "updated_at": datetime.now(timezone.utc).isoformat() + "Z"
        }
        storage.save_json(storage.get_task_path(task_id), task_data)

def run_benchmark():
    num_tasks = 200
    setup_benchmark_data(num_tasks)

    print("\nRunning cold read...")
    start_cold = time.perf_counter()
    tasks_cold = storage.list_tasks()
    end_cold = time.perf_counter()
    cold_duration = (end_cold - start_cold) * 1000
    print(f"Cold read (200 tasks): {cold_duration:.2f} ms")

    print("\nRunning warm read...")
    start_warm = time.perf_counter()
    tasks_warm = storage.list_tasks()
    end_warm = time.perf_counter()
    warm_duration = (end_warm - start_warm) * 1000
    print(f"Warm read (200 tasks): {warm_duration:.2f} ms")

    if len(tasks_cold) != num_tasks:
        print(f"Warning: Expected {num_tasks} tasks, found {len(tasks_cold)}")

    # Cleanup
    # shutil.rmtree(storage.SATYA_DIR)

if __name__ == "__main__":
    run_benchmark()
