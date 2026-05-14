import os
import json
import time
import sys
from datetime import datetime, timezone

sys.path.insert(0, "src")
from satya.core import storage

def create_mock_tasks(count=200):
    storage.ensure_satya_dirs()
    # Clean existing tasks
    for f in os.listdir(storage.TASKS_DIR):
        if f.endswith('.json'):
            os.remove(os.path.join(storage.TASKS_DIR, f))

    now = datetime.now(timezone.utc).isoformat() + "Z"
    for i in range(count):
        task_id = f"task_{i}"
        filepath = storage.get_task_path(task_id)
        data = {
            "id": task_id,
            "title": f"Task {i}",
            "description": f"Description for task {i}",
            "status": "queued",
            "priority": "Medium",
            "assignee": "Unassigned",
            "created_at": now,
            "updated_at": now
        }
        with open(filepath, 'w') as f:
            json.dump(data, f)

def benchmark():
    # Warm up
    storage.list_tasks()

    start = time.time()
    tasks = storage.list_tasks()
    end = time.time()
    print(f"Read {len(tasks)} tasks in {end - start:.4f} seconds")

if __name__ == "__main__":
    count = 200
    if len(sys.argv) > 1 and sys.argv[1] == "setup":
        if len(sys.argv) > 2:
            count = int(sys.argv[2])
        create_mock_tasks(count)
    benchmark()
