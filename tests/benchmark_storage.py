
import time
import os
import sys
import shutil

# Ensure src is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from satya.core import storage, Tasks

def run_benchmark(num_tasks=500):
    print(f"--- Benchmarking with {num_tasks} tasks ---")
    storage.ensure_satya_dirs()

    # Clean up
    for f in os.listdir(storage.TASKS_DIR):
        if f.endswith('.json') or f.endswith('.lock'):
            try:
                os.remove(os.path.join(storage.TASKS_DIR, f))
            except:
                pass

    tasks_manager = Tasks()

    # Creation
    start_create = time.time()
    for i in range(num_tasks):
        # We don't want to trigger too many git operations if git is enabled
        # but in this environment it seems to fail/skip anyway.
        tasks_manager.create_task(f"Task {i}", "Description " * 20)
    end_create = time.time()
    print(f"Created {num_tasks} tasks in {end_create - start_create:.2f}s")

    # Cold read
    start_cold = time.time()
    tasks = storage.list_tasks()
    end_cold = time.time()
    print(f"Cold list_tasks: {(end_cold - start_cold) * 1000:.2f} ms")

    # Warm read
    start_warm = time.time()
    tasks = storage.list_tasks()
    end_warm = time.time()
    print(f"Warm list_tasks: {(end_warm - start_warm) * 1000:.2f} ms")

    # Clean up again to avoid large diffs in sandbox
    for f in os.listdir(storage.TASKS_DIR):
        if f.endswith('.json') or f.endswith('.lock'):
            try:
                os.remove(os.path.join(storage.TASKS_DIR, f))
            except:
                pass

if __name__ == "__main__":
    run_benchmark(500)
