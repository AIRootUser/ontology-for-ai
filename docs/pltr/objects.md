# 1 · Are both B11s the same lot?

[简体中文](objects.zh-CN.md) · [Guide](README.md) · [Next · Connect the data](data.md)

Open the [warehouse export](../../examples/fulfillment/data/wms.csv). The first data row reports seven units of B11 with three reserved. The last reports 30 with none reserved. Load them with `lots["B11"] = row` and the last row wins. A rep at East might now promise all eight units.

Ask the warehouse lead, “Where is this number unique?” Here it is unique **within a warehouse**. Use `EAST/B11` and `WEST/B11`, then reverse the input rows. East should still have four free units. This testable agreement is the first modeling decision.

## From a spreadsheet to objects

[Core concepts](https://www.palantir.com/docs/foundry/ontology/core-concepts/) starts with tables, rows, columns, cells and joins. Translate each term into a question you could ask the warehouse lead.

| Question | Foundry term | Example |
| --- | --- | --- |
| What does a row represent? | Object type | A `StockLot` represents a lot at one warehouse. Receiving an update need not create another lot. |
| Which one are we looking at? | Object | `EAST/B11` keeps its identity when we correct a count. |
| What do we record? What is its value? | Property and property value | `onHand` is a field, `7` is a value. The catalog supplies the unit. |
| Which ones should we inspect together? | Object set | All four East lots. Filter by release and specification and only two qualify. Membership can change. |
| What can be related? What is actually related? | Link type and link | An order line belongs to a customer. Line `SO-1042/10` belongs to `C17`. |
| What can change in one submission? | Action type and action | `SubmitDraft` defines how to submit a draft. A rep submitting D1 today is one execution. |

**Separate the primary key, title and API name.** Prepare one stable `lotId` column as the primary key. Display “East · B11” as the title. A program refers to this type by its API name, `StockLot`. A translation should leave identity intact. Changing an API name calls for compatibility tests with clients. See [creating an object type](https://www.palantir.com/docs/foundry/object-link-types/create-object-type/) and [type metadata](https://www.palantir.com/docs/foundry/object-link-types/object-type-metadata/).

We assume stable warehouse codes, no reuse of lot numbers and no separators inside either part. If the factory reissues B11 each year, add a stable production batch identifier. If a batch moves and must remain traceable, separate the production batch from the balance at a location. **Pick a key by deciding what should retain its identity through a change.**

## Draw the paths needed to answer the question

~~~mermaid
flowchart LR
    C["Customer · C17"] --- L["OrderLine · SO-1042/10"]
    L -->|ships from| W["Warehouse · EAST"]
    L -->|requires| S["Specification · F7"]
    B["StockLot · EAST/B12"] -->|stored at| W
    B -->|contains| K["SKU · FILTER-B"]
    K -->|approved for| S
    L -.-> D["Draft · D1"]
    D -.-> I["DraftLine · D1/2 · 2 units · v18"]
    I -.-> B
~~~

Trace two solid paths. Do the line and lot point to the same warehouse? Does the lot reach the required specification through its product? You still need evidence of release. Dotted edges show how an application could persist a draft. The lab builds an allocation list in memory.

A Foundry [link type](https://www.palantir.com/docs/foundry/object-link-types/link-types-overview/) supports traversal from both ends. A customer can have many order lines. Each line here belongs to one customer. Match the customer key on a line to the customer's primary key. You can now navigate from C17 to its lines using the same link type. A [join table](https://www.palantir.com/docs/foundry/object-link-types/create-link-type/) can support a many-to-many link, for example if a product gains approval for multiple specifications and each specification accepts multiple products.

**When should a relationship become an object?** “D1 uses B12” leaves out how much and which stock revision. Give `DraftLine` links to D1 and B12, plus `units=2` and `expectedVersion=18`. When B12 reaches revision 19, D1 still records what the rep saw. Put those numbers on the lot itself and the next draft could overwrite the evidence.

## Three ways to reuse a definition

- A [shared property](https://www.palantir.com/docs/foundry/object-link-types/shared-property-overview/) reuses one meaning and its metadata. Orders and drafts can share `createdAt` if both mean the time the record was created. Boxes and pieces need distinct meanings even when both are integers.
- A [value type](https://www.palantir.com/docs/foundry/object-link-types/value-types-overview/) adds domain meaning and constraints to a field type. A string could have a warehouse code format. A valid format still requires an existence check. Check space support first. The docs exclude the Default ontology.
- An [interface](https://www.palantir.com/docs/foundry/interfaces/interface-overview/) lets a workflow use different types through a common set of capabilities. If dispatch and transfer drafts share a review queue, `Reviewable` might require a submitter, submission time and state. Each can keep its own approval rules. With one kind of draft, start with the concrete type.

## Where does OWL fit?

[OWL 2](https://www.w3.org/TR/owl2-primer/) defines the logical meaning of axioms. The [lab vocabulary](../../examples/fulfillment/model.ttl) says every certified lot is released, so reasoning adds release evidence for B12. Adding a `status` property in Foundry defines what can be recorded. To reproduce the result, implement and test a transformation or function, or ingest an inference result. Declaring an OWL subclass cannot create an approval workflow or lock stock.

<details>
<summary>Try it · Include the revision in the stock key to retain both v18 and v19. What could go wrong?</summary>

You have modeled two observations. Summing each object as a current balance would double count the lot. Keep one current lot and a history keyed by lot and revision. If you keep only observations, define a cutoff, a unique applicable version and a conflict rule before selecting one per lot.

</details>

[Next · Reconstruct six units from four sources](data.md)
