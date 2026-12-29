# 1. What problem does an ontology solve?

[简体中文](../../zh-CN/book/01-why-ontology.md) · [Learning path](../../../README.md) · [Glossary](reference.md) · [Topic map](coverage.md)

<a name="p-1-1"></a>

## Same stock, different contracts. What can the agent propose?

It's 10 a.m. and you're building an AI assistant for a sales desk. A rep brings you two orders and asks, “How many can we get ready for each customer today?” Both want eight F7 filters from the East warehouse. The warehouse API reports 21 unreserved units.

Suppose the assistant answers “eight each.” Where would you check first? Before looking at code, divide a page into three columns for **objects and relationships, known facts, and missing evidence**. Which lots make up those 21 units? Which can fill this order? Will the customer accept two deliveries?

Let's narrow the task. **Evaluate each order independently against the same snapshot. What plan can the agent submit for approval?** We'll leave competing claims on stock and promises about delivery dates for later.

## 1. Account for all 21 units

Open the [warehouse records](../../../examples/fulfillment/data/wms.csv) and the [product catalog](../../../examples/fulfillment/data/catalog.csv). The warehouse uses material codes such as `M-B`. Look up each code in the catalog to find the stock keeping unit (SKU), the approved specification and the number of pieces per pack. In this lab the warehouse can open boxes and pick individual filters. Whether a customer accepts split deliveries is a separate question.

Cover the last column and work through each lot. On-hand and reserved quantities use the same packaging unit within a row. **Subtract first, then convert to individual filters.**

| East lot | Free units | Quality status | Approved spec | Count toward F7? |
| --- | ---: | --- | --- | --- |
| B11 | (7 − 3) × 1 = 4 | Inspected | F7 | Count 4 |
| B12 | (2 − 1) × 2 = 2 | Certified | F7 | Count 2 |
| B13 | (9 − 0) × 1 = 9 | Quarantined | F7 | No evidence of release |
| B14 | (6 − 0) × 1 = 6 | Inspected | F9 | No evidence of an F7 match |

The four rows give **21 free units**. Only **six** have evidence of both release and a specification match. West has another B11 with 30 free units. This agent serves East only. Joining on lot number alone would mix the two warehouses, so the lab identifies a lot by warehouse and lot number together.

Here's a subtle mistake you can make with two true statements. B13 matches F7. B14 has been released. Ask “Do we have a match?” and “Do we have released stock?” separately and you get two yeses. To count a row, both pieces of evidence must refer to **the same lot**.

<a name="p-2"></a>

## 2. What does the ontology add?

The warehouse says `CERTIFIED`. The order says `F7`. Neither record says “B12 qualifies.” We need to give the program the connections a warehouse specialist takes for granted.

An **ontology** describes the things in a domain, how they relate, and what follows from those relationships. It uses precisely defined concepts, relationships and **axioms**, statements we take as premises in the model. **OWL 2** is a language for writing them down. A reasoner combines those axioms with facts about particular things to infer further facts.

Look at two conventions in the [lab ontology](../../../examples/fulfillment/model.ttl). Solid arrows show facts mapped from the records. Dashed arrows show what follows.

```mermaid
flowchart LR
    lot["East B12"] -->|is a| cert["Certified"]
    lot -->|hasSKU| sku["FILTER-B"]
    sku -->|approvedFor| spec["F7"]
    lot -.->|is a| released["Released"]
    lot -.->|matchesSpec| spec
```

- **Follow a class hierarchy.** In this business every certified lot has been released. B12 is certified, so it's released. The same axiom will apply to tomorrow's imports. The reverse inference would be unsafe. B11 qualifies through inspection alone.
- **Follow a chain of relationships.** B12 has SKU FILTER-B. The catalog approves FILTER-B for F7. The two arrows meet at the same SKU, so B12 matches F7. The general rule connecting these arrows is a **property chain**. Approval for a different SKU would break the chain.

The order calls for F7. The [query](../../../examples/fulfillment/lots.rq) can now check both conditions for each lot. Before inference, zero lots have both pieces of evidence. After inference, two do. No shipment arrived. **Zero and two count lots with sufficient evidence. Six counts free filters in those lots.**

You could write a SQL join and a conditional expression for this calculation. An ontology lets stock planning, substitution searches and explanation tools share the same definitions of release and compatibility. You can test those definitions separately. Even if an agent retrieves a policy document, it still needs to establish which product, customer and order the policy covers.

## 3. Apply each contract to the same six units

Find the order number and line in the [order records](../../../examples/fulfillment/data/erp.csv). Use the customer ID to look up the [delivery terms](../../../examples/fulfillment/data/crm.csv). This lab represents each customer's current split-delivery clause as one Boolean field, `partial_allowed`. For a customer with several contracts, the integration must also identify the contract and version in force for this line.

| Order line | Customer | Split delivery? | Proposal | Shortfall | Still to arrange |
| --- | --- | --- | --- | ---: | ---: |
| SO-1042/10 | C17 | Yes | `PARTIAL`, submit six for approval | 2 | 2 |
| SO-1043/10 | C42 | One delivery required | `REVIEW`, propose zero and refer for human review | 2 | 8 |

**Shortfall** asks how many more eligible units it would take to supply all eight. Both orders are 8 − 6 = 2 short. **Remaining** asks how many units the proposed plan leaves unallocated. C42 cannot take the first six separately, so 8 − 0 = 8 remain. The contract explains the zero. The stock query still returns six.

