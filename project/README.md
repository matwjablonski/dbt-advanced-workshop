# Retail data for the dbt workshop

This directory contains local source tables for the retail example used throughout the workshop. CSV files under `data/batches/` are version controlled. The `retail.duckdb` database is created locally and should not be committed.

## Setup

Python 3.10 or newer is required. Install `uv` before the workshop (`uv --version` should work). The target setup uses `uv` and Python 3.13. In `project/`, create an environment and install dependencies:

```bash
uv venv --python 3.13 .venv
source .venv/bin/activate
uv pip install -r requirements.txt
```

Complete this installation **before** Task 1A. In the active environment, check `python --version` and `dbt --version`. Resolve Python, `.venv` activation, or dependency problems before starting the exercise timer. Task 1A creates the profile, so its `dbt debug` connection check belongs in the exercise.

The script works regardless of the current directory, but the commands below assume you are in `project/`.

The versions in `requirements.txt` are the target for local exercises. Before the workshop, confirm installation and `dbt --version` on the trainer's machine; the local DuckDB profile does not validate BigQuery or Fabric syntax.

## Local checkpoints

After a major module, save **the database and dbt source files** together, for example:

```bash
python scripts/checkpoint.py save after-4c
```

Restoring replaces the local database, `models/`, `macros/`, `tests/`, `snapshots/`, `seeds/`, and project configuration with the saved state. Close dbt and other database connections first, then run:

```bash
python scripts/checkpoint.py restore after-4c --force
dbt parse --no-partial-parse --profiles-dir .
```

Saves live under ignored `.checkpoints/`. They exclude `.venv/` and `profiles.yml`; keep a working profile separately. A checkpoint is a local exercise copy, not a backup of production data.

`dbt_project.yml` and empty `models/` directories provide the exercise skeleton. `profiles.yml.example` shows the local profile. Copy it to `profiles.yml`, which Git ignores, and check the connection with `dbt debug --profiles-dir .`. Participants create source declarations and models during the tasks.

## Module 1

```bash
python scripts/data.py reset
python scripts/data.py apply 01-module-1
```

`reset` **deletes the local `retail.duckdb` file, including all models and snapshots in that database**, then creates empty tables in the `raw` schema. Use it at the start of the workshop or to restart the exercises.

`apply 01-module-1` loads the first batch into `raw.customers`, `raw.products`, `raw.orders`, `raw.order_items`, and `raw.payments`. The batch is applied in one transaction. Running it again changes nothing. If the batch files change after loading, the script reports an error and asks for `reset`.

To read rows from a source table or dbt model, provide its schema-qualified name:

```bash
python scripts/data.py read raw.orders
python scripts/data.py read main.fct_orders
```

`read` opens the existing database in read-only mode and prints column names and all rows. The second example works after building the `fct_orders` model.

| Table | Grain | Rows after first `apply` |
|---|---|---:|
| `raw.customers` | one customer | 2 |
| `raw.products` | one product | 3 |
| `raw.orders` | one order | 2 |
| `raw.order_items` | one order item | 3 |
| `raw.payments` | one payment transaction | 3 |

Order `101` has two items worth EUR 100 and EUR 50 and two payments. Order `102` has one item and one payment worth EUR 200. This lets you trace how joining tables at different grains multiplies rows. `orders.total_amount` is EUR 150 and EUR 200 respectively.

Later modules use the same database. Additional data batches go under `data/batches/` and are applied with `apply <batch-name>` at points specified by the tasks. The script loads records by primary key: a new key adds a row, and an existing key updates one. Do not run `reset` between steps that compare data before and after a change, such as snapshots.

## Module 2

Task 2 uses the same data and models as Task 1B; there is no new `apply`. Keep the database and profile from module 1. You will add an `ephemeral` model, inspect compiled SQL, and examine an error that appears only during execution. Restore the helper model's correct code at the end.

## Module 3

Keep the database and models after Task 2. First rebuild `fct_orders` as an `incremental` model with `--full-refresh` to establish a baseline of two orders. Then apply the next batch:

```bash
python scripts/data.py apply 02-module-3
```

The batch changes order `102` from `PAID` to `SHIPPED` and adds order `103` for EUR 80, with an item and payment. `orders.updated_at` changes for `102` and has a later value for `103`, so both rows should pass the model filter. After rerunning the mart, expect three orders and EUR 430. Repeating `apply 02-module-3` changes nothing; rerunning `dbt run` checks that the model does not create duplicates.

Task 3B uses the same data to compare `append` with `merge`. Restore `merge` and run `--full-refresh` afterward so the deliberate duplicate does not carry over to the next module.

## Module 4

After Task 3B, apply the batch containing a late correction to order `101`:

```bash
python scripts/data.py apply 03-module-4
```

The correction's `updated_at` is January 6 at 12:00, although `ingested_at` shows arrival on January 8 at 08:00. The mart already has order `103` with a newer `updated_at` of January 7 at 10:05. Task 4A shows why the original filter misses `101` and how a lookback works. Task 4B tests the risk of a target-side `incremental_predicates` range that is too narrow. Restore the correct model after each deliberate failure before continuing.

## Modules 5–12

Continue with the database repaired after Task 4C. Task 5 deliberately corrupts `main.fct_orders` and restores it with `--full-refresh`. Task 6 adds `daily_revenue`; Task 7 changes customer `1` in local `raw.customers` and creates a snapshot. Tasks 7C and 7D create a status seed and check mapping coverage; restore the correct CSV after the failure rehearsal. Do not run `reset` between tasks. Tasks 8–12 use these models and their graph. The `ci` target in Task 9 is a discussion plan because the starter only provides `dev`. Task 11B adds a local `ci` target to the ignored profile. Complete steps and expected results are in the task files under `../materials/tasks/`.

## Additional labs and module 13

Task 4C introduces a deliberate change in `raw.orders` outside the lookback and repairs one key. Its solution restores the source and mart before module 5. Task 7B demonstrates a customer state the snapshot never observed and finishes with current status `inactive`. Task 7D finishes with a loaded, correct seed and a passing test. Do not run `reset` between them.

After Task 12 apply the next batch:

```bash
python scripts/data.py apply 04-module-12
```

`raw.returns` then contains a completed EUR 30 return for order `102`, processed January 10, and a pending EUR 20 return. A fresh `reset` creates the empty table; `apply` also creates it for a database kept from day one, preserving existing models and snapshots. Task 12B compares order-date and processing-date allocation; module 13 reuses the batch for a unit test, `daily_revenue` versions, and a release check. Keep your models and tests in this project as you work through the tasks.

## Database for dbt

The local dbt profile points to `retail.duckdb`. dbt source declarations refer to the `raw` schema and tables listed above. `scripts/data.py` creates the input data; dbt builds models in the separate `main` schema.
