import os
import shutil
import unittest
import json
import sys
import time
from datetime import datetime, timezone

# Ensure src is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from satya.core import storage

class TestStorageCache(unittest.TestCase):
    def setUp(self):
        self.test_dir = "test_cache_dir"
        os.makedirs(self.test_dir, exist_ok=True)
        self.old_tasks_dir = storage.TASKS_DIR
        storage.TASKS_DIR = os.path.join(self.test_dir, "tasks")
        os.makedirs(storage.TASKS_DIR, exist_ok=True)
        # Clear global cache before each test
        storage._tasks_cache.clear()

    def tearDown(self):
        storage.TASKS_DIR = self.old_tasks_dir
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)

    def test_cache_population(self):
        task_id = "task1"
        task_data = {"id": task_id, "title": "Task 1"}
        filepath = os.path.join(storage.TASKS_DIR, f"{task_id}.json")
        with open(filepath, "w") as f:
            json.dump(task_data, f)

        # First call - populates cache
        tasks = storage.list_tasks()
        self.assertEqual(len(tasks), 1)
        self.assertEqual(tasks[0]["id"], task_id)
        self.assertIn(filepath, storage._tasks_cache)

    def test_cache_update_on_mtime_change(self):
        task_id = "task1"
        task_data = {"id": task_id, "title": "Original Title"}
        filepath = os.path.join(storage.TASKS_DIR, f"{task_id}.json")
        with open(filepath, "w") as f:
            json.dump(task_data, f)

        storage.list_tasks()
        cached_mtime = storage._tasks_cache[filepath][1]

        # Wait a bit to ensure mtime change is detectable
        time.sleep(0.1)

        # Update file
        task_data["title"] = "Updated Title"
        with open(filepath, "w") as f:
            json.dump(task_data, f)

        # Force mtime update if it happened too fast
        os.utime(filepath, (time.time() + 1, time.time() + 1))

        tasks = storage.list_tasks()
        self.assertEqual(len(tasks), 1)
        self.assertEqual(tasks[0]["title"], "Updated Title")
        self.assertGreater(storage._tasks_cache[filepath][1], cached_mtime)

    def test_cache_pruning_on_delete(self):
        task_id = "task1"
        filepath = os.path.join(storage.TASKS_DIR, f"{task_id}.json")
        with open(filepath, "w") as f:
            json.dump({"id": task_id}, f)

        storage.list_tasks()
        self.assertIn(filepath, storage._tasks_cache)

        os.remove(filepath)
        tasks = storage.list_tasks()
        self.assertEqual(len(tasks), 0)
        self.assertNotIn(filepath, storage._tasks_cache)

    def test_deep_copy_safety(self):
        task_id = "task1"
        task_data = {"id": task_id, "meta": {"owner": "Alice"}}
        filepath = os.path.join(storage.TASKS_DIR, f"{task_id}.json")
        with open(filepath, "w") as f:
            json.dump(task_data, f)

        tasks = storage.list_tasks()
        # Modify the returned object
        tasks[0]["meta"]["owner"] = "Bob"

        # Fetch again
        tasks_second = storage.list_tasks()
        self.assertEqual(tasks_second[0]["meta"]["owner"], "Alice", "Cache was mutated!")

if __name__ == "__main__":
    unittest.main()
