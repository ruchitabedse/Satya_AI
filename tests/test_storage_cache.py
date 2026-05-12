import os
import shutil
import unittest
import json
import sys
import time

# Ensure src is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from satya.core.storage import save_json, load_json, list_tasks, _tasks_cache
import satya.core.storage as storage

class TestStorageCache(unittest.TestCase):
    def setUp(self):
        self.test_tasks_dir = os.path.abspath("test_tasks_cache")
        os.makedirs(self.test_tasks_dir, exist_ok=True)
        # Patch TASKS_DIR
        self.original_tasks_dir = storage.TASKS_DIR
        storage.TASKS_DIR = self.test_tasks_dir
        _tasks_cache.clear()

    def tearDown(self):
        storage.TASKS_DIR = self.original_tasks_dir
        if os.path.exists(self.test_tasks_dir):
            shutil.rmtree(self.test_tasks_dir)
        _tasks_cache.clear()

    def test_cache_invalidation_external_modify(self):
        filepath = os.path.join(self.test_tasks_dir, "task1.json")
        data = {"id": "task1", "title": "Original"}

        # Save and initial load (populates cache)
        save_json(filepath, data)
        list_tasks()

        self.assertIn(os.path.abspath(filepath), _tasks_cache)

        # Modify externally (bypass save_json)
        # Sleep to ensure mtime changes
        time.sleep(0.01)
        with open(filepath, 'w') as f:
            json.dump({"id": "task1", "title": "Modified"}, f)

        # Ensure mtime is different
        os.utime(filepath, (time.time() + 1, time.time() + 1))

        # list_tasks should detect mtime change and return new data
        tasks = list_tasks()
        self.assertEqual(len(tasks), 1)
        self.assertEqual(tasks[0]["title"], "Modified")

    def test_cache_pruning(self):
        filepath = os.path.join(self.test_tasks_dir, "task1.json")
        save_json(filepath, {"id": "task1"})
        list_tasks()

        self.assertIn(os.path.abspath(filepath), _tasks_cache)

        # Delete externally
        os.remove(filepath)

        # list_tasks should prune cache
        list_tasks()
        self.assertNotIn(os.path.abspath(filepath), _tasks_cache)

if __name__ == "__main__":
    unittest.main()
