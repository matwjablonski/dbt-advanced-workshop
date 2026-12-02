# Commands for the Advanced dbt workshop

Run these commands **from `project/`**, with the environment from [project setup](../project/README.md) activated. Follow the [participant paths](participant-scenarios.md) and [task files](tasks/) in order. **Run each command at the point stated, after making the model or data edit in the task; do not paste a whole module as one script.** A deliberately failing command is expected to return a nonzero exit code. Stop, inspect it, and perform the task's repair before continuing.

The repository already provides `scripts/data.py` for local input batches and `scripts/checkpoint.py` for optional local checkpoints. There is no script that can safely perform the entire workshop: several tasks require you to predict an outcome, edit SQL or YAML, inspect a failure, and choose a repair. Commands below give the repeatable execution steps without filling in those decisions.

## Setup and Task 1A

Complete the installation from `project/README.md` before the exercise. In `project/`, Task 1A starts with:

```bash
python scripts/data.py reset
python scripts/data.py apply 01-module-1
if [ ! -e profiles.yml ]; then
  cp profiles.yml.example profiles.yml
fi
# Configure the profile, model defaults, and five source declarations first.
dbt debug --profiles-dir .
dbt ls --resource-type source --profiles-dir .
```

`reset` deletes the local DuckDB database. Run it at the **start only**; later tasks reuse that database. If you already have a working `profiles.yml`, preserve its local settings rather than copying the example again.

## Tasks 1B–2: build and inspect SQL

After creating the models for [Task 1B](tasks/1b.md):

```bash
dbt ls --select '+fct_orders' --profiles-dir .
dbt run --select '+fct_orders' --profiles-dir .
python scripts/data.py read main.fct_orders
```

After adding the `ephemeral` helper and changing the mart's reference in [Task 2](tasks/2.md):

```bash
dbt compile --select fct_orders --profiles-dir .
dbt run --select fct_orders --profiles-dir .
python scripts/data.py read main.fct_orders
```

Inspect `target/compiled/` and `target/run/` after these commands. Repeat `dbt compile` and `dbt run` after introducing the requested bad column, then restore the column and rerun `dbt run`. The deliberate run failure is the observation; do not carry the bad column into Task 3.

## Tasks 3–3B: incremental writes

After changing `fct_orders` to incremental in [Task 3](tasks/3.md), establish the baseline, apply the batch, and check a second run with no new source data:

```bash
dbt run --select fct_orders --full-refresh --profiles-dir .
python scripts/data.py read main.fct_orders
python scripts/data.py apply 02-module-3
dbt run --select fct_orders --profiles-dir .
python scripts/data.py read main.fct_orders
dbt run --select fct_orders --profiles-dir .
python scripts/data.py read main.fct_orders
```

In [Task 3B](tasks/3b.md), change the strategy to `append` **before** the next run. After inspecting the repeated row, restore `merge` **before** the full refresh:

```bash
dbt run --select fct_orders --profiles-dir .
python scripts/data.py read main.fct_orders
# Restore merge in the model first.
dbt run --select fct_orders --full-refresh --profiles-dir .
python scripts/data.py read main.fct_orders
```

## Tasks 4A–4C: late data and matching

For [Task 4A](tasks/4a.md), apply the correction and run the old filter before changing it. Then run the lookback version twice:

```bash
python scripts/data.py apply 03-module-4
python scripts/data.py read raw.orders
dbt run --select fct_orders --profiles-dir .
python scripts/data.py read main.fct_orders
# Add the two-day lookback in the model.
dbt run --select fct_orders --profiles-dir .
python scripts/data.py read main.fct_orders
dbt run --select fct_orders --profiles-dir .
python scripts/data.py read main.fct_orders
```

For [Task 4B](tasks/4b.md), add the target-side predicate first, run and inspect the duplicate, then remove the predicate before repairing the mart:

