import os
import time
import sys
import shutil
from typing import List

# Ensure we can import satya
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from satya.core import storage

def setup_tasks(count: int):
    """Setup a number of mock tasks for benchmarking."""
    storage.ensure_satya_dirs()
    # Clear existing tasks
    for f in os.listdir(storage.TASKS_DIR):
        if f.endswith(".json"):
            os.remove(os.path.join(storage.TASKS_DIR, f))

    print(f"Creating {count} tasks...")
    for i in range(count):
        task_id = f"bench_{i:04d}"
        task_path = storage.get_task_path(task_id)
        task_data = {
            "id": task_id,
            "title": f"Benchmark Task {i}",
            "status": "queued" if i % 2 == 0 else "in_progress",
            "priority": "Medium",
            "assignee": "AgentSmith",
            "updated_at": "2024-05-23T10:00:00Z"
        }
        storage.save_json(task_path, task_data)

def benchmark_list_tasks(iterations: int = 5):
    """Measure the time it takes to list tasks."""
    print(f"Running benchmark for {iterations} iterations...")

    durations = []
    for i in range(iterations):
        start_time = time.perf_counter()
        tasks = storage.list_tasks()
        end_time = time.perf_counter()
        duration = (end_time - start_time) * 1000 # in ms
        durations.append(duration)
        print(f"Iteration {i+1}: {duration:.2f}ms (found {len(tasks)} tasks)")

    avg_duration = sum(durations) / len(durations)
    print(f"Average duration: {avg_duration:.2f}ms")
    return avg_duration

if __name__ == "__main__":
    task_count = 200
    if len(sys.argv) > 1:
        task_count = int(sys.argv[1])

    setup_tasks(task_count)

    print("\n--- Cold Read (First call might be slower due to OS caching) ---")
    benchmark_list_tasks(1)

    print("\n--- Warm Read (Subsequent calls) ---")
    benchmark_list_tasks(5)
