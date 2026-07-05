import os
import shutil
import pytest
from src.satya.core.tasks import Tasks, STATUS_IN_PROGRESS, STATUS_DONE
from src.satya.core.completion import CompletionChecker, CompletionCriteriaNotMet

@pytest.fixture
def temp_tasks_and_checker():
    repo_path = "test_repo_traversal"
    os.makedirs(repo_path, exist_ok=True)

    import src.satya.core.storage as storage
    old_dir = storage.SATYA_DIR
    storage.SATYA_DIR = os.path.join(repo_path, "satya_data")
    storage.TASKS_DIR = os.path.join(storage.SATYA_DIR, "tasks")
    storage.TRUTH_DIR = os.path.join(storage.SATYA_DIR, "truth")
    storage.AGENTS_DIR = os.path.join(storage.SATYA_DIR, "agents")

    tasks = Tasks(repo_path)
    checker = CompletionChecker(repo_path)
    # mock tasks instance inside checker to point to the temp tasks
    checker.tasks = tasks
    yield tasks, checker, repo_path

    shutil.rmtree(repo_path)
    storage.SATYA_DIR = old_dir
    storage.TASKS_DIR = os.path.join(storage.SATYA_DIR, "tasks")
    storage.TRUTH_DIR = os.path.join(storage.SATYA_DIR, "truth")
    storage.AGENTS_DIR = os.path.join(storage.SATYA_DIR, "agents")

def test_file_exists_traversal(temp_tasks_and_checker):
    tasks, checker, repo_path = temp_tasks_and_checker

    # Target a sensitive file outside the repo
    target_file = "/etc/passwd"

    if not os.path.exists(target_file):
        pytest.skip(f"{target_file} does not exist in this environment")

    task = tasks.create_task("Traversal Test", "Desc")
    task_id = task["id"]

    tasks.update_task(task_id, {
        "completion_criteria": {
            "type": "file_exists",
            "path": target_file,
            "min_length_chars": 1
        }
    })

    tasks.update_task_status(task_id, STATUS_IN_PROGRESS)

    # Currently, this will NOT raise a security error, which is the vulnerability
    # It might even return True if /etc/passwd exists and is > 1 byte
    task_data = tasks.get_task(task_id)

    # This should now raise a CompletionCriteriaNotMet with a security error message
    with pytest.raises(CompletionCriteriaNotMet, match="Security Error: Path.*is outside the repository root"):
        checker.check(task_data)

    print("\n[VERIFIED] Path traversal blocked successfully.")