```bash
dbt run --select fct_orders --profiles-dir .
python scripts/data.py read main.fct_orders
# Remove the target-side predicate from the model.
dbt run --select fct_orders --full-refresh --profiles-dir .
python scripts/data.py read main.fct_orders
```

For [Task 4C](tasks/4c.md), record source and mart values before the local source edit, then run the ordinary path to observe its limit:

```bash
python scripts/data.py read raw.orders
python scripts/data.py read main.fct_orders
# Make only the specified local change to order 102.
dbt run --select fct_orders --profiles-dir .
python scripts/data.py read main.fct_orders
```

The **key-scoped backfill invocation is part of Task 4C**: write it down with the SQL or variable you chose, run it for order `102`, restore the source values, and run it again. Do not use `reset` or a whole-mart full refresh to hide the missed change.

## Tasks 5–6: tests and contracts

For [Task 5](tasks/5.md), after adding the tests, run them on the correct mart. Repeat after introducing the one-euro defect, then repair and retest:

```bash
dbt test --profiles-dir .
# Introduce the requested local defect.
dbt test --profiles-dir .
dbt run --select fct_orders --full-refresh --profiles-dir .
dbt test --profiles-dir .
```

For [Task 6](tasks/6.md), after writing `daily_revenue` and its contract, build and inspect it. Repeat the build with the temporary extra column, then restore the matching SQL:

```bash
dbt build --select daily_revenue --profiles-dir .
dbt show --select daily_revenue --profiles-dir .
# Add the temporary, undeclared output column.
dbt build --select daily_revenue --profiles-dir .
# Restore the contracted output.
dbt build --select daily_revenue --profiles-dir .
```

## Tasks 7–7D: snapshots and seeds

For [Task 7](tasks/7.md), run `dbt snapshot --profiles-dir .` once before and once after changing customer `1`. For [Task 7B](tasks/7b.md), make both requested source changes **without** an intervening snapshot, run the snapshot, then restore the requested final state and snapshot again:

```bash
dbt snapshot --profiles-dir .
# Task 7: change customer 1 once.
dbt snapshot --profiles-dir .
# Task 7B: make both changes without running a snapshot between them.
dbt snapshot --profiles-dir .
# Restore the final inactive state with a later updated_at.
dbt snapshot --profiles-dir .
```

After creating the CSV in [Task 7C](tasks/7c.md), load and locate the seed. Use your own `dbt show --inline` join to inspect mapping coverage:

```bash
dbt seed --select order_status_labels --profiles-dir .
dbt ls --resource-type seed --profiles-dir .
```

For [Task 7D](tasks/7d.md), after writing the singular test, run it; remove the `shipped` CSV row, reload, and rerun; then restore the row and rerun both commands:

```bash
dbt test --select assert_order_status_labels --profiles-dir .
# Remove the shipped row from the CSV.
dbt seed --select order_status_labels --profiles-dir .
dbt test --select assert_order_status_labels --profiles-dir .
# Restore the shipped row in the CSV.
dbt seed --select order_status_labels --profiles-dir .
dbt test --select assert_order_status_labels --profiles-dir .
```

## Tasks 8–11B: generated SQL, selection, and artifacts

After the macro change in [Task 8](tasks/8.md):

```bash
dbt compile --select stg_orders --profiles-dir .
dbt run --select stg_orders --profiles-dir .
dbt show --select stg_orders --profiles-dir .
```

[Task 9](tasks/9.md) is a **planning task**. You can run `dbt parse --profiles-dir .` to see what the proposed check establishes, then write the additional CI commands and review checks yourself. Do not create a fresh database by running `reset` for this discussion.

For [Task 10](tasks/10.md), predict the selected nodes before running:

```bash
dbt ls --select 'fct_orders' --profiles-dir .
dbt ls --select '+fct_orders' --profiles-dir .
dbt ls --select 'fct_orders+' --profiles-dir .
```

For [Task 11](tasks/11.md), keep the artifacts from this run before another dbt command replaces `target/run_results.json`:

