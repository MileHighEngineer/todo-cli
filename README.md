# Task Manager CLI

A simple command-line task manager application written in Python.

## Features

- Add new tasks
- List all tasks
- Mark tasks as completed
- Delete tasks
- Persistent storage (saves to `tasks.json`)

## Requirements

- Python 3.6 or higher

## Installation

### Option 1: Using a Virtual Environment (Recommended)

Create and activate a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

Install the package in editable mode:

```bash
pip install -e .
```

This creates a `tasks` command you can use while the virtual environment is active.

### Option 2: Run Directly (No Installation)

You can also run the script directly without installation:

```bash
python task_manager.py add "Your task"
python task_manager.py list
```

## Usage

### Add a task
```bash
tasks add "Buy groceries"
tasks add "Finish project report"
```

### List all tasks
```bash
tasks list
```

### Complete a task
```bash
tasks complete 1
```

### Delete a task
```bash
tasks delete 2
```

### Show help
```bash
tasks help
```

## Example Session

```bash
$ tasks add "Buy groceries"
✓ Task added: Buy groceries

$ tasks add "Call dentist"
✓ Task added: Call dentist

$ tasks list

Your Tasks:
------------------------------------------------------------
[ ] 1. Buy groceries
[ ] 2. Call dentist
------------------------------------------------------------

$ tasks complete 1
✓ Task 1 marked as completed

$ tasks list

Your Tasks:
------------------------------------------------------------
[✓] 1. Buy groceries
[ ] 2. Call dentist
------------------------------------------------------------
```

## Development

### Running Tests

Install development dependencies:

```bash
pip install -e ".[dev]"
```

Run the test suite:

```bash
pytest
```

Run tests with verbose output:

```bash
pytest -v
```

Run tests with coverage:

```bash
pytest --cov=task_manager
```

## Data Storage

Tasks are stored in `tasks.json` in the current directory.
