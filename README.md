# Advanced dbt workshop — participant repository

This repository is the starting point for the workshop. It contains four retail
data batches and an unfinished dbt project. Build the models yourself as you
work through the tasks; trainer solutions are not included.

## Contents

- [`project/`](project/README.md): setup instructions, data, and dbt starter.
- [`materials/case-studies.md`](materials/case-studies.md): eight workshop case discussions, with team prompts and links to the published sources.
- [`materials/participant-scenarios.md`](materials/participant-scenarios.md): participant paths through the tasks, with evidence and handoff checks.
- [`materials/participant-commands.md`](materials/participant-commands.md): commands and local scripts to run at each exercise checkpoint.
- [`materials/tasks/`](materials/tasks/): workshop tasks in presentation order:
  [1A](materials/tasks/1a.md) → [1B](materials/tasks/1b.md) → [2](materials/tasks/2.md) → [3](materials/tasks/3.md) → [3B](materials/tasks/3b.md) → [4A](materials/tasks/4a.md) → [4B](materials/tasks/4b.md) → [4C](materials/tasks/4c.md) → [5](materials/tasks/5.md) → [6](materials/tasks/6.md) →
  [7](materials/tasks/7.md) → [7B](materials/tasks/7b.md) → [7C](materials/tasks/7c.md) → [7D](materials/tasks/7d.md) → [8](materials/tasks/8.md) → [9](materials/tasks/9.md) → [10](materials/tasks/10.md) → [11](materials/tasks/11.md) → [11B](materials/tasks/11b.md) → [12](materials/tasks/12.md) → [12B](materials/tasks/12b.md) →
  [13A](materials/tasks/13a.md) → [13B](materials/tasks/13b.md) → [13C](materials/tasks/13c.md) → [13D](materials/tasks/13d.md).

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
the same local database through the workshop; do not run `reset` between tasks.

The data files contain numeric amounts without a currency column. In this
workshop, all illustrated monetary amounts are in EUR.
