# 2 · How do 21 units become six?

[简体中文](data.zh-CN.md) · [Guide](README.md) · [Previous](objects.md) · [Next · Approval](actions.md)

The sales app reports six eligible units. Your new agent reports five. Both read exactly the same stock file. Which row could explain the missing unit?

## Establish what a row means and who owns it

| Source | One row represents | Mapping | Question for the owner |
| --- | --- | --- | --- |
| [ERP orders](../../examples/fulfillment/data/erp.csv) | Demand identified by order and line together | `OrderLine` links to customer, warehouse and specification. `units` counts pieces. | Can we cross warehouses? Why keep lines 10 and 20 separate? |
| [CRM terms](../../examples/fulfillment/data/crm.csv) | One current policy per customer | `Customer.partialAllowed` | Does blank mean forbidden or pending sync? This lab stops on a blank. |
| [Catalog](../../examples/fulfillment/data/catalog.csv) | A warehouse code mapped to product, specification and pack | `SKU` links to a specification and carries pieces per pack | Who resolves two active matches for one code? |
| [Warehouse inventory](../../examples/fulfillment/data/wms.csv) | A current balance per warehouse and lot | `StockLot` links to warehouse and product, with status, counts and revision | Are both counts in the same unit? May we open a box? |

WMS means warehouse management system. Both counts use the catalog unit. We assume the warehouse can allocate individual pieces after conversion. If shipments must use full boxes, the allocator needs a multiple-of-pack rule. Try a box of two with demand for one to expose the difference.

## Calculate by hand and trace back

`SO-1042/10` needs F7 from East. Compute `(on hand − reserved) × pieces per unit` for each East lot, then test release and fit.

| Lot | Free pieces | Quality | Catalog evidence | Count |
| --- | ---: | --- | --- | ---: |
| B11 | (7 − 3) × 1 = 4 | INSPECTED | M-A → FILTER-A → F7 | 4 |
| B12 | (2 − 1) × 2 = 2 | CERTIFIED | M-B → FILTER-B → F7 | 2 |
| B13 | (9 − 0) × 1 = 9 | HOLD, quarantined | M-A → FILTER-A → F7 | 0 |
| B14 | (6 − 0) × 1 = 6 | INSPECTED | M-C → FILTER-C → F9 | 0 |

There are 21 free pieces and six for this order. **Where could five come from?** Treat B12's one remaining box as one piece and you get 4 + 1. Compare B12's intermediate values and units before declaring a cause. If the answer is 12, check whether the released F9 lot slipped in. Use the gap to generate a hypothesis and the rows to test it.

Trace B12 through `ingest` in the [pipeline](../../examples/fulfillment/pipeline.py). It reads `CERTIFIED` and finds FILTER-B through M-B. The [OWL rules](../../examples/fulfillment/model.ttl) infer release from certification and `matchesSpec F7` through `hasSKU → approvedFor`. The [lot query](../../examples/fulfillment/lots.rq) flags each proof separately, keeping the rows that fail. Returning only eligible lots would hide why B13 disappeared.

## Make the objects usable in Foundry

This is a proposed build order using documented components. You can review it on paper. Menus and features may vary by enrollment.

1. Connect sources with [Data Connection](https://www.palantir.com/docs/foundry/data-connection/overview/). Agree on cutoffs, row counts and a completeness signal. All four feeds can arrive while one still carries yesterday's catalog.
2. Standardize codes, units and keys with [Pipeline Builder](https://www.palantir.com/docs/foundry/pipeline-builder/overview/). Require exactly one product match per stock row. Duplicate M-B in the catalog and the join could count four pieces from B12. Refer conflicting definitions to the catalog owner before dropping duplicates.
3. In Ontology Manager [create an object type](https://www.palantir.com/docs/foundry/object-link-types/create-object-type/), select cleaned inventory as the backing source, curate properties, choose the primary key and title, configure security and save the changes. Create in the helper only stages them. Model the product type and [link](https://www.palantir.com/docs/foundry/object-link-types/create-link-type/) on `skuId`. Navigate from B12 to FILTER-B and back to the related lots.
4. Check availability for queries. [Object Storage v2 indexing](https://www.palantir.com/docs/foundry/object-indexing/overview/) supports batch and streaming paths. Compare the source update time with when the object becomes visible. If B12 is at revision 19 upstream but the screen shows 18, inspect [Data Lineage](https://www.palantir.com/docs/foundry/data-lineage/overview/) and indexing progress. Lineage points upstream. Keep business keys, batch and revision for row-level evidence.
5. Assign ownership of changes. Let the WMS own balances and reps edit drafts. If user edits and source updates affect the same object, review [conflict resolution](https://www.palantir.com/docs/foundry/object-edits/how-edits-applied/). Test what happens when someone marks B12 available manually and a new quality feed puts it on hold.

**Which values can we store?** Pack conversion can be precomputed for a given catalog and inventory revision. Eligibility depends on the requested specification, time and warehouse. A permanent `eligible=true` on the lot could let an F9 order use F7 products. The [structural guidance](https://www.palantir.com/docs/foundry/ontology/ontology-structural-guidance/) distinguishes precomputed and dynamically derived values. For historical review, keep the input versions and result on a decision record.

## What if one customer has two contracts?

The base lab keeps a split policy on the customer. Now C17's project A changes terms at 10:00, while B still requires one delivery. Give `ContractVersion` its own identity, customer, project, validity interval and split policy. Match customer and project, then require exactly one version satisfying `start ≤ decision time < end`. Pause the quote for zero or multiple matches.

Follow the [setup](../../README.md#try-the-lab) and run the [contract exercise](../../examples/fulfillment/contracts.md#english) from the repository root.

~~~sh
python examples/fulfillment/contracts.py --lang en
~~~

<details>
<summary>Inventory is from 09:55. The decision is at 10:00. Predict projects A through D before checking.</summary>

A selects A-2 and permits six. The inventory timestamp would select A-1. B selects B-1 and proposes zero. C lacks a contract and D matches two. Neither C nor D has a proposed quantity. Showing zero for them would disguise a data problem as a decision.

</details>

[Next · Who can turn a draft into a reservation?](actions.md)
