# Inside Palantir (PLTR) · When can an agent promise stock?

**English** · [简体中文](README.zh-CN.md)　|　[Course home](../../README.md) · [Skip to the lab](lab.md)

**Palantir's Ontology gives people and software a shared way to name things in a business, reason about them and specify who can change them.**

A sales rep asks, “Can I promise six filters?” The warehouse has them, the contract allows a split delivery and your agent recommends six. At the next desk, another rep uses the same inventory report to offer three to a smaller order. Both calculations check out. Only six eligible filters exist.

Which of these claims can you defend to a customer?

| Claim | Evidence you need | What could change it |
| --- | --- | --- |
| Six units qualified for this line at 09:55 | Lot balances, quality release and a catalog match | A hold or a newer balance |
| We recommend six for this line | Also check demand, delivery terms and competing orders | A new priority or contract revision |
| Six units have been reserved | An acknowledgment you can reconcile with the inventory system | A later cancellation or release needs its own record |

Follow those claims through the system. By the end you will have a diagram of the business objects, an approval rule and tests that catch a promise the business cannot keep.

## Five short investigations

| Start with a question | What you will build |
| --- | --- |
| 1 · [Are both B11s the same lot?](objects.md) | Map Core concepts to objects, properties, links and draft lines. Compare the platform with OWL. |
| 2 · [How do 21 units become six?](data.md) | Bind four sources, trace one lot and diagnose a missing unit. |
| 3 · [Does clicking Approve reserve stock?](actions.md) | Design a Workshop screen, a function, an action, access checks and a receipt. |
| 4 · [What should an AIP agent do?](agents.md) | Separate retrieval, calculation and execution. Specify tools and evaluation cases. |
| 5 · [What if two good plans overbook stock?](lab.md) | Run competing orders, a stale approval and a retry. Transfer the design to freight consolidation. |

## Place the products on the map

The [architecture center](https://www.palantir.com/docs/foundry/architecture-center/platforms/) explains how the platforms work together. **Foundry** covers data integration, logic, the Ontology and applications. **AIP** brings models, agents and evaluation into these workflows. **Apollo** delivers software and manages the infrastructure underneath. Palantir also offers [Gotham](https://www.palantir.com/platforms/gotham/) for operational contexts including defense. We follow Foundry and AIP through an order. The other platforms are outside the lab.

The [Ontology system](https://www.palantir.com/docs/foundry/architecture-center/ontology-system/) gives another useful breakdown. The **Language** expresses objects, logic and actions. The **Engine** makes that state available for reads and writes. The **Toolchain** helps developers build on it. Ask one question of each. What is a draft? How can two people read and update it? Where do a rep and an agent call the same operation?

~~~mermaid
flowchart TD
    S["Orders, terms, catalog, inventory"] --> O["Objects and links"]
    O --> F["Check eligibility and calculate"]
    F --> D["Rep or agent proposes a draft"]
    D --> H{"Authorized review and recheck"}
    H -->|Rejected or stale| R["Investigate and reassess"]
    H -->|Approved| W["Warehouse handles request"]
    W --> E["Reconcile receipt and refresh state"]
    E --> O
~~~

This diagram shows **our proposed workflow**. Someone has to implement and test every arrow. For instance, a working warehouse integration and a reconciled response are needed before the rep can claim a reservation.

## Decide what to borrow

[Palantir's Concordance story](https://www.palantir.com/impact/concordance/) describes a healthcare distributor sharing visibility into orders, backorders and inventory with supply chain partners. Turn that goal into a test. **Can a supplier find its most urgent backorder without seeing a competitor's orders?** The access test is our exercise. The public story does not document that configuration or the filter data below.

For one user and one script, a function and tests may be enough. When a support app, a batch job and an agent report six, five and nine units, share the identifiers, units, eligibility rules and submission path first. That creates ongoing work. Someone must own the definitions, test changes for compatibility and reconcile failed writes. Check that teams are prepared to share those responsibilities before choosing a platform.

**How to read this guide**　Official references sit beside the mechanisms they describe. The orders, approval policy and diagrams are our design. The [local code](../../examples/fulfillment/README.md#english) uses synthetic data, RDF/OWL and Python. It runs offline by default and simulates reservations in disposable SQLite. No Palantir account is needed. This is an independent interpretation with no live Foundry tenant testing.

[Start with the two B11s →](objects.md)
