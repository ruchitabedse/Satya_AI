import os
import shutil
import pytest
from src.satya.core.tasks import Tasks, STATUS_QUEUED, STATUS_IN_PROGRESS, STATUS_DONE, STATUS_FAILED

@pytest.fixture
def temp_tasks():
    repo_path = "test_repo"
    os.makedirs(repo_path, exist_ok=True)

    # Also set the SATYA_DIR globally for tests to mock storage
    import src.satya.core.storage as storage
    old_dir = storage.SATYA_DIR
    storage.SATYA_DIR = os.path.join(repo_path, "satya_data")
    storage.TASKS_DIR = os.path.join(storage.SATYA_DIR, "tasks")
    storage.TRUTH_DIR = os.path.join(storage.SATYA_DIR, "truth")
    storage.AGENTS_DIR = os.path.join(storage.SATYA_DIR, "agents")

    tasks = Tasks(repo_path)
    yield tasks, repo_path

    shutil.rmtree(repo_path)
    # Restore old storage
    storage.SATYA_DIR = old_dir
    storage.TASKS_DIR = os.path.join(storage.SATYA_DIR, "tasks")
    storage.TRUTH_DIR = os.path.join(storage.SATYA_DIR, "truth")
    storage.AGENTS_DIR = os.path.join(storage.SATYA_DIR, "agents")

def test_valid_transitions(temp_tasks):
    tasks, repo_path = temp_tasks
    task = tasks.create_task("Test", "Description")
    task_id = task["id"]

    # Create a dummy file in the repo_path
    test_file_rel = "test_pass.txt"
    test_file_abs = os.path.join(repo_path, test_file_rel)
    with open(test_file_abs, "w") as f:
        f.write("A" * 20)

    # Update to a completion criteria that will pass, so we can transition to done
    tasks.update_task(task_id, {
        "completion_criteria": {
            "type": "file_exists",
            "path": test_file_rel,
            "min_length_chars": 10
        }
    })

    # queued -> in_progress
    assert tasks.update_task_status(task_id, STATUS_IN_PROGRESS, "agent") == True
    updated_task = tasks.get_task(task_id)
    assert updated_task["status"] == STATUS_IN_PROGRESS
    assert updated_task["locked_by"] == "agent"
    assert updated_task["locked_at"] is not None

    # in_progress -> done
    assert tasks.update_task_status(task_id, STATUS_DONE, "agent") == True
    updated_task = tasks.get_task(task_id)
    assert updated_task["status"] == STATUS_DONE
    assert updated_task["completed_at"] is not None

def test_invalid_transitions_raise_exception(temp_tasks):
    tasks, repo_path = temp_tasks
    task = tasks.create_task("Test", "Description")
    task_id = task["id"]

    # Create a dummy file in the repo_path
    test_file_rel = "test_pass.txt"
    test_file_abs = os.path.join(repo_path, test_file_rel)
    with open(test_file_abs, "w") as f:
        f.write("A" * 20)

    tasks.update_task(task_id, {
        "completion_criteria": {
            "type": "file_exists",
            "path": test_file_rel,
            "min_length_chars": 10
        }
    })

    # queued -> done is invalid
    with pytest.raises(Exception, match="InvalidStatusTransition"):
        tasks.update_task_status(task_id, STATUS_DONE, "agent")

    # Valid transition to test more
    tasks.update_task_status(task_id, STATUS_IN_PROGRESS, "agent")
    tasks.update_task_status(task_id, STATUS_DONE, "agent")

    # done -> in_progress is invalid
    with pytest.raises(Exception, match="InvalidStatusTransition"):
        tasks.update_task_status(task_id, STATUS_IN_PROGRESS, "agent")

def test_lock_prevents_double_pickup(temp_tasks):
    tasks, repo_path = temp_tasks
    task = tasks.create_task("Test", "Description")
    task_id = task["id"]

    assert tasks.lock_task(task_id, "agent1") == True

    with pytest.raises(Exception, match="Task already locked by agent1"):
        tasks.lock_task(task_id, "agent2")

    assert tasks.unlock_task(task_id) == True
    assert tasks.lock_task(task_id, "agent2") == True

def test_completed_at_set_on_done(temp_tasks):
    tasks, repo_path = temp_tasks
    task = tasks.create_task("Test", "Description")
    task_id = task["id"]

    # Create a dummy file in the repo_path
    test_file_rel = "test_pass.txt"
    test_file_abs = os.path.join(repo_path, test_file_rel)
    with open(test_file_abs, "w") as f:
        f.write("A" * 20)

    tasks.update_task(task_id, {
        "completion_criteria": {
            "type": "file_exists",
            "path": test_file_rel,
            "min_length_chars": 10
        }
    })

    tasks.update_task_status(task_id, STATUS_IN_PROGRESS, "agent")
    task = tasks.get_task(task_id)
    assert task["completed_at"] is None

    tasks.update_task_status(task_id, STATUS_DONE, "agent")
    task = tasks.get_task(task_id)
    assert task["completed_at"] is not None
