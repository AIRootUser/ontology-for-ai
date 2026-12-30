# 9. Design property chains and identity rules

[简体中文](../../zh-CN/book/09-property-rules.md) · [Learning path](../../../README.md) · [Glossary](reference.md) · [Topic map](coverage.md)

<a name="p-6-1"></a>

**Predict first.** Jo manages East, and East stores the drill. Do these facts alone imply that Jo covers the drill? Record a prediction before reaching the chain.

A property describes a set of ordered pairs. Advanced property axioms describe how edges constrain one another across the domain. Ask which new edges must follow, and which combinations your domain rules out.

| Characteristic | Consequence | A test from the library |
| --- | --- | --- |
| Inverse | A —P→ B entails B —Q→ A | “The drill is kept at East Site” gives “East Site stores the drill.” You can also use `inverse stores` as an expression |
| Symmetric | A —P→ B entails B —P→ A | Site adjacency can work both ways. Managing a site does not |
| Asymmetric | A —P→ B rules out B —P→ A | Strict precedence rules out reversal and self-links |
| Transitive | A —P→ B and B —P→ C entail A —P→ C | Region containment can be transitive. Adjacency usually is not |
| Reflexive | Every domain individual has an A —P→ A edge | Use with care. The axiom applies beyond named sites |
| Irreflexive | An A —P→ A edge is forbidden | No site is adjacent to itself. Distinct sites can still be mutually adjacent |
| Functional | Two fills of P for one subject must be the same object or value | A tool can have at most one normal storage site and can have none |
| Inverse-functional | Two subjects sharing an object via P must denote the same person or thing | Think of a truly exclusive locker assignment. This applies to object properties |
| Disjoint properties | One ordered pair cannot participate in both P and Q | Permission and denial for the same access, if the facts describe the same time |

Reflexivity is global. To give just the sites a self-link, use a class axiom such as `Site SubClassOf reachableFrom Self`. OWL 2 DL places limits on the properties used in a `Self` expression and in several of the characteristics above.

<a name="p-6-2"></a>

## Follow a chain of different edges

```mermaid
flowchart LR
    j["jo"] -->|managesSite| e["eastSite"]
    e -->|stores| d["drill"]
    j -.->|coversTool| d
```

The dotted edge needs the chain axiom. Given just the two solid edges, the `coversTool` relation could be empty. In the [source file](../../../examples/owl2/library.ttl) even the second solid edge takes work. Search for `lib:drill a`. What you find is `lib:normallyKeptAt lib:eastSite`.

| Start with | Apply this rule | Resulting edge |
| --- | --- | --- |
| East is the normal site for the drill | `normallyKeptAt` is a subproperty of `keptAt`. Keep the direction. | `drill keptAt eastSite` |
| The drill is kept at East | `keptAt` and `stores` are inverses. Swap the ends. | `eastSite stores drill` |
| `jo managesSite eastSite` | The management edge ends where the storage edge starts, at `eastSite`. Follow the order below. | `jo coversTool drill` |

~~~turtle
lib:coversTool owl:propertyChainAxiom ( lib:managesSite lib:stores ) .
~~~

The path is sufficient for coverage. Given just `jo coversTool drill`, this axiom cannot recover the intermediate site. It also says nothing about whether the tool is available to borrow today.

OWL 2 DL requires **simple object properties** for uses such as cardinality, `Self`, functionality, inverse functionality, asymmetry, irreflexivity, and property disjointness. A transitive property and the output of a property chain are common examples of non-simple properties. Avoid imposing `max 1` on `coversTool`. If a coordinator can designate one primary tool, give the designation a separate simple relation and constrain that. If the requirement is a rule about a derived dataset, validate or query that dataset. The global restrictions also govern the regularity of property hierarchies, so use a profile checker on the combined ontology.

<a name="coverage"></a>

## Why do two coordinators show up for one tool?

**Try this on paper.** Jo manages East and Mei manages West. East is the drill’s normal site. West sends a storage record for the same drill. Both records are retained, with no dates or transfer receipt. An agent needs to list whom to contact and decide whether Mei can dispatch a technician for this tool.

Read West’s record first as `keptAt`, then as `normallyKeptAt`. Who covers the drill in each case? Which reading conflicts with the original data?

<details>
<summary>Trace the two paths to check your prediction</summary>

