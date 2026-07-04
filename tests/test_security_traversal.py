import os
import shutil
import pytest
from src.satya.core.tasks import Tasks, STATUS_IN_PROGRESS, STATUS_DONE
from src.satya.core.completion import CompletionChecker, CompletionCriteriaNotMet

@pytest.fixture
def temp_tasks_and_checker():
    repo_path = os.path.abspath("test_repo_security")
    os.makedirs(repo_path, exist_ok=True)

    import src.satya.core.storage as storage
    old_dir = storage.SATYA_DIR
    storage.SATYA_DIR = os.path.join(repo_path, "satya_data")
    storage.TASKS_DIR = os.path.join(storage.SATYA_DIR, "tasks")
    storage.TRUTH_DIR = os.path.join(storage.SATYA_DIR, "truth")
    storage.AGENTS_DIR = os.path.join(storage.SATYA_DIR, "agents")

    tasks = Tasks(repo_path)
    checker = CompletionChecker(repo_path)
    checker.tasks = tasks
    yield tasks, checker, repo_path

    shutil.rmtree(repo_path)
    storage.SATYA_DIR = old_dir
    storage.TASKS_DIR = os.path.join(storage.SATYA_DIR, "tasks")
    storage.TRUTH_DIR = os.path.join(storage.SATYA_DIR, "truth")
    storage.AGENTS_DIR = os.path.join(storage.SATYA_DIR, "agents")

def test_file_exists_path_traversal_blocked(temp_tasks_and_checker):
    tasks, checker, repo_path = temp_tasks_and_checker

    task = tasks.create_task("Security Test", "Testing path traversal")
    task_id = task["id"]

    # Try to check if /etc/passwd exists (it should on most linux systems)
    tasks.update_task(task_id, {
        "completion_criteria": {
            "type": "file_exists",
            "path": "/etc/passwd",
            "min_length_chars": 1
        }
    })

    tasks.update_task_status(task_id, STATUS_IN_PROGRESS)

    # This should now FAIL with CompletionCriteriaNotMet due to security error
    with pytest.raises(CompletionCriteriaNotMet, match="Security Error: Path /etc/passwd is outside the repository root."):
        checker.check(tasks.get_task(task_id))

def test_file_exists_internal_path_allowed(temp_tasks_and_checker):
    tasks, checker, repo_path = temp_tasks_and_checker

    internal_file = os.path.join(repo_path, "internal.txt")
    with open(internal_file, "w") as f:
        f.write("safe content")

    task = tasks.create_task("Security Test", "Testing internal path")
    task_id = task["id"]

    tasks.update_task(task_id, {
        "completion_criteria": {
            "type": "file_exists",
            "path": "internal.txt", # Relative path should be allowed as it resolves inside repo_path
            "min_length_chars": 1
        }
    })

    tasks.update_task_status(task_id, STATUS_IN_PROGRESS)

    # This should succeed
    assert checker.check(tasks.get_task(task_id)) == True
