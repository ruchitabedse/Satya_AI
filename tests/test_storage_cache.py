import os
import time
import json
from satya.core import storage

def test_cache_functionality(tmp_path, monkeypatch):
    # Setup temp directories
    tasks_dir = tmp_path / "tasks"
    tasks_dir.mkdir()
    monkeypatch.setattr(storage, "TASKS_DIR", str(tasks_dir))
    monkeypatch.setattr(storage, "_json_cache", {})

    task_id = "test_task"
    filepath = storage.get_task_path(task_id)
    data = {"id": task_id, "status": "queued"}

    # 1. Save and verify cache update
    storage.save_json(filepath, data)
    assert filepath in storage._json_cache
    cached_data = storage._json_cache[filepath]["data"]
    assert cached_data == data

    # 2. Verify deepcopy (mutation of original doesn't affect cache)
    data["status"] = "mutated"
    assert storage._json_cache[filepath]["data"]["status"] == "queued"

    # 3. Load and verify cache hit
    loaded_data = storage.load_json(filepath)
    assert loaded_data == {"id": task_id, "status": "queued"}

    # Verify mutation of loaded data doesn't affect cache
    loaded_data["status"] = "mutated_load"
    assert storage._json_cache[filepath]["data"]["status"] == "queued"

    # 4. Manual file update (simulating external update)
    # Need to wait a bit to ensure mtime changes on some systems
    time.sleep(0.1)
    with open(filepath, 'w') as f:
        json.dump({"id": task_id, "status": "external"}, f)

    # Now load_json should see new mtime and reload
    new_data = storage.load_json(filepath)
    assert new_data["status"] == "external"
    assert storage._json_cache[filepath]["data"]["status"] == "external"

    # 5. Delete and verify cache invalidation
    storage.delete_task_file(task_id)
    assert filepath not in storage._json_cache