East takes all three steps in the table. West already has `drill keptAt westSite`. Start at step two, derive `westSite stores drill` and join it to `mei managesSite westSite`. Both coordinators are contacts. The general storage relation has no uniqueness constraint or time information. These records cannot tell us where the drill is right now.

If West is also a normal site, the functional property `normallyKeptAt` forces the sites to coincide. The original file says they differ. The model is inconsistent. Check the sources and effective dates before changing anything. Arrival order gives neither assertion priority.

</details>

### Check against the source data

Follow [Chapter 7](07-core-owl.md#probe) to set up Python, `study/`, JDK 17 and `study/robot.jar`. Copy the original [library.ttl](../../../examples/owl2/library.ttl) to `study/coverage.ttl`. Edit only this copy. Append the following on a new line. We explicitly distinguish Mei from Jo. Declaring `canDispatch` gives us a name for a permission without granting it to anyone.

~~~turtle
lib:mei a owl:NamedIndividual ;
    lib:managesSite lib:westSite ;
    owl:differentFrom lib:jo .
lib:canDispatch a owl:ObjectProperty .
~~~

Run these commands separately from the repository root. Record Jo’s and Mei’s answers in order. Expect `YES` and `UNKNOWN`. West already has a storage record for the wrench. We are asking about the drill.

~~~sh
java -cp study/robot.jar examples/Probe.java study/coverage.ttl jo coversTool drill
java -cp study/robot.jar examples/Probe.java study/coverage.ttl mei coversTool drill
~~~

Append this line, save and repeat both questions unchanged. Expect `YES` and `YES`. You still will not find an explicit `lib:mei lib:coversTool lib:drill` in the file.

~~~turtle
lib:drill lib:keptAt lib:westSite .
~~~

Now ask four questions. Predict which claim can be disproved and which lacks enough evidence to decide.

~~~sh
java -cp study/robot.jar examples/Probe.java study/coverage.ttl drill keptAt eastSite
java -cp study/robot.jar examples/Probe.java study/coverage.ttl westSite stores drill
java -cp study/robot.jar examples/Probe.java study/coverage.ttl drill normallyKeptAt westSite
java -cp study/robot.jar examples/Probe.java study/coverage.ttl mei canDispatch drill
~~~

<details>
<summary>Check the two intermediate edges, the normal site and dispatch authority</summary>

The first two answers are both `YES`. The third is `NO`. East is already the normal site and West is distinct from East, so West cannot also be the normal site. A general storage record does not imply a normal site.

The fourth is `UNKNOWN`. No axiom turns coverage into dispatch authority and no fact denies it. The agent can explain both contact paths. Before dispatch, the host must check the current user, tool, action and valid authorization. Stop if permission cannot be established.

</details>

### Find a broken path with a single edit

Keep the general West storage record. Try one edit at a time and run the two `coversTool` commands. **Undo each edit and confirm two YES answers before trying the next.**

1. In the West record you just added, change `keptAt` to `normallyKeptAt`. If the first command exits with an `INCONSISTENT` exception, restore the record immediately.
2. In the definition of `lib:normallyKeptAt`, delete the line `rdfs:subPropertyOf lib:keptAt .` and replace the semicolon at the end of the previous line with a period.
3. In the definition of `lib:keptAt`, delete `owl:inverseOf lib:stores .` and replace the semicolon at the end of the previous line with a period. Keep the separate declaration of `lib:stores`.
4. Change only the `owl:propertyChainAxiom` list to `( lib:stores lib:managesSite )`.

For edits 3 and 4, repeat the `westSite stores drill` question above before undoing each edit. In which case can you still reach that step?

<details>
<summary>Locate the problem from the evidence</summary>

| Single edit | Jo | Mei | Explanation |
| --- | --- | --- | --- |
| Two normal sites | INCONSISTENT | Stop | Functionality conflicts with the sites being different |
| Remove the subproperty axiom | UNKNOWN | YES | East loses step one. West already has the general storage fact. |
| Remove the inverse axiom | UNKNOWN | UNKNOWN | `westSite stores drill` is also UNKNOWN. Both paths lack the edge out of a site. |
| Reverse the chain | UNKNOWN | UNKNOWN | `westSite stores drill` is still YES. The chain now needs a `stores` edge out of a person first. |

The last two cases give identical coverage results. Testing one intermediate edge distinguishes a missing inverse from an ordering error.

</details>

### Who checks permission in order fulfillment?

Two lines on one order appear in the [sample ERP export](../../../examples/fulfillment/data/erp.csv). Line 10 belongs to East and line 20 to West. The simulated host grants access only to East. Change only the line number in the command. Will the second run report zero stock, produce a draft for approval or stop immediately?

This separate [offline agent lab](20-agent.md) uses the bundled data. It needs no language model and does not read `coverage.ttl`.

~~~sh
python examples/fulfillment/run.py --line SO-1042/10 --draft --lang en
python examples/fulfillment/run.py --line SO-1042/20 --draft --lang en
~~~

<details>
<summary>Compare the draft with the refusal</summary>

Line 10 shows `read_order → check_stock → draft` and proposes six units pending approval. Line 20 prints only `STOP NOT_IN_SCOPE` and exits with a nonzero status. It stopped at the permission check without making a stock claim. Sharing an order number does not transfer access between lines. Neither run writes to a real system.

</details>

<a name="p-6-3"></a>

## A key derives identity

~~~turtle
lib:Asset owl:hasKey ( lib:issuerCode lib:assetCode ) .
~~~

The asset register and repair system use two names for the drill. Both names are known to be Assets with the same issuer and the same asset code, so the reasoner can identify them. The wrench can use T-101 under a different issuer. The sample also says the wrench and drill are different.

Under Direct Semantics, the key acts on named individuals in the specified class. A composite key requires a shared value for each key property, subject to the additional named-filler condition for object-property keys. It does not require the values to be present in each submitted record and does not make a key property functional. An ingestion system can separately reject duplicates when the operational requirement is to flag those records. Check whether codes ever get reused and what makes an issuer identity stable.

**Exercise.** Give the drill one more normal storage site, West Site. The sample says East Site and West Site are different. What follows? Now consider only the functional property and the two location assertions, without a fact that distinguishes the sites.

<details>
<summary>Show a hint</summary>

Draw both normal sites. Can they coincide? Must they differ?

</details>

<details>
<summary>Check your reasoning</summary>

With the explicit difference the ontology is inconsistent. With just the functional property and its two assertions, the two names must denote the same place. There is no instruction to pick whichever assertion arrived last.

</details>

**Check your reasoning.** Locate `jo`, `drill` and `drillFromRepair` in the [data](../../../examples/owl2/library.ttl). Follow the [lab](../../../examples/owl2/README.md#english) and match the `Property chain`, `Keys use both fields` and `Two known distinct sites` checks in [CheckLibrary.java](../../../examples/owl2/CheckLibrary.java).

## Why does a repair record with no storage link appear?

Run three questions on the original `study/library.ttl`. Trace management and storage through the same site. Then try the other name for the item.

~~~sh
java -cp study/robot.jar examples/Probe.java study/library.ttl jo coversTool drill
java -cp study/robot.jar examples/Probe.java study/library.ttl drill same drillFromRepair
java -cp study/robot.jar examples/Probe.java study/library.ttl jo coversTool drillFromRepair
~~~

All three answers are YES. The first depends on a shared site. The second uses the Asset key. The third composes the proofs because the same item is covered under its repair identifier too. Change the issuer from `"east"` to `"north"` **only in the drillFromRepair block**. Now expect YES, UNKNOWN, UNKNOWN. Losing the shared value removes one proof. Different issuers alone cannot prove different objects. Restore the value.

Check another path independently. The file asserts `eastSite adjacentTo westSite` and makes adjacency irreflexive. Even if you delete the sites' `differentFrom`, merging the sites would make one adjacent to itself. Adding a second normal site still causes a conflict. To isolate functionality, set aside the adjacency fact too and check the punctuation on the preceding line.

[Primer §6.1](https://www.w3.org/TR/owl2-primer/#Property_Characteristics) · [Primer §6.2](https://www.w3.org/TR/owl2-primer/#Property_Chains) · [Primer §6.3](https://www.w3.org/TR/owl2-primer/#Keys) · [OWL 2 Direct Semantics, Table 6](https://www.w3.org/TR/owl2-direct-semantics/#Object_Property_Expression_Axioms)

---

[← Previous · 8.4. How many distinct states are on the list?](08d-enumeration.md) · [Next · 10. Datatypes, annotations, and ontology versions →](10-datatypes-metadata.md)
