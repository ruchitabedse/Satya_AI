import os
import sys
import time
import json
import uuid
import shutil
import copy
from datetime import datetime, timezone

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../src'))

from satya.core import storage

def setup_tasks(count=500):
    print(f"Setting up {count} tasks in {storage.TASKS_DIR}...")
    if os.path.exists(storage.TASKS_DIR):
        shutil.rmtree(storage.TASKS_DIR)
    os.makedirs(storage.TASKS_DIR, exist_ok=True)

    for i in range(count):
        task_id = str(uuid.uuid4())[:8]
        task = {
            "id": task_id,
            "title": f"Task {i}",
            "description": "A fairly typical task description with some text to make it realistic.",
            "status": "queued",
            "priority": "Medium",
            "assignee": "AgentX",
            "created_at": datetime.now(timezone.utc).isoformat() + "Z",
            "updated_at": datetime.now(timezone.utc).isoformat() + "Z",
            "audit_trail": [
                {"timestamp": datetime.now(timezone.utc).isoformat() + "Z", "action": "Created", "details": "Task created"}
            ]
        }
        storage.save_json(storage.get_task_path(task_id), task)

def benchmark_list_tasks(iterations=10):
    num_tasks = len([f for f in os.listdir(storage.TASKS_DIR) if f.endswith('.json')])
    print(f"Benchmarking list_tasks() with {num_tasks} tasks...")

    # Cold run
    # We explicitly invalidate any possible cache if it were there (though not yet implemented)
    if hasattr(storage, 'invalidate_cache'):
        storage.invalidate_cache()

    start = time.perf_counter()
    tasks = storage.list_tasks()
    end = time.perf_counter()
    cold_latency = (end - start) * 1000
    print(f"Cold read: {cold_latency:.2f}ms")

    # Warm runs
    latencies = []
    for i in range(iterations):
        start = time.perf_counter()
        tasks = storage.list_tasks()
        end = time.perf_counter()
        latencies.append((end - start) * 1000)

    avg_warm_latency = sum(latencies) / len(latencies)
    min_warm_latency = min(latencies)
    print(f"Warm read (avg of {iterations}): {avg_warm_latency:.2f}ms")
    print(f"Warm read (min): {min_warm_latency:.2f}ms")

    if cold_latency > 0:
        improvement = (1 - (avg_warm_latency / cold_latency)) * 100
        print(f"Potential improvement: {improvement:.1f}%")

    return cold_latency, avg_warm_latency

if __name__ == "__main__":
    setup_tasks(500)
    benchmark_list_tasks()
