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
                    return json.load(f)
            except json.JSONDecodeError:
                return []
        return []

    def save_tasks(self):
        """Save tasks to JSON file"""
        with open(self.filename, 'w') as f:
            json.dump(self.tasks, f, indent=2)

    def add_task(self, description):
        """Add a new task"""
        task = {
            "id": len(self.tasks) + 1,
            "description": description,
            "completed": False,
            "created_at": datetime.now().isoformat()
        }
        self.tasks.append(task)
        self.save_tasks()
        print(f"✓ Task added: {description}")

    def list_tasks(self):
        """List all tasks"""
        if not self.tasks:
            print("No tasks found. Add one with: tasks add 'Your task'")
            return

        print("\nYour Tasks:")
        print("-" * 60)
        for task in self.tasks:
            status = "✓" if task["completed"] else " "
            print(f"[{status}] {task['id']}. {task['description']}")
        print("-" * 60)

    def complete_task(self, task_id):
        """Mark a task as completed"""
        for task in self.tasks:
            if task["id"] == task_id:
                task["completed"] = True
                self.save_tasks()
                print(f"✓ Task {task_id} marked as completed")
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
    tasks add <description>    Add a new task
    tasks list                 List all tasks
    tasks complete <id>        Mark task as completed
    tasks delete <id>          Delete a task
    tasks help                 Show this help message

Examples:
    tasks add "Buy groceries"
    tasks list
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
            print("Usage: tasks add 'Your task description'")
            return
        description = " ".join(sys.argv[2:])
        tm.add_task(description)

    elif command == "list":
        tm.list_tasks()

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
