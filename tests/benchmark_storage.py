import os
import json
import time
import sys
import shutil

# Add src to path
sys.path.insert(0, "src")
from satya.core import storage

def setup_tasks(n=200):
    if os.path.exists(storage.TASKS_DIR):
        shutil.rmtree(storage.TASKS_DIR)
    storage.ensure_satya_dirs()
    for i in range(n):
        task_id = f"benchmark_task_{i}"
        task = {"id": task_id, "status": "queued", "title": f"Task {i}"}
        storage.save_json(storage.get_task_path(task_id), task)

def benchmark(label):
    start = time.perf_counter()
    tasks = storage.list_tasks()
    end = time.perf_counter()
    print(f"{label}: Read {len(tasks)} tasks in {(end - start) * 1000:.2f}ms")

if __name__ == "__main__":
    n = 200
    setup_tasks(n)
    print(f"Benchmarking with {n} tasks...")
    benchmark("First read (cold)")
    benchmark("Second read (warm)")

    # Test invalidation
    task_id = "new_task"
    task = {"id": task_id, "status": "queued", "title": "New Task"}
    storage.save_json(storage.get_task_path(task_id), task)
    print("Added a new task.")

    benchmark("Third read (after write - should be cold-ish)")
    benchmark("Fourth read (warm again)")
