import os
import shutil
import pytest
from src.satya.core.tasks import Tasks, STATUS_IN_PROGRESS, STATUS_DONE
from src.satya.core.completion import CompletionChecker, CompletionCriteriaNotMet

@pytest.fixture
def temp_env():
    repo_path = os.path.abspath("test_security_repo")
    os.makedirs(repo_path, exist_ok=True)

    # Create a secret file OUTSIDE the repo_path
    secret_file = os.path.join(os.path.dirname(repo_path), "outside_secret.txt")
    with open(secret_file, "w") as f:
        f.write("top secret content")

    import src.satya.core.storage as storage
    old_dir = storage.SATYA_DIR
    storage.SATYA_DIR = os.path.join(repo_path, "satya_data")
    storage.TASKS_DIR = os.path.join(storage.SATYA_DIR, "tasks")
    storage.TRUTH_DIR = os.path.join(storage.SATYA_DIR, "truth")
    storage.AGENTS_DIR = os.path.join(storage.SATYA_DIR, "agents")

    tasks = Tasks(repo_path)
    checker = CompletionChecker(repo_path)
    checker.tasks = tasks

    yield tasks, checker, repo_path, secret_file

    shutil.rmtree(repo_path)
    if os.path.exists(secret_file):
        os.remove(secret_file)
    storage.SATYA_DIR = old_dir
    storage.TASKS_DIR = os.path.join(storage.SATYA_DIR, "tasks")
    storage.TRUTH_DIR = os.path.join(storage.SATYA_DIR, "truth")
    storage.AGENTS_DIR = os.path.join(storage.SATYA_DIR, "agents")

def test_file_exists_path_traversal_blocked(temp_env):
    tasks, checker, repo_path, secret_file = temp_env

    # Use absolute path to the secret file which is outside repo_path
    traversal_path = secret_file

    task = tasks.create_task("Security Task", "Testing path traversal")
    task_id = task["id"]

    tasks.update_task(task_id, {
        "completion_criteria": {
            "type": "file_exists",
            "path": traversal_path,
            "min_length_chars": 1
        }
    })

    tasks.update_task_status(task_id, STATUS_IN_PROGRESS)
    task_data = tasks.get_task(task_id)

    # Verify that the file exists and is indeed outside repo_path
    assert os.path.exists(secret_file)
    assert not os.path.commonpath([repo_path, secret_file]) == repo_path

    # This should RAISE CompletionCriteriaNotMet after the fix.
    with pytest.raises(CompletionCriteriaNotMet, match="outside the repository"):
        checker.check(task_data)
