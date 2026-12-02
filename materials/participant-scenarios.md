# Participant paths through the Advanced dbt workshop

Use this guide alongside the [workshop tasks](tasks/) and the [project setup](../project/README.md). Use the [command guide](participant-commands.md) for executable checkpoints. Each path describes where you start, what to investigate, what evidence to keep, and when to restore a deliberate failure. The task file contains the full instructions and is authoritative if this guide is shorter. Follow the paths in order: later exercises reuse the same local DuckDB database and dbt project.

## Before the first task

Install and activate the environment described in `project/README.md` before the exercise. Work from `project/`. The `raw` tables are local inputs; your dbt models will live separately. Use `reset` only when starting the workshop again from the beginning. Save a database-and-source checkpoint before a risky experiment if you may need to return to a known state. A checkpoint is local exercise state, not a production backup.

For each task, keep a short note with your prediction, the command or query you used, the observed result, and your explanation. When an exercise asks you to introduce a defect, finish by restoring the correct state before continuing.

## Module 1 — connect data and define grain

- **[Task 1A](tasks/1a.md): establish the starting point.** Begin with the prepared Python environment. Load the first retail batch, configure your local profile and model-layer defaults, then declare the five `commerce` sources. Record the connection check and the list of sources dbt recognizes. You should be ready to reference those inputs from models, without treating `raw` tables as models that dbt builds.
- **[Task 1B](tasks/1b.md): build the first mart.** Trace one order through staging, the per-order item aggregation, and `fct_orders`. Before writing the final join, note the grain of each input. Compare the correct sales result with a direct join to item rows and explain any multiplication of amounts. Keep the working models for Task 2.

## Module 2 — inspect what dbt actually executes

- **[Task 2](tasks/2.md): follow one model from reference to result.** Add an `ephemeral` version of the item-total helper and point `fct_orders` to it, then compile the mart and inspect both compiled and executed SQL. Check the resulting rows and whether the helper exists as its own database relation. Introduce the requested bad column name to find the point at which the failure appears; restore the helper and rebuild before moving on. Record what compilation alone did and did not prove.

## Module 3 — make an incremental write repeatable

- **[Task 3](tasks/3.md): establish a baseline, then change source data.** Convert the existing mart to an incremental model and create a clean baseline with a full refresh. Apply the module 3 batch only after recording baseline keys and total. Run the model twice and compare the changed and new orders, row count, distinct keys, and total after each run. Keep in mind the task's assumption about `orders.updated_at` when judging whether this filter would work on other source systems.
- **[Task 3B](tasks/3b.md): test a repeated write.** Without changing the source, predict which boundary row the input filter selects again. Switch only the local write strategy to `append`, run it, and compare rows with distinct order keys. Explain why a declared `unique_key` did not stop the extra row. Restore `merge`, full-refresh the mart, and verify its baseline before module 4. The `append` experiment is specific to the local DuckDB adapter.

## Module 4 — diagnose late changes and repair scope

- **[Task 4A](tasks/4a.md): find a change missed by the watermark.** Apply the late-correction batch and compare the corrected order's source timestamps with the mart's watermark. Run the old filter first so you can observe the miss. Add the task's lookback, run and rerun, then check both the corrected row and key uniqueness. Keep the repaired mart for 4B.
- **[Task 4B](tasks/4b.md): challenge target-side matching.** Record the input rows and the old target row before adding the restricted target predicate. Run once and look for a key that exists twice. Explain the difference between selecting source rows and finding existing target rows. Remove the predicate, full-refresh, and check the repaired mart before 4C; this small example tests correctness, not a performance gain.
- **[Task 4C](tasks/4c.md): repair a change beyond the lookback.** Save the original source and mart values for order `102`. Make only the requested local source change, predict the normal run's behavior, and observe it. Design a repeatable, key-scoped repair, then compare the complete repaired row and unchanged orders. Restore the original source values and repeat the repair so module 5 starts from the intended state.

## Module 5 — make a business rule testable

- **[Task 5](tasks/5.md): separate structural checks from a sales rule.** Add key, status, and amount-consistency tests. Run them on the correct mart, introduce the requested one-euro defect, and inspect the row returned by the failing singular test. Rebuild the mart and rerun the tests. Note where the rule might need revision if refunds or discounts change the meaning of the amount.

## Module 6 — define a consumer-facing contract

- **[Task 6](tasks/6.md): agree on the shape of daily revenue.** Decide what one row and each column mean, build the daily mart under an enforced contract, and inspect the output. Add the temporary third column to observe the contract failure, then restore the declared shape. Record separately how you would verify the value of the revenue measure; matching types do not prove the calculation.

## Module 7 — observe history and maintain reference data

