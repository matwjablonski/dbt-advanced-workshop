# Advanced dbt workshop — participant repository

This repository is the starting point for the workshop. It contains three retail
data batches and an unfinished dbt project. Build the models yourself as you
work through the tasks; trainer solutions are not included.

## Contents

- [`project/`](project/README.md): setup instructions, data, and dbt starter.
- [`materials/tasks/`](materials/tasks/): workshop tasks in order:
  [1A](materials/tasks/1a.md) → [1B](materials/tasks/1b.md) →
  [2](materials/tasks/2.md) → [3](materials/tasks/3.md) →
  [3B](materials/tasks/3b.md) → [4A](materials/tasks/4a.md) →
  [4B](materials/tasks/4b.md).

## Start here

Install `uv` and Python 3.13, then run these commands from `project/`:

```bash
cd project
uv venv --python 3.13 .venv
source .venv/bin/activate
uv pip install -r requirements.txt
```

Continue with [Task 1A](materials/tasks/1a.md). It asks you to run
`python scripts/data.py reset` and `python scripts/data.py apply 01-module-1`.
The starter does not contain a preloaded database or completed models. Keep
the same local database for Tasks 1B through 4B; do not run `reset` between them.

The data files contain numeric amounts without a currency column. In this
workshop, all illustrated monetary amounts are in EUR.