Keep three decisions separate when debugging. The facts and ontology establish release and compatibility. The [business function `decide`](../../../examples/fulfillment/pipeline.py) counts eligible units and applies the delivery terms when stock is short. An actual reservation requires approval and a fresh version check by the inventory service.

## 4. Run the agent and trace its answer

Follow the [setup instructions](../../../README.md#try-the-lab) for Python 3.12. Run these two commands from the repository root. The reference data is ready to use, so you can do this before building the project in Chapter 16.

~~~sh
python examples/fulfillment/run.py --line SO-1042/10 --draft --lang en
python examples/fulfillment/run.py --line SO-1043/10 --draft --lang en
~~~

Read the outputs side by side.

1. Both first lines show snapshot `F-0601-0955` at 09:55 UTC. The lab fixes the decision time at 10:00 UTC so you can replay it.
2. Compare `ERP/1` and `CRM/1` with `ERP/2` and `CRM/2`. Row numbers start at one and exclude the header. The four inventory rows and their sources should be identical.
3. Both tool traces start with `read_order → check_stock`. The first continues to `draft` with four units from B11 and two from B12. The second can only go to `review`. It has no draft. Both commands include `--draft`, which grants permission to draft when the conditions hold.
4. The last line confirms there were no external writes. The first run didn't consume the six units seen by the second. For orders that actually compete for stock, see [transaction checks at approval](21-approval.md).

The default `offline` agent uses a fixed policy to choose tools. Even when you [connect a local language model](20-agent.md), the model can only select a tool name from the allowed choices. The program computes quantities and the [host](../../../examples/fulfillment/agent.py) checks the sequence of calls. If a model insists on drafting for C42, the host rejects the request.

<details>
<summary>Where should I look if my output differs?</summary>

| Symptom | First check |
| --- | --- |
| `ModuleNotFoundError` | Activate the environment where you installed the dependencies and check that you can see `requirements.txt` in your directory. |
| First trace ends in `explain` | Check the order line and the `--draft` flag in your command. |
| Both runs report the same terms | Trace the customer ID to its contract row. Check that the second command uses `SO-1043/10`. |
| `STOP UNKNOWN_POLICY` | Repair the unrecognized contract value. An unknown clause establishes neither permission to split nor zero stock. |

</details>

## 5. Change one cell to test the explanation

We changed both the order number and the customer. How do you know the program didn't just memorize the order number? Run this once from the repository root to copy the [lab data](../../../examples/fulfillment/data) into a new directory called `contract-lab`. The command stops if the directory already exists to protect your previous work.

~~~sh
python -c "import shutil; shutil.copytree('examples/fulfillment/data', 'contract-lab')"
~~~

Open the copy at `contract-lab/crm.csv` in a text editor. Change only `C42,false` to `C42,true` and save. Predict which numbers will change before you run the next command.

~~~sh
python examples/fulfillment/run.py --data contract-lab --line SO-1043/10 --draft --lang en
~~~

<details>
<summary>Check what changed and what stayed fixed</summary>

The same SO-1043/10 now reaches `draft` with `PARTIAL`. The proposal rises from zero to six, leaving two units to arrange instead of eight. The warehouse, specification, demand, four lots, six eligible units and two-unit shortfall stay fixed. Remove `--data contract-lab` and run again to recover `REVIEW`. Use only the synthetic records for this exercise.

Try another prediction. Keep C42's original single-delivery clause and reduce demand to six. All six are available, so the program selects `FULL` before it needs to consider a split. A blanket ban on drafts for C42 would reject a valid order.

</details>

## Take the same reasoning into Chapter 2

To build the fulfillment system yourself, jump to [Chapter 16](16-business.md). To practice the modeling basics first, move to a community tool library. One SKU can describe many lots. In the same way, one model can describe many physical tools. Which tool went for repair?

Sketch two drills, T-101 and T-103, both model D-18. You know that T-101 is normally stored at East and went to West for repair on December 3. Draw separate arrows for normal storage and this repair trip. Leave a question mark for T-103's location. A normal storage site still leaves repairs and bookings to check before a loan, just as free stock left delivery terms to check.

## Turn the sheet over and take a repair ticket

**An independent case for Chapters 1–5.** Cover the previous sketch. Two distinct items, S1 and S2, are both model M8. A technician wrote “Monday, M8, replace switch, ticket W1.” The desk wants to take the affected item off the loan list. Which item?

Before drawing an arrow, try a test. If someone swapped the S1 and S2 stickers, could you tell from the note? Write one thing you can answer and one question for the technician.

<details>
<summary>Check the handoff, then take one more piece of evidence</summary>

Both assignments fit. M8 narrows the search to two candidates. Draw S1 and S2 with separate “has model” arrows to M8. Put W1 beside them with “item to be confirmed.” Linking W1 to both would invent a second repair.

Now the **technician checks the sticker** and confirms that W1 concerns S1. Add W1 → concerns → S1 and note who verified it. You can now look up parts by model and trace repairs by item. Keep the sheet for the next chapter, where every circle and arrow gets a role.

</details>

**Keep for the next step**　Keep T-101, T-103 and their shared D-18 on your sheet. Circle each physical item separately from the model. Use solid lines for verified records and a question mark for a location you still need to check. A question mark adds no fact to the model.

[Primer §1.1](https://www.w3.org/TR/owl2-primer/#Guide_to_this_Document) · [Primer §2](https://www.w3.org/TR/owl2-primer/#What_is_OWL_2.3F)

---

[Next · 2. Classes, individuals, properties, and axioms →](02-building-blocks.md)
