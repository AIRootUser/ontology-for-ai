# 5 · How can two good drafts overbook stock?

[简体中文](lab.zh-CN.md) · [Guide](README.md) · [Previous](agents.md) · [Course](../../README.md#curriculum)

Draw three columns on paper for **what we observed, what we proposed and what actually changed**. Fill in all three after each step. You can work from the numbers here or run the lab to verify your answers.

Follow the [setup instructions](../../README.md#try-the-lab) to download the full repository, create a Python 3.12 environment and install the dependencies. Run the commands from the directory containing both `examples` and `docs`. All use synthetic records and a fixed clock. No Palantir account, model or API key is required. Each invocation starts a fresh experiment.

## Step 1 · Hold inventory fixed and change the terms

~~~sh
python examples/fulfillment/run.py --line SO-1042/10 --draft --lang en
python examples/fulfillment/run.py --line SO-1043/10 --draft --lang en
~~~

Find these lines.

~~~text
PARTIAL available 6 shortfall 2 proposed 6 remaining 2
REVIEW available 6 shortfall 2 proposed 0 remaining 8
~~~

`shortfall = max(0, requested − eligible)`. `remaining = requested − proposed`. C42 requires one delivery. With a two-unit gap, the whole line needs another plan. Even with `--draft`, the second path must end in `review`. Both runs reserve zero units.

## Step 2 · Hold terms fixed and change priority

Bring in another C17 line, `SO-1044/10`, which asks for only three. Give the two lines to two reps at once. **Predict first.** To complete as many order lines as possible today, which line should go first?

~~~sh
python docs/pltr/compare.py
~~~

| Plan | Large 1042 | Small 1044 | Total proposed | Overbooked |
| --- | ---: | ---: | ---: | ---: |
| independent, both read original stock | 6 | 3 | 9 | 3 |
| large-first, carry forward balances | 6 | 0 | 6 | 0 |
| small-first, carry forward balances | 3 | 3 | 6 | 0 |

Open `plan` in the [comparison script](compare.py). It reuses the course's data, reasoning, decision and allocation functions. With `shared` enabled, each lot's balance is reduced by what the plan already assigned to the previous line. Excess is checked per lot so unused units elsewhere cannot hide a double allocation.

Work through small-first. Give the small line three of B11's four. The large line takes the last one from B11 and two from B12. Both feasible plans use six units. Small-first completes one line and large-first completes none. A higher penalty on the large order might change the choice. **The business chooses the objective. The system enforces the capacity of each lot.**

The script compares plans in memory. It neither locks nor reserves stock and makes no Palantir calls. [Ontology Scenarios](https://www.palantir.com/docs/foundry/ontology/overview-ontology-scenario/) can compare hypothetical edits over the Ontology. The docs mark this feature as Beta. Scenarios rebase as underlying data changes, so preserve a separate historical record of the input batch, terms, rule version and processing order to reproduce today's plan tomorrow.

## Step 3 · Someone else takes one unit

~~~sh
python examples/fulfillment/run.py --line SO-1042/10 --draft --simulate race --out pltr-race --lang en
~~~

Only the large line is simulated here. Its draft still asks for four from B11 (v31) and two from B12 (v18). A competitor first takes one from B12 and advances its revision. Our request fails on B12 and the transaction rolls back our deduction from B11.

| Open in the new `pltr-race` directory | Evidence to find |
| --- | --- |
| `raw.ttl` | Search for `EAST/B12` and locate certification, product and source. |
| `proofs.ttl` | Locate `Released` and `matchesSpec` for the same lot. This extract contains only release and specification facts and includes other warehouses. Do not sum it. |
| `trace.json` | The last choice in `rounds` is `draft`. `simulation.events` records `STALE_DRAFT`. B11 has four left, B12 has one and `receipts` is zero. |

Why not submit five automatically? Approval refers to the original allocation and revisions. Our policy requires recalculation and a fresh review. If you see `STOP OUTPUT_EXISTS`, the evidence directory already exists. Replace `pltr-race` in the command with a new name.

## Step 4 · Deliver the same request twice

~~~sh
python examples/fulfillment/run.py --line SO-1042/10 --draft --simulate retry --lang en
~~~

Expect `RESERVED` followed by `ALREADY_RESERVED`. Both balances reach zero and exactly one receipt exists. The [disposable ledger](../../examples/fulfillment/ledger.py) compares allocations by request ID within the same process. Combining batch and line is adequate for this exercise. Restarting creates a new database. In production, persist requests and outcomes and define when an operation is a retry versus a new approved revision.

**Checkpoint**　Can a draft for six, a balance of five and zero successful receipts all be correct? If you conclude the inventory is wrong, return to step 3 and label the read, competing update and attempted commit on a timeline.

## Transfer exercise · Can two shipments share one truck?

In [Palantir's logistics example](https://www.palantir.com/docs/foundry/use-case-examples/reducing-the-number-of-containers-shipped-by-optimizing-their-utilization/), planners look for consolidation opportunities using capacity, geography, timing and customer constraints. The following numbers are our exercise.

Two shipments share an origin and route. A truck holds ten pallets. A needs six positions and must leave by 10:00. B needs four and will be ready at 10:30. An agent recommends consolidation at 100% utilization. Draw the objects, write a submission criterion and give a test that could defeat the recommendation.

<details>
<summary>Review a possible design</summary>

Use `Shipment` for the goods, `Trip` for a scheduled run and `ConsolidationProposal` for the linked shipments, trip, proposed departure and plan revision. Capacity passes. Timing fails. The latest ready time must be no later than the earliest departure deadline. Reject 10:30 against 10:00. Move B's ready time to 09:45 and a feasible window opens, assuming all other constraints pass. Recheck that neither shipment has been assigned elsewhere before approval. Wait for a dispatch receipt before marking the trip scheduled.

The transferable parts are resources, eligibility, proposals, authority and evidence of execution. Try explaining each one without using the word “filter.”

</details>

[Back to the guide](README.md) · [Chapter 21 · Approvals and writes](../en/book/21-approval.md)
