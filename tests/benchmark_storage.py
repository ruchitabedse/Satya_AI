import os
import time
import sys
import shutil
import json

# Ensure src is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "src")))

from satya.core import storage

def setup_tasks(n):
    storage.ensure_satya_dirs()
    # Clear existing tasks
    for f in os.listdir(storage.TASKS_DIR):
        os.remove(os.path.join(storage.TASKS_DIR, f))

    print(f"Creating {n} tasks...")
    for i in range(n):
        task_id = f"task_{i}"
        task = {
            "id": task_id,
            "title": f"Task {i}",
            "status": "queued",
            "updated_at": "2023-10-27T10:00:00Z"
        }
        storage.save_json(storage.get_task_path(task_id), task)

def benchmark_list_tasks(iterations=10):
    start_time = time.perf_counter()
    for _ in range(iterations):
        tasks = storage.list_tasks()
    end_time = time.perf_counter()

    avg_time = (end_time - start_time) / iterations
    print(f"Average list_tasks() time over {iterations} iterations: {avg_time*1000:.2f}ms")
    return avg_time

if __name__ == "__main__":
    num_tasks = 1000
    setup_tasks(num_tasks)

    print("Cold read (first time):")
    benchmark_list_tasks(1)

    print("Warm read (subsequent times):")
    benchmark_list_tasks(10)

    # Clean up
    # shutil.rmtree(storage.SATYA_DIR)
