import os
import time
import sys
import shutil

# Add src to sys.path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from satya.core import storage, Tasks

def benchmark():
    # Setup - use a temporary tasks directory for benchmarking
    test_tasks_dir = "satya_data/benchmark_tasks"
    if os.path.exists(test_tasks_dir):
        shutil.rmtree(test_tasks_dir)
    os.makedirs(test_tasks_dir, exist_ok=True)

    # Monkeypatch storage.TASKS_DIR
    original_tasks_dir = storage.TASKS_DIR
    storage.TASKS_DIR = test_tasks_dir

    try:
        tasks_manager = Tasks()
        num_tasks = 200
        print(f"Creating {num_tasks} tasks for benchmarking...")
        for i in range(num_tasks):
            task_id = f"task_{i}"
            filepath = storage.get_task_path(task_id)
            task = {
                "id": task_id,
                "title": f"Task {i}",
                "description": f"Description {i}",
                "status": "queued",
                "priority": "Medium",
                "updated_at": "2023-10-27T10:00:00Z"
            }
            storage.save_json(filepath, task)

        print("\nBenchmarking list_tasks...")

        # Cold read
        start = time.perf_counter()
        tasks = storage.list_tasks()
        cold_time = (time.perf_counter() - start) * 1000
        print(f"Read 1 (Cold): {cold_time:.2f}ms")

        # Warm read
        start = time.perf_counter()
        tasks = storage.list_tasks()
        warm_time = (time.perf_counter() - start) * 1000
        print(f"Read 2 (Warm): {warm_time:.2f}ms")

        # Update one task
        print("\nUpdating one task...")
        task_id = "task_0"
        filepath = storage.get_task_path(task_id)
        task = storage.load_json(filepath)
        task["title"] = "Updated Task 0"
        # Ensure mtime actually changes (filesystem resolution can be 1s)
        # But here we are just testing if it picks up the change.
        # os.rename usually updates mtime.
        storage.save_json(filepath, task)

        # Verify it picks up the change
        tasks = storage.list_tasks()
        updated_task = next(t for t in tasks if t["id"] == "task_0")
        if updated_task["title"] == "Updated Task 0":
            print("Successfully picked up task update.")
        else:
            print(f"FAILED to pick up task update. Title is: {updated_task['title']}")

        # Re-warm read
        start = time.perf_counter()
        tasks = storage.list_tasks()
        rewarm_time = (time.perf_counter() - start) * 1000
        print(f"Read 3 (Warm after update): {rewarm_time:.2f}ms")

    finally:
        storage.TASKS_DIR = original_tasks_dir
        if os.path.exists(test_tasks_dir):
            shutil.rmtree(test_tasks_dir)

if __name__ == "__main__":
    benchmark()
