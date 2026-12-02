# Advanced dbt Workshop — Reading List

Twenty English-language readings for the twelve workshop modules. The list combines engineering case studies, independent articles, and selected dbt guides.

**Verification.** All linked readings were publicly accessible on 2 December 2026. Version- and adapter-specific details were checked against current documentation where relevant. The code examples were not executed.

## Model structure and executed SQL

1. **Declare the grain before defining the schema.** Kimball starts with what one row represents in business terms, before choosing dimensions and facts. Use this to explain why an unclear grain leads to awkward model boundaries and incorrect aggregations. [Declaring the Grain · Kimball Group](https://www.kimballgroup.com/2003/03/declaring-the-grain/)
2. **See how a large team structures a dbt project.** GitLab documents its model responsibilities, naming, and dependencies, including which conventions it inherited. Compare its choices with `staging → intermediate → marts` instead of treating either structure as a universal rule. [dbt Guide — Model Structure · GitLab Handbook](https://handbook.gitlab.com/handbook/enterprise-data/platform/dbt-guide/#model-structure)
3. **Inspect compiled SQL and materialization SQL.** This short walkthrough explains `dbt compile`, `target/compiled`, and `target/run`. Try materializing the same `SELECT` as a view and as a table, then compare the output files. Use `logs/dbt.log` when you need more detail about what ran. [How to see the compiled SQL of a model in dbt · Nicola Simboli](https://www.simboli.eu/writing/dbt-core/see-the-compiled-sql-of-a-model/)

## Incremental models, backfills, and BigQuery performance

4. **Check that an incremental model still produces the right answer.** Monzo runs incremental and full-build versions in parallel to check equivalence. The team explains how late events outside the lookback window cause drift and how periodic full refreshes help correct it. [How we use incremental modelling to handle billions of events every day · Monzo](https://monzo.com/blog/how-we-use-incremental-modelling-to-handle-billions-of-events-every-day)
5. **See why a small delta can still trigger an expensive `MERGE`.** Google demonstrates how a partitioned BigQuery target can still be scanned broadly. In its example, adding a static partition predicate reduced the amount processed from 161 GB to 41 GB. Read the query plan alongside the SQL. [How to reduce the cost of BigQuery incremental data ingestion pipelines · Google Cloud](https://cloud.google.com/blog/products/data-analytics/optimizing-your-bigquery-incremental-data-ingestion-pipelines?hl=en)
6. **Decide when microbatch is a good fit.** The guide distinguishes event time, batch size, lookback, retries, and targeted backfills. The BigQuery adapter uses `insert_overwrite` to replace each batch, while other adapters can use different mechanisms. [About microbatch incremental models · dbt Developer Hub](https://docs.getdbt.com/docs/build/incremental-microbatch?version=2)

## Tests, contracts, and documentation

7. **Put each test where it gives the most useful signal.** This article distinguishes source checks, model assumptions, and business rules. It helps teams decide where a failure should surface instead of repeating every assertion throughout the DAG. [Test smarter not harder: Where should tests go in your pipeline? · dbt Developer Blog](https://docs.getdbt.com/blog/test-smarter-where-tests-should-go)
8. **Trace an inflated business metric back to a duplicate row.** A SQL change breaks the assumption of one row per user and inflates the signup completion rate. The example adapts well to a singular data test that returns failing rows. It predates native dbt unit tests and is not a tutorial on them. [Testing SQL the hard way · Neal Lathia](https://nlathia.github.io/2020/03/Testing-SQL-the-hard-way.html)
9. **Treat a model contract as an interface for consumers.** Xebia walks through schema enforcement, constraints, versioning, and catching breaking changes in CI. BigQuery does not enforce primary or foreign keys, so declaring them does not replace tests for uniqueness and referential integrity. [Data contracts and schema enforcement with dbt · Xebia](https://xebia.com/blog/data-contracts-and-schema-enforcement-with-dbt/)

## Data history, seeds, Jinja, and packages

10. **Understand what an SCD Type 2 dimension preserves.** Kimball explains why a new dimension version needs its own surrogate key and how facts stay linked to the appropriate historical version. Read this before snapshots to distinguish recording source changes from using that history in an analytical model. [Slowly Changing Dimensions, Part 2 · Kimball Group](https://www.kimballgroup.com/2008/09/slowly-changing-dimensions-part-2/)
11. **Build a surrogate key without losing distinctions in the input.** Examples show how `NULL`, empty strings, and concatenation without separators can cause surprising matches. The article explains how `dbt_utils.generate_surrogate_key` handles those cases. [Generating Surrogate Keys Across Warehouses · dbt Developer Blog](https://docs.getdbt.com/blog/sql-surrogate-keys)
12. **Go from a CSV seed and plain SQL to a first macro.** Start by loading a CSV with `dbt seed`, then simplify repetitive SQL using `{% set %}`, a loop, and a small macro. Compare the model code with its compiled output as you go. [Use Jinja to improve your SQL code · dbt Developer Hub](https://docs.getdbt.com/guides/using-jinja)
13. **Check whether a refactor changed the results.** Learn to compare rows across two model versions and then narrow differences down to specific columns. The installation snippet is historical, so select a package version that matches your dbt version and adapter. [Audit_helper in dbt: Bringing data auditing to a higher level · dbt Developer Blog](https://docs.getdbt.com/blog/audit-helper-for-migration)
14. **Generate documentation scaffolding without inventing business definitions.** This walkthrough covers `generate_source`, `generate_base_model`, and `generate_model_yaml`. It shows which repetitive parts can be generated and which descriptions still need input from the team. [Automatically generate sources.yml, staging models, and schema.yml using dbt codegen · sambaiz-net](https://www.sambaiz.net/en/article/513/)

## Team workflows, selection, and artifacts

15. **Isolate pull requests and run only the CI checks they need.** Datafold describes how concurrent changes collided in a shared staging schema, then shows per-PR schemas, cancellation of superseded jobs, and a Slim CI workflow using `--defer`. [Accelerating dbt Core CI/CD with GitHub Actions · Datafold](https://www.datafold.com/blog/accelerating-dbt-core-ci-cd-with-github-actions-a-step-by-step-guide/)
16. **Preview a selection before building it.** A small DAG illustrates `+model`, `model+`, `@model`, tags, paths, exclusions, and the difference between a space and a comma. Try each example with `dbt ls` before using `dbt build`. [dbt Node Selection: --select, --exclude, Selectors · dbLogic](https://www.dblogic.io/learn/data-engineering/dbt-select-exclude-selectors)
17. **Use artifacts as operational telemetry.** Drizly explains why it replaced per-model logging hooks with archived `run_results.json` files. The architecture is useful, but the code is from 2020. Check the current artifact schemas before reading project structure from `manifest.json` and execution results from `run_results.json`. [Using dbt artifacts to track project performance · Emily Hawkins, Drizly](https://discourse.getdbt.com/t/using-dbt-artifacts-to-track-project-performance/1873)

## Exposures and the Semantic Layer

18. **Make a dashboard an explicit downstream consumer.** Datafold's YAML example shows how to record owners and dependencies in an exposure. Its manual-only caveat is outdated. The dbt platform also supports automatic exposures for supported integrations. [dbt exposures: What they are and how to use them · Datafold](https://www.datafold.com/blog/dbt-exposures/)
19. **Decide what belongs in a mart and what belongs in MetricFlow.** The dbt Labs team describes what it prepared in the fact model, what it defined as metrics, and how the same definitions served both Hex and Google Sheets. [How we built consistent product launch metrics with the dbt Semantic Layer · dbt Developer Blog](https://docs.getdbt.com/blog/product-analytics-pipeline-with-dbt-semantic-layer)
20. **Compare a semantic layer built without dbt.** Netflix explains why it chose DataJunction, how its graph connects metrics and dimensions, and what this enables for experimentation. Compare it with MetricFlow to separate the need for shared metric definitions from the choice of tool. [DataJunction as Netflix’s answer to the missing piece of the modern data stack · Netflix TechBlog](https://netflixtechblog.com/datajunction-as-netflixs-answer-to-the-missing-piece-of-the-modern-data-stack-92af926b40a5)

## Suggested starting point

Start with Monzo (#4), Google Cloud (#5), and Netflix (#20) for three production perspectives on correctness, cost, and shared metric definitions.

For a BigQuery follow-up exercise, combine #4 and #5. First, reduce the bytes processed by a `MERGE`. Then introduce an event that arrives outside the lookback window and compare the incremental result with a full rebuild. An optimization is only useful if the result still meets the data contract.
