import os
import json
import time
import sys
import shutil

sys.path.insert(0, "src")
from satya.core import storage

def setup_tasks(n=200):
    if os.path.exists(storage.TASKS_DIR):
        shutil.rmtree(storage.TASKS_DIR)
    os.makedirs(storage.TASKS_DIR, exist_ok=True)

    for i in range(n):
        task = {
            "id": f"task_{i}",
            "title": f"Task {i}",
            "status": "queued",
            "priority": "Medium",
            "updated_at": "2024-01-01T00:00:00Z"
        }
        with open(os.path.join(storage.TASKS_DIR, f"task_{i}.json"), "w") as f:
            json.dump(task, f)

def benchmark():
    n_tasks = 200
    print(f"Setting up {n_tasks} tasks...")
    setup_tasks(n_tasks)

    print("Running cold read...")
    start = time.perf_counter()
    tasks = storage.list_tasks()
    cold_time = (time.perf_counter() - start) * 1000
    print(f"Cold read took: {cold_time:.2f}ms")

    # Second read should be warm
    print("Running warm read 1...")
    start = time.perf_counter()
    tasks = storage.list_tasks()
    warm_time1 = (time.perf_counter() - start) * 1000
    print(f"Warm read 1 took: {warm_time1:.2f}ms")

    # Third read should be even warmer
    print("Running warm read 2...")
    start = time.perf_counter()
    tasks = storage.list_tasks()
    warm_time2 = (time.perf_counter() - start) * 1000
    print(f"Warm read 2 took: {warm_time2:.2f}ms")

    return cold_time, warm_time1, warm_time2

if __name__ == "__main__":
    benchmark()
