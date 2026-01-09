#!/usr/bin/env python3
"""
Simple Task Manager CLI Application
"""

import json
import os
import sys
from datetime import datetime


class TaskManager:
    def __init__(self, filename="tasks.json"):
        self.filename = filename
        self.tasks = self.load_tasks()

    def load_tasks(self):
        """Load tasks from JSON file"""
        if os.path.exists(self.filename):
            try:
                with open(self.filename, 'r') as f:
                    tasks = json.load(f)
                    # Migration: add default priority to existing tasks
                    for task in tasks:
                        if 'priority' not in task:
                            task['priority'] = 'medium'
                    return tasks
            except json.JSONDecodeError:
                return []
        return []

    def save_tasks(self):
        """Save tasks to JSON file"""
        with open(self.filename, 'w') as f:
            json.dump(self.tasks, f, indent=2)

    def validate_priority(self, priority):
        """Validate and normalize priority value"""
        if not isinstance(priority, str):
            raise ValueError("Priority must be a string")

        priority_normalized = priority.lower().strip()

        if priority_normalized not in ["high", "medium", "low"]:
            raise ValueError(
                f"Invalid priority '{priority}'. "
                f"Must be one of: high, medium, low"
            )

        return priority_normalized

    def add_task(self, description, priority="medium"):
        """Add a new task"""
        try:
            priority = self.validate_priority(priority)
        except ValueError as e:
            print(f"✗ Error: {e}")
            return

        task = {
            "id": len(self.tasks) + 1,
            "description": description,
            "completed": False,
            "created_at": datetime.now().isoformat(),
            "priority": priority
        }
        self.tasks.append(task)
        self.save_tasks()
        print(f"✓ Task added: {description} [Priority: {priority.upper()}]")

    def list_tasks(self, priority_filter=None):
        """List all tasks, optionally filtered by priority"""
        if not self.tasks:
            print("No tasks found. Add one with: tasks add 'Your task'")
            return

        # Filter by priority if specified
        tasks_to_display = self.tasks
        if priority_filter:
            try:
                priority_filter = self.validate_priority(priority_filter)
            except ValueError as e:
                print(f"✗ Error: {e}")
                return

            tasks_to_display = [t for t in self.tasks if t.get("priority", "medium") == priority_filter]

            if not tasks_to_display:
                print(f"No tasks found with priority: {priority_filter}")
                return

        # Sort by priority (high > medium > low)
        priority_order = {"high": 0, "medium": 1, "low": 2}
        sorted_tasks = sorted(tasks_to_display,
                             key=lambda t: priority_order.get(t.get("priority", "medium"), 1))

        print("\nYour Tasks:")
        print("-" * 70)
        for task in sorted_tasks:
            status = "✓" if task["completed"] else " "
            priority = task.get("priority", "medium").upper()
            print(f"[{status}] {task['id']}. [{priority}] {task['description']}")
        print("-" * 70)

    def complete_task(self, task_id):
        """Mark a task as completed"""
        for task in self.tasks:
            if task["id"] == task_id:
                task["completed"] = True
                self.save_tasks()
                print(f"✓ Task {task_id} marked as completed")
                return
        print(f"✗ Task {task_id} not found")

    def set_priority(self, task_id, priority):
        """Update the priority of an existing task"""
        try:
            priority = self.validate_priority(priority)
        except ValueError as e:
            print(f"✗ Error: {e}")
            return

        for task in self.tasks:
            if task["id"] == task_id:
                task["priority"] = priority
                self.save_tasks()
                print(f"✓ Task {task_id} priority updated to: {priority.upper()}")
                return
        print(f"✗ Task {task_id} not found")

    def delete_task(self, task_id):
        """Delete a task"""
        for i, task in enumerate(self.tasks):
            if task["id"] == task_id:
                deleted_task = self.tasks.pop(i)
                # Re-index remaining tasks
                for j, t in enumerate(self.tasks):
                    t["id"] = j + 1
                self.save_tasks()
                print(f"✓ Task deleted: {deleted_task['description']}")
                return
        print(f"✗ Task {task_id} not found")


def print_help():
    """Print usage instructions"""
    print("""
Task Manager - Simple CLI Todo List

Usage:
    tasks add <description> [--priority <level>]    Add a new task
    tasks list [--priority <level>]                 List all tasks (or filter by priority)
    tasks priority <id> <level>                     Update task priority
    tasks complete <id>                             Mark task as completed
    tasks delete <id>                               Delete a task
    tasks help                                      Show this help message

Priority Levels:
    high, medium, low (case-insensitive)

Examples:
    tasks add "Buy groceries"
    tasks add "Fix critical bug" --priority high
    tasks add "Clean desk" -p low
    tasks list
    tasks list --priority high
    tasks priority 1 high
    tasks complete 1
    tasks delete 2
""")


def main():
    if len(sys.argv) < 2:
        print_help()
        return

    command = sys.argv[1].lower()
    tm = TaskManager()

    if command == "add":
        if len(sys.argv) < 3:
            print("✗ Error: Please provide a task description")
            print("Usage: tasks add 'Your task description' [--priority <level>]")
            return

        # Parse arguments for description and priority
        args = sys.argv[2:]
        priority = "medium"
        description_parts = []

        i = 0
        while i < len(args):
            if args[i] in ["--priority", "-p"]:
                if i + 1 < len(args):
                    priority = args[i + 1].lower()
                    i += 2
                else:
                    print("✗ Error: --priority requires a value")
                    return
            else:
                description_parts.append(args[i])
                i += 1

        if not description_parts:
            print("✗ Error: Please provide a task description")
            return

        description = " ".join(description_parts)
        tm.add_task(description, priority)

    elif command == "list":
        priority_filter = None
        if len(sys.argv) >= 3 and sys.argv[2] in ["--priority", "-p"]:
            if len(sys.argv) >= 4:
                priority_filter = sys.argv[3].lower()
            else:
                print("✗ Error: --priority requires a value")
                return
        tm.list_tasks(priority_filter=priority_filter)

    elif command == "complete":
        if len(sys.argv) < 3:
            print("✗ Error: Please provide a task ID")
            print("Usage: tasks complete <id>")
            return
        try:
            task_id = int(sys.argv[2])
            tm.complete_task(task_id)
        except ValueError:
            print("✗ Error: Task ID must be a number")

    elif command == "priority":
        if len(sys.argv) < 4:
            print("✗ Error: Please provide task ID and priority level")
            print("Usage: tasks priority <id> <level>")
            return
        try:
            task_id = int(sys.argv[2])
            priority = sys.argv[3].lower()
            tm.set_priority(task_id, priority)
        except ValueError as e:
            print(f"✗ Error: {e}")

    elif command == "delete":
        if len(sys.argv) < 3:
            print("✗ Error: Please provide a task ID")
            print("Usage: tasks delete <id>")
            return
        try:
            task_id = int(sys.argv[2])
            tm.delete_task(task_id)
        except ValueError:
            print("✗ Error: Task ID must be a number")

    elif command == "help":
        print_help()

    else:
        print(f"✗ Unknown command: {command}")
        print_help()


if __name__ == "__main__":
    main()
