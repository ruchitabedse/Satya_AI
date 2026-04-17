import time
import os
import shutil
import sys

# Add src to sys.path
sys.path.insert(0, "src")

from satya.core import storage

def setup_mock_tasks(count: int):
    storage.ensure_satya_dirs()
    # Clear existing tasks
    if os.path.exists(storage.TASKS_DIR):
        for f in os.listdir(storage.TASKS_DIR):
            if f.endswith('.json') or f.endswith('.lock') or f.endswith('.tmp'):
                try:
                    os.remove(os.path.join(storage.TASKS_DIR, f))
                except OSError:
                    pass

    for i in range(count):
        task = {
            "id": f"task_{i:04d}",
            "title": f"Task {i}",
            "status": "queued",
            "priority": "Medium",
            "assignee": "Unassigned"
        }
        storage.save_json(storage.get_task_path(task["id"]), task)

def run_benchmark(task_count: int, iterations: int = 50):
    setup_mock_tasks(task_count)

    # Cold read (first call in this process)
    start = time.perf_counter()
    storage.list_tasks()
    cold_time = (time.perf_counter() - start) * 1000

    # Warm reads (subsequent calls)
    times = []
    for _ in range(iterations):
        start = time.perf_counter()
        storage.list_tasks()
        times.append((time.perf_counter() - start) * 1000)

    avg_warm = sum(times) / len(times)
    print(f"Tasks: {task_count} | Cold: {cold_time:.2f}ms | Avg Warm: {avg_warm:.2f}ms")

if __name__ == "__main__":
    print("Benchmarking storage.list_tasks()...")
    run_benchmark(10)
    run_benchmark(50)
    run_benchmark(100)
    run_benchmark(200)
