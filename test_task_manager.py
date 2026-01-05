"""
Test suite for Task Manager CLI
"""

import json
import os
import pytest
import tempfile
from task_manager import TaskManager


@pytest.fixture
def temp_task_file():
    """Create a temporary task file for testing"""
    fd, path = tempfile.mkstemp(suffix='.json')
    os.close(fd)
    yield path
    # Cleanup after test
    if os.path.exists(path):
        os.remove(path)


@pytest.fixture
def task_manager(temp_task_file):
    """Create a TaskManager instance with a temporary file"""
    return TaskManager(filename=temp_task_file)


def test_add_task(task_manager):
    """Test adding a new task"""
    task_manager.add_task("Test task 1")
    assert len(task_manager.tasks) == 1
    assert task_manager.tasks[0]["description"] == "Test task 1"
    assert task_manager.tasks[0]["completed"] is False
    assert task_manager.tasks[0]["id"] == 1


def test_add_multiple_tasks(task_manager):
    """Test adding multiple tasks"""
    task_manager.add_task("Task 1")
    task_manager.add_task("Task 2")
    task_manager.add_task("Task 3")
    assert len(task_manager.tasks) == 3
    assert task_manager.tasks[0]["id"] == 1
    assert task_manager.tasks[1]["id"] == 2
    assert task_manager.tasks[2]["id"] == 3


def test_complete_task(task_manager):
    """Test marking a task as completed"""
    task_manager.add_task("Test task")
    task_manager.complete_task(1)
    assert task_manager.tasks[0]["completed"] is True


def test_complete_nonexistent_task(task_manager, capsys):
    """Test completing a task that doesn't exist"""
    task_manager.complete_task(999)
    captured = capsys.readouterr()
    assert "Task 999 not found" in captured.out


def test_delete_task(task_manager):
    """Test deleting a task"""
    task_manager.add_task("Task 1")
    task_manager.add_task("Task 2")
    task_manager.delete_task(1)
    assert len(task_manager.tasks) == 1
    assert task_manager.tasks[0]["description"] == "Task 2"
    assert task_manager.tasks[0]["id"] == 1  # ID should be re-indexed


def test_delete_nonexistent_task(task_manager, capsys):
    """Test deleting a task that doesn't exist"""
    task_manager.delete_task(999)
    captured = capsys.readouterr()
    assert "Task 999 not found" in captured.out


def test_list_tasks_empty(task_manager, capsys):
    """Test listing tasks when there are none"""
    task_manager.list_tasks()
    captured = capsys.readouterr()
    assert "No tasks found" in captured.out


def test_list_tasks_with_data(task_manager, capsys):
    """Test listing tasks with data"""
    task_manager.add_task("Task 1")
    task_manager.add_task("Task 2")
    task_manager.complete_task(1)

    # Clear previous output
    capsys.readouterr()

    task_manager.list_tasks()
    captured = capsys.readouterr()
    assert "Task 1" in captured.out
    assert "Task 2" in captured.out
    assert "[✓]" in captured.out  # Completed task
    assert "[ ]" in captured.out  # Incomplete task


def test_persistence(temp_task_file):
    """Test that tasks are saved and loaded correctly"""
    # Create first manager and add tasks
    tm1 = TaskManager(filename=temp_task_file)
    tm1.add_task("Persistent task 1")
    tm1.add_task("Persistent task 2")
    tm1.complete_task(1)

    # Create second manager and verify data persists
    tm2 = TaskManager(filename=temp_task_file)
    assert len(tm2.tasks) == 2
    assert tm2.tasks[0]["description"] == "Persistent task 1"
    assert tm2.tasks[0]["completed"] is True
    assert tm2.tasks[1]["description"] == "Persistent task 2"
    assert tm2.tasks[1]["completed"] is False


def test_load_corrupted_file(temp_task_file):
    """Test loading a corrupted JSON file"""
    # Write invalid JSON
    with open(temp_task_file, 'w') as f:
        f.write("not valid json{{{")

    # Should return empty list instead of crashing
    tm = TaskManager(filename=temp_task_file)
    assert tm.tasks == []


def test_task_has_created_at(task_manager):
    """Test that tasks have a created_at timestamp"""
    task_manager.add_task("Test task")
    assert "created_at" in task_manager.tasks[0]
    assert task_manager.tasks[0]["created_at"] is not None


def test_delete_reindexing(task_manager):
    """Test that task IDs are properly re-indexed after deletion"""
    task_manager.add_task("Task 1")
    task_manager.add_task("Task 2")
    task_manager.add_task("Task 3")

    # Delete middle task
    task_manager.delete_task(2)

    # Check IDs are sequential
    assert task_manager.tasks[0]["id"] == 1
    assert task_manager.tasks[1]["id"] == 2
    assert task_manager.tasks[0]["description"] == "Task 1"
    assert task_manager.tasks[1]["description"] == "Task 3"
