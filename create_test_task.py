import sys
import os

sys.path.insert(0, os.path.join(os.getcwd(), 'src'))
from satya.core import Tasks

tasks_manager = Tasks()
tasks_manager.create_task("Test Task", "This is a test task", "Jules", "High")
print("Task created.")