```bash
dbt build --select fct_orders --profiles-dir .
```

Inspect `target/manifest.json` and `target/run_results.json`. For [Task 11B](tasks/11b.md), save a correct `dev` manifest **before editing** `daily_revenue`, add the local `ci` profile target, and then compare and build in `ci`:

```bash
dbt build --select daily_revenue --profiles-dir .
mkdir -p state/baseline
cp target/manifest.json state/baseline/manifest.json
# Add the ci target and make the equivalent daily_revenue SQL change.
dbt debug --target ci --profiles-dir .
dbt ls --select 'state:modified+' --state state/baseline --target ci --profiles-dir .
dbt build --select 'state:modified+' --state state/baseline --defer --target ci --profiles-dir .
```

Keep `state/baseline/` separate from the `target/` directory, which dbt updates on later runs. Inspect this CI run's artifacts before another dbt command overwrites them. Compare the `ci` result with `main` and verify the baseline relation was not changed.

## Tasks 12–13D: consumers and release

For [Task 12](tasks/12.md), inspect the mart and list the exposure **after declaring it**:

```bash
python scripts/data.py read main.fct_orders
dbt ls --resource-type exposure --profiles-dir .
```

For [Task 12B](tasks/12b.md), apply the returns batch before declaring its source and building your two daily views:

```bash
python scripts/data.py apply 04-module-12
python scripts/data.py read raw.returns
# Declare the source and build the two views you created.
dbt build --select 'path:models/marts' --profiles-dir .
```

For [Task 13A](tasks/13a.md), run only the unit test for `net_orders` before materializing that model. After implementing it, build and inspect the result:

```bash
dbt test --select 'net_orders,test_type:unit' --profiles-dir .
dbt build --select net_orders --profiles-dir .
python scripts/data.py read main.net_orders
```

After the deliberate logic defect, rerun the same unit-test command, restore the model, and rerun it before continuing.

For [Task 13B](tasks/13b.md), build the versions, compatibility model, and pilot **after defining them**. The project task explains the names and contracts; use `dbt ls` to check what dbt discovered and `read` to compare physical relations:

```bash
dbt ls --select daily_revenue --profiles-dir .
dbt build --select 'path:models/marts' --profiles-dir .
python scripts/data.py read main.daily_revenue_v1
python scripts/data.py read main.daily_revenue_v2
python scripts/data.py read main.daily_revenue
```

For [Task 13C](tasks/13c.md), rerun the pilot after making its explicit v2 reference, inspect the v2 dependency path and the refreshed old relation, and run the reconciliation test you created. Repeat the relevant checks when simulating and then restoring faulty v2 logic:

```bash
dbt build --select 'path:models/marts' --profiles-dir .
dbt ls --select 'daily_revenue.v2+' --profiles-dir .
python scripts/data.py read main.daily_revenue
dbt test --profiles-dir .
```

For optional [Task 13D](tasks/13d.md), save a release baseline manifest **before** adding the experimental return. The exact data refresh selection is your answer to the exercise; compare the code-state selection with the data-driven work, then run your chosen models and reconciliation test after both adding and removing that return:

```bash
dbt parse --profiles-dir .
mkdir -p state/release-baseline
cp target/manifest.json state/release-baseline/manifest.json
# Add the experimental return to local raw.returns.
dbt ls --select 'state:modified+' --state state/release-baseline --profiles-dir .
# Run the affected models you identified; then run the reconciliation test.
# Remove only the experimental return and repeat that data refresh and test.
```

## Optional checkpoint after a stable module

The checkpoint script saves the local database and dbt source files together. Choose a meaningful name; use `restore` only when you intend to replace your current exercise state:

```bash
python scripts/checkpoint.py save after-4c
# To restore later, after closing database connections:
python scripts/checkpoint.py restore after-4c --force
dbt parse --no-partial-parse --profiles-dir .
```
