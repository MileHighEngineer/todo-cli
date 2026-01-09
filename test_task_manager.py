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


# Priority Feature Tests

def test_add_task_with_default_priority(task_manager):
    """Test that new tasks have medium priority by default"""
    task_manager.add_task("Test task")
    assert task_manager.tasks[0]["priority"] == "medium"


def test_add_task_with_high_priority(task_manager):
    """Test adding a task with high priority"""
    task_manager.add_task("Urgent task", priority="high")
    assert task_manager.tasks[0]["priority"] == "high"


def test_add_task_with_low_priority(task_manager):
    """Test adding a task with low priority"""
    task_manager.add_task("Low priority task", priority="low")
    assert task_manager.tasks[0]["priority"] == "low"


def test_add_task_with_invalid_priority(task_manager, capsys):
    """Test adding a task with invalid priority"""
    task_manager.add_task("Test task", priority="urgent")
    captured = capsys.readouterr()
    assert "Invalid priority" in captured.out
    assert len(task_manager.tasks) == 0  # Task should not be added


def test_add_task_priority_case_insensitive(task_manager):
    """Test that priority is case-insensitive"""
    task_manager.add_task("Task 1", priority="HIGH")
    assert task_manager.tasks[0]["priority"] == "high"


def test_set_priority(task_manager):
    """Test updating task priority"""
    task_manager.add_task("Test task")
    task_manager.set_priority(1, "high")
    assert task_manager.tasks[0]["priority"] == "high"


def test_set_priority_nonexistent_task(task_manager, capsys):
    """Test setting priority for non-existent task"""
    task_manager.set_priority(999, "high")
    captured = capsys.readouterr()
    assert "Task 999 not found" in captured.out


def test_set_priority_invalid_value(task_manager, capsys):
    """Test setting invalid priority"""
    task_manager.add_task("Test task")
    task_manager.set_priority(1, "urgent")
    captured = capsys.readouterr()
    assert "Invalid priority" in captured.out
    # Task should still have default priority
    assert task_manager.tasks[0]["priority"] == "medium"


def test_list_tasks_sorted_by_priority(task_manager, capsys):
    """Test that tasks are sorted by priority"""
    task_manager.add_task("Low task", priority="low")
    task_manager.add_task("High task", priority="high")
    task_manager.add_task("Medium task", priority="medium")

    capsys.readouterr()  # Clear previous output
    task_manager.list_tasks()
    captured = capsys.readouterr()

    # High priority should appear first
    high_pos = captured.out.find("High task")
    medium_pos = captured.out.find("Medium task")
    low_pos = captured.out.find("Low task")

    assert high_pos < medium_pos < low_pos


def test_list_tasks_filter_by_priority(task_manager, capsys):
    """Test filtering tasks by priority"""
    task_manager.add_task("High task", priority="high")
    task_manager.add_task("Low task", priority="low")

    capsys.readouterr()
    task_manager.list_tasks(priority_filter="high")
    captured = capsys.readouterr()

    assert "High task" in captured.out
    assert "Low task" not in captured.out


def test_list_tasks_filter_invalid_priority(task_manager, capsys):
    """Test filtering with invalid priority"""
    task_manager.add_task("Test task")
    task_manager.list_tasks(priority_filter="urgent")
    captured = capsys.readouterr()
    assert "Invalid priority" in captured.out


def test_list_tasks_filter_no_matches(task_manager, capsys):
    """Test filtering when no tasks match"""
    task_manager.add_task("Low task", priority="low")
    task_manager.list_tasks(priority_filter="high")
    captured = capsys.readouterr()
    assert "No tasks found with priority" in captured.out


def test_load_tasks_without_priority(temp_task_file):
    """Test loading tasks from old format (without priority field)"""
    import json
    # Create old format tasks.json
    old_tasks = [
        {
            "id": 1,
            "description": "Old task",
            "completed": False,
            "created_at": "2026-01-05T12:00:00"
        }
    ]
    with open(temp_task_file, 'w') as f:
        json.dump(old_tasks, f)

    # Load with TaskManager
    tm = TaskManager(filename=temp_task_file)

    # Should have default priority
    assert tm.tasks[0]["priority"] == "medium"


def test_persistence_with_priority(temp_task_file):
    """Test that priority persists across sessions"""
    tm1 = TaskManager(filename=temp_task_file)
    tm1.add_task("High priority task", priority="high")

    tm2 = TaskManager(filename=temp_task_file)
    assert tm2.tasks[0]["priority"] == "high"


def test_validate_priority_success(task_manager):
    """Test priority validation with valid values"""
    assert task_manager.validate_priority("high") == "high"
    assert task_manager.validate_priority("HIGH") == "high"
    assert task_manager.validate_priority("  Medium  ") == "medium"


def test_validate_priority_failure(task_manager):
    """Test priority validation with invalid values"""
    import pytest
    with pytest.raises(ValueError):
        task_manager.validate_priority("urgent")
    with pytest.raises(ValueError):
        task_manager.validate_priority(123)
    with pytest.raises(ValueError):
        task_manager.validate_priority("")
