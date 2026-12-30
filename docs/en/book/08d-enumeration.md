# 8.4. How many distinct states are on the list?

[简体中文](../../zh-CN/book/08d-enumeration.md) · [Learning path](../../../README.md) · [Glossary](reference.md) · [Topic map](coverage.md)

<a name="p-5-4"></a>

A stocktake form offers three states, on the shelf, checked out, and under repair. To state the entire range of possible states, look at this fragment from the [full example](../../../examples/owl2/library.ttl).

~~~turtle
lib:InventoryState a owl:Class ;
    owl:equivalentClass [
        a owl:Class ;
        owl:oneOf ( lib:onShelf lib:checkedOut lib:underRepair )
    ] .
~~~

```mermaid
flowchart LR
    s["InventoryState"] -->|member| a["onShelf"]
    s -->|member| b["checkedOut"]
    s -->|member| c["underRepair"]
```

The arrows depict class membership. The three names together denote all inventory states. In Manchester syntax this is `{onShelf, checkedOut, underRepair}`.

## Should the agent open a repair ticket?

A tool has come back. Nobody has inspected it yet. The scanner sends `awaitingInspection`, a code the repair system has never seen. Mapping it to `underRepair` would dispatch a technician. **Does the old model give the agent enough evidence to do that?**

Read the `owl:oneOf` above alongside this declaration near the end of the [full example](../../../examples/owl2/library.ttl).

~~~turtle
[] a owl:AllDifferent ;
    owl:distinctMembers ( lib:onShelf lib:checkedOut lib:underRepair ) .
~~~

- The equivalent class with `owl:oneOf` lists every possible inventory state. If awaiting inspection is an inventory state, it has to denote one of those individuals. This particular list is exhaustive even though other facts can remain unknown.
- `owl:AllDifferent` requires the individuals in `owl:distinctMembers` to be pairwise distinct. That separates the three existing states. The new name is absent from this list. Its spelling alone cannot establish a separate state.

<a name="task-08-d"></a>

**Try it · 08-D**　On paper, write down the three candidates. Start with the assertion that awaiting inspection is an inventory state. Then exclude onShelf and checkedOut. Finally exclude underRepair too. At each step answer two questions. Must awaiting inspection mean under repair? Will a form that accepts only the three original codes accept `awaitingInspection`?

<details>
<summary>Show a hint</summary>

Cross out each excluded candidate. For the second question, look up the submitted identifier in the form’s list. The reasoner leaves the scan untouched.

</details>

<details>
<summary>Check the three predictions and decide whether to dispatch</summary>

With three candidates you cannot pick one. With one left it has to be underRepair. With none left the premises contradict each other. The form rejects the code every time. The second inference depends on the old assumption that the three states cover every possibility. A new inspection process calls that assumption into question. Without a recorded fault or authorization to dispatch, keep the original scan and hold the ticket.

</details>

<a name="state-migration"></a>

## Run two checks on the same scan

