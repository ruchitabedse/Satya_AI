import os
import time
import json
import shutil
import sys

# Ensure src is in path
sys.path.insert(0, os.path.join(os.getcwd(), 'src'))

from satya.core import storage

def setup_tasks(n=200):
    storage.ensure_satya_dirs()
    # Clean existing tasks
    for f in os.listdir(storage.TASKS_DIR):
        if f.endswith('.json'):
            os.remove(os.path.join(storage.TASKS_DIR, f))

    print(f"Generating {n} tasks...")
    for i in range(n):
        task_id = f"task_{i:03d}"
        filepath = storage.get_task_path(task_id)
        data = {
            "id": task_id,
            "title": f"Benchmark Task {i}",
            "description": "Benchmark description " * 10,
            "status": "queued",
            "priority": "Medium",
            "updated_at": "2024-05-23T10:00:00Z"
        }
        with open(filepath, 'w') as f:
            json.dump(data, f)

def run_benchmark(iterations=10):
    print(f"Running benchmark for {iterations} iterations...")
    start_total = time.perf_counter()
    for i in range(iterations):
        start = time.perf_counter()
        tasks = storage.list_tasks()
        end = time.perf_counter()
        print(f"  Iteration {i+1}: {(end - start) * 1000:.2f}ms")

    end_total = time.perf_counter()
    avg = ((end_total - start_total) / iterations) * 1000
    print(f"\nAverage time: {avg:.2f}ms")
    return avg

if __name__ == "__main__":
    num_tasks = 200
    if len(sys.argv) > 1:
        num_tasks = int(sys.argv[1])

    setup_tasks(num_tasks)
    run_benchmark()
