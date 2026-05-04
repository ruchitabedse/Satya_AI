
import time
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))
from satya.core import storage, Tasks

def benchmark_list_tasks(num_tasks=50):
    storage.ensure_satya_dirs()
    # Clean up existing tasks
    for f in os.listdir(storage.TASKS_DIR):
        if f.endswith('.json'):
            os.remove(os.path.join(storage.TASKS_DIR, f))

    # Create tasks
    tasks_manager = Tasks()
    for i in range(num_tasks):
        tasks_manager.create_task(f"Task {i}", f"Description {i}")

    # Measure
    start_time = time.time()
    tasks = storage.list_tasks()
    end_time = time.time()

    print(f"RESULT: Time to list {len(tasks)} tasks: {(end_time - start_time) * 1000:.2f} ms")

if __name__ == "__main__":
    benchmark_list_tasks(50)