- **[Task 7](tasks/7.md): record two observed customer states.** Snapshot once, change the specified customer in local `raw.customers`, then snapshot again. Compare validity intervals and statuses. Explain what changes between snapshot runs cannot be recovered from this table alone.
- **[Task 7B](tasks/7b.md): demonstrate an observation gap.** Record the current row and snapshot count. Make the two source changes without an intervening snapshot, then inspect which state is absent. Identify the kind of source history that would be needed to recover it. Restore the requested final state and snapshot again before continuing.
- **[Task 7C](tasks/7c.md): load a small controlled mapping.** Create and load the status-label seed, find it in the dbt graph, and query it alongside current orders. Record counts by label and any unmapped status. Keep the loaded seed for the next task.
- **[Task 7D](tasks/7d.md): prove the mapping check can fail.** Add a test for statuses without labels and run it while the mapping is complete. Remove the requested CSV row, reload the seed, and compare the failing test with the join result. Restore the row, reload, and confirm the test passes before module 8.

## Module 8 — inspect a macro's generated SQL

- **[Task 8](tasks/8.md): change the transformation, then inspect its output.** Introduce the status-normalization macro and compile the staging model. Find the generated SQL rather than inferring it from the macro call alone. Run the model and compare current values; record why unchanged data can still accompany a meaningful code change.

## Module 9 — plan checks for a change

- **[Task 9](tasks/9.md): write a CI and review plan, without requiring production access.** Use the macro change as your example. List what parsing proves, then plan checks for generated SQL, graph selection, a first build, and an update to an existing incremental mart. Include the seed when a fresh CI target runs its dependent test. Record consumer risk, target isolation, and a rollback route.

## Module 10 — choose nodes from the graph

- **[Task 10](tasks/10.md): predict before selecting.** Sketch the ancestors and descendants of `fct_orders`. Predict the three requested selectors, then use `dbt ls` to compare them with the actual graph. Record which selector covers downstream consumers and whether an excluded dependency would already exist in your chosen target.

## Module 11 — distinguish project metadata from one run

- **[Task 11](tasks/11.md): inspect artifacts from a specific build.** Keep that run's `manifest.json` and `run_results.json`. Locate the same node ID in both, compare dependencies with run status and duration, and explain what an absent run result means. Record why a successful run status is weaker evidence than a checked business total.
- **[Task 11B](tasks/11b.md): rehearse Slim CI in isolation.** Save a correct baseline manifest outside the next run's target path. Make the specified equivalent change, predict `state:modified+`, and compare prediction with `dbt ls`. Build in a separate `ci` schema with state and deferral, then inspect artifacts and compare the isolated result with `main`. Keep the baseline immutable and record why new source rows need a separate data-run signal.

## Module 12 — define revenue for a consumer

- **[Task 12](tasks/12.md): agree on the existing measure.** Compare the order-grain total with a join to items, and write down what “revenue before refunds” means in terms of grain, amount, date, and exclusions. Declare the dashboard exposure and inspect lineage. Record which calculation checks still sit outside the exposure.
- **[Task 12B](tasks/12b.md): allocate returns deliberately.** Apply the returns batch and declare its source. Reconcile gross with net revenue after completed returns, checking that multiple return rows cannot multiply an order. Build and compare order-date and processing-date daily views. Write down which time axis the dashboard needs and how pending and multiple returns are treated.

## Module 13 — test, version, and decide on release

- **[Task 13A](tasks/13a.md): test edge cases before building.** Write the unit test for multiple completed returns, a pending return, and an order without returns. Run it before materializing `net_orders`, then check the actual batch's result. Introduce and restore the requested logic defect so the test demonstrates what it catches.
- **[Task 13B](tasks/13b.md): make v2 available while preserving v1.** Keep the former revenue definition in v1, build v2 from net orders, and declare both contracts. Check explicit and implicit references, physical relation names, and gross versus net totals. Refresh the compatibility relation, prepare a pilot dependent on explicit v2, and document its exposure. Leave the external dashboard's switch as a separate consumer action.
- **[Task 13C](tasks/13c.md): make a release decision from evidence.** Gather test results, totals, dependencies, and the difference in measure definitions. Run the pilot, verify its v2 dependency and the old relation, then simulate and restore the faulty v2. Record what would permit a default-version change, who must agree to implicit-reference changes, and how the existing consumer could return to v1.
- **[Task 13D (optional)](tasks/13d.md): separate a data event from a code change.** Save the current manifest, add the experimental completed return, and inspect code-state selection before refreshing the affected data path. Reconcile the changed result, remove only that return, refresh again, and confirm the original result. Name the production schedule or signal that would trigger this data-only work.

## At the end

Review your notes for each deliberate failure: the broken mapping, duplicate incremental rows, late correction, and release defect should all be repaired. Keep the model definitions, checks, and consumer decision you can explain from observed evidence. Use the [case studies](case-studies.md) to discuss how the same decisions might change with different grains, volumes, adapters, and consumers.