Follow [Chapter 7](07-core-owl.md#probe) to set up Python, `study/`, JDK 17 and `study/robot.jar`. Work only in the two practice files below. Keep the original example intact.

**Inventory record.** Copy the repository’s [library.ttl](../../../examples/owl2/library.ttl) to `study/state.ttl`. Append these three lines on a new line. The first declares a relationship. The second classifies the new state. Only the third records the value submitted for the tool. We have given `currentState` no range, so the third line alone would not imply the second.

~~~turtle
lib:currentState a owl:ObjectProperty .
lib:awaitingInspection a owl:NamedIndividual, lib:InventoryState .
lib:drill lib:currentState lib:awaitingInspection .
~~~

**Submission rule.** Create `study/state-shape.ttl` containing only the following. The minimum and maximum counts for the drill’s `currentState` are both one. `sh:in` checks each submitted value against the allowed list. An empty field leaves it nothing to check, so we also need `sh:minCount 1` to require an entry.

~~~turtle
@prefix lib: <https://example.org/ontology-course/library#> .
@prefix sh: <http://www.w3.org/ns/shacl#> .

lib:StateShape a sh:NodeShape ;
    sh:targetNode lib:drill ;
    sh:property [
        sh:path lib:currentState ;
        sh:minCount 1 ;
        sh:maxCount 1 ;
        sh:in ( lib:onShelf lib:checkedOut lib:underRepair )
    ] .
~~~

Run these commands **separately** from the repository root after each edit. Run the second even if the first reports an error. HermiT asks whether the two names must denote the same state. pySHACL checks the submitted graph with pre-inference disabled by `-i none`.

~~~sh
java -cp study/robot.jar examples/Probe.java study/state.ttl awaitingInspection same underRepair
python -m pyshacl -i none -s study/state-shape.ttl study/state.ttl
~~~

Expect `UNKNOWN` and `Conforms: False`. Locate `Focus Node: lib:drill`, `Result Path: lib:currentState` and `Value Node: lib:awaitingInspection` in the report. `InConstraintComponent` tells you the value is missing from the list. If you get `MinCountConstraintComponent`, check the spelling of the tool and the property on the third line.

Test two temporary assumptions about the old model. Append **one line at a time** to `study/state.ttl`, save and rerun both commands each time.

~~~turtle
lib:awaitingInspection owl:differentFrom lib:onShelf, lib:checkedOut .
lib:awaitingInspection owl:differentFrom lib:underRepair .
~~~

After the first line HermiT says `YES` and the form still rejects the code. After the second the probe exits with an `INCONSISTENT` exception and the form reports the same violation. If you get a conflict immediately, check whether you pasted both lines.

## The process owner confirms a fourth state

Repair requires a known fault. Awaiting inspection means the check has yet to happen. Assume the owner has approved a separate state and code. **Remove both temporary assumption lines. Keep the original three lines, including the scan.** Rerun to confirm `UNKNOWN` and a rejected code. Leaving the assumptions in place can hide a missed list update below.

For each edit replace only the text **from the opening parenthesis through the closing parenthesis** after the specified predicate. Keep all surrounding brackets and punctuation. Use this fragment in place of the old list.

~~~turtle
( lib:onShelf lib:checkedOut lib:underRepair lib:awaitingInspection )
~~~

1. Change only `owl:oneOf` for `InventoryState` in `study/state.ttl`. Rerun. Can you already prove the new state differs from underRepair?
2. In the same file, update `owl:distinctMembers` under `owl:AllDifferent`. Rerun. Did the form change too?
3. Finally update `sh:in` in `study/state-shape.ttl`. Rerun. Did the reasoner’s answer change?

<details>
<summary>Compare the results and locate a missed edit</summary>

| Changes so far | Same as underRepair? | Form |
| --- | --- | --- |
| 1 · Allow a fourth name | UNKNOWN | Reject, InConstraintComponent |
| 2 · Require four distinct states | NO | Reject, InConstraintComponent |
| 3 · Accept the new code on the form | NO | Pass, Conforms: True |

Step 1 permits a separate state but still allows an alias for underRepair. Step 2 rules out the alias. Step 3 changes only the identifiers the receiver accepts. Here `NO` is the intended answer because the question asks about identity.

</details>

**Counterexample.** Does a passing form establish that the model is consistent? After step 3 temporarily append the old definition below to `study/state.ttl`. This recreates the effect of adding a new definition while leaving the old one active. Predict the result and run both checks.

~~~turtle
lib:InventoryState owl:equivalentClass [
    a owl:Class ;
    owl:oneOf ( lib:onShelf lib:checkedOut lib:underRepair )
] .
~~~

<details>
<summary>Explain the conflict and recover</summary>

The form still passes and HermiT reports `INCONSISTENT`. Both definitions apply. The old one limits the class to three candidates. The new one together with the distinctness declaration requires four. File order gives neither definition priority. Remove the entire block you just appended and check for `NO` and `Conforms: True` again.

Now change only the last identifier on the scan line. The old value `lib:underRepair` should pass. A typo such as `lib:awaitingInspectoin` should fail. Removing the scan line should give `MinCountConstraintComponent`. The identity answer stays `NO` throughout because the two individuals in the question are unchanged. Restore the original scan.

</details>

## Try a refund workflow

A refund system recognizes only submitted, approved and rejected. A new channel sends “under manual review,” explicitly neither approved nor rejected. The old model infers submitted. May the agent resubmit the refund? If review has its own queue and timeout, how would you test the new state?

<details>
<summary>Check the business decision and the technical evidence</summary>

Check the original refund, the channel’s code mapping and the process owner’s definition to avoid a duplicate request. For an alias, apply the approved mapping and preserve the source value. For a distinct stage, update the enumeration, the distinctness declaration and the submission list. Verify that it differs from each of the original three states, that both old and new codes pass and that a typo still fails. None of these checks grants permission to issue a refund.

</details>

[Primer §5.4](https://www.w3.org/TR/owl2-primer/#Enumeration_of_Individuals) · [OWL enumerations](https://www.w3.org/TR/owl2-direct-semantics/#Class_Expressions) · [Distinct individuals](https://www.w3.org/TR/owl2-direct-semantics/#Assertions) · [SHACL allowed values](https://www.w3.org/TR/shacl/#InConstraintComponent)

---

[← Previous · 8.3. Does one record mean exactly one item?](08c-cardinality.md) · [Next · 9. Design property chains and identity rules →](09-property-rules.md)
