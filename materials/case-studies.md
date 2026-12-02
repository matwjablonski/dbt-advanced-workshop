# Case studies from the Advanced dbt workshop

This handout extracts the eight case discussions from the English workshop presentation. The four examples marked **teaching scenario** are fictional, simplified exercises; the four examples marked **published case** summarize the linked organizations' accounts. Use the questions to review your own models and operating practices. The retail project in this repository is a separate hands-on exercise; these cases do not require its data or claim to describe its implementation.

## 1. Banking: one transaction, multiple risk checks — teaching scenario

**Situation.** Transaction A is worth EUR 1,200 and has two risk-check events. Transaction B is worth EUR 800 and has one. Joining transactions directly to events repeats A's amount, so `SUM(amount)` on the joined rows reports EUR 3,200 instead of the true EUR 2,000.

**Decision.** Define the grain for each consumer: one row per `transaction_id` for transaction value, and one row per `risk_event_id` for check analysis. If the value report needs a check count, aggregate events by `transaction_id` before joining. Keep transactions with no checks through a left join and a zero count. `SUM(DISTINCT amount)` cannot fix the problem because different transactions may have equal amounts.

**Team prompt.** Before joining two models, write down what one row means in each. Can the join multiply a measure that the consumer intends to sum?

## 2. Payment services: one transformation, two reports — teaching scenario

**Situation.** Settlement and risk reports both reference the same transaction preparation logic as an `ephemeral` model. Both compile, yet query history shows repeated reads of the input. Compilation proves SQL can be generated; it does not establish runtime cost, successful execution, or data correctness.

**Decision.** Compare `ephemeral`, a view, and a table using actual run frequency, scanned data, transformation cost, freshness needs, and whether the intermediate result needs to be queried. A table may avoid repeated work on reads but needs storage and refreshes; a view exposes a reusable database object but generally executes its definition when read. Repeated reads alone do not prove which option wins.

**Team prompt.** Which query-history measurements and freshness requirement would justify changing the materialization?

## 3. Insurance: current claim state and event history — teaching scenario

**Situation.** Claim `S17` changes from open to paid. Events `E1` and `E2` must remain separately available for audit. The file containing `E2` may be delivered twice.

**Decision.** Model current state at one row per `claim_id`; a keyed `merge` can update the claim when its input contains one current version per key. Model history at one row per stable `event_id`. `append` is safe only when the input contains events not already stored; `unique_key` does not deduplicate an append. If redelivery is possible, make input selection idempotent or use a keyed update strategy supported by the adapter, and test event uniqueness.

**Team prompt.** Which records may change, and what guarantee makes a rerun or redelivery safe for each model?

## 4. Discord: backfill selected date ranges — published case

**Situation.** Discord describes processing data at petabyte scale, where rebuilding the entire history in one run ran into practical query and cost limits. Its team used `start_date` and `end_date` variables to scope backfills. Changing variables also caused recompilation, leading to a custom partial-parsing workaround.

**Decision.** Plan bounded, non-overlapping date intervals; track completed ranges and verify boundary coverage, row counts, and rerun behavior before declaring a backfill complete. Treat Discord's custom parsing change as an account of its system, not a standard dbt setting to copy.

**Team prompt.** How would you process five years of history in batches and prove that every intended partition was covered exactly as planned?

[Source: Discord, “Overclocking dbt: Discord's Custom Solution in Processing Petabytes of Data”](https://discord.com/blog/overclocking-dbt-discords-custom-solution-in-processing-petabytes-of-data).

## 5. Banking: a late fee changes later balances — teaching scenario

**Situation.** A EUR 10 fee dated January 5 arrives on January 8. The routine window covers only January 7–8. The January 5 closing balance is EUR 10 too high, and the January 6–8 balances inherit that error because each day starts from the previous day's close.

**Decision.** Start the backfill on the first affected day and continue through all dependent results. Recompute from complete transactions and a correct opening balance; the late fee alone is not a complete daily input. For partition replacement, include every account in each replaced day. For `merge`, use the model grain, such as `(account_id, balance_date)`, and ensure target-side predicates include the repair range. Check totals, uniqueness, and an unchanged result on rerun.

**Team prompt.** What is the last result that depends on the corrected day, and how will you prove the repair did not drop other accounts?

## 6. IFCO: an incremental run touches almost everything — published case

**Situation.** IFCO investigated a Databricks incremental model whose work approached a full rebuild. An upstream timestamp was regenerated each run, making nearly every asset appear changed. The executed plan also exposed an expensive unbounded window sort; the article attributes about 85% of that model's runtime to the sort stage.

**Decision.** First inspect how the changed set is derived and whether the timestamp represents a real source change. Then inspect the executed read, sort, and write plan. IFCO describes several combined improvements, so do not attribute its overall runtime gain to a single edit or assume that changing the write strategy alone fixes the root cause.

**Team prompt.** Which evidence distinguishes an oversized changed set from an expensive operation on a correctly small set?

[Source: Databricks and IFCO, “Scaling and Operating a Large dbt Project on Databricks”](https://www.databricks.com/blog/scaling-and-operating-large-dbt-project-databricks-ifcos-data-team-performance-visibility-and-debugging).

## 7. Headway: a staging key defect surfaces downstream — published case

**Situation.** Headway describes a production failure traced through several dbt layers to duplicate rows caused by staging surrogate-key logic. The failing downstream model showed the symptom, while the first faulty grain was upstream.

**Decision.** Trace the dependency graph and run logs back to the earliest model where row counts or key uniqueness diverge. Test the staging key at its intended grain and test downstream models at their own grains. A final-model test can detect a problem without locating its origin; tool-assisted diagnosis still needs evidence from the data and run artifacts.

**Team prompt.** At which model do duplicates first appear, and what key and row-count checks would confirm it?

[Source: Headway, “De-Bug-T: an AI copilot for dbt debugging”](https://headway.co/blog/headway-engineering-de-bug-t).

## 8. EQT: thousands of tests need actionable alerts — published case

**Situation.** In a growing dbt repository with thousands of tests, EQT described a failure alert alone as insufficient context for action. The public session summary supports that scale and alert-noise problem; the alert design below is a workshop application, not a claim about EQT's exact implementation.

**Decision.** Make an alert identify the failed check and affected model or data product, the responsible owner, and enough impact and run context to decide urgency and repair scope. Keep links to the failing run and test evidence so the team can investigate.

**Team prompt.** Could the recipient identify what broke, who decides on repair, and which consumers may be affected from one alert?

[Source: dbt Labs / EQT, “Maintaining and scaling your dbt repository”, Coalesce 2023](https://www.getdbt.com/dbt-summit/on-demand/maintaining-and-scaling-your-dbt-repository-best-practices-from-eqt-s-data-team-from-coalesce).
