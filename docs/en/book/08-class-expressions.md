# 8.1. Combine classes to select tools

[简体中文](../../zh-CN/book/08-class-expressions.md) · [Learning path](../../../README.md) · [Glossary](reference.md) · [Topic map](coverage.md)

<a name="p-5-1"></a>

A repair technician wants to pack only items known to be non-powered tools. The wrench is a Hand Tool. A second item, `unlocatedTool`, is known only to be a Tool. Neither has an explicit non-powered label. Which can you pack?

## Check two conditions

Use the [full example](../../../examples/owl2/library.ttl). A NonPowerTool must be a Tool and provably outside PowerTool. Follow the evidence in each arrow.

```mermaid
flowchart LR
    w["Wrench"] -->|instance of| h["HandTool"]
    h -->|subclass of| t["Tool"]
    h -->|disjoint with| p["PowerTool"]
    u["Unspecified tool"] -->|instance of| t
```

The subclass axiom gets the wrench through the first test. Disjointness gives the second. The other item passes just the first. It could still be a drill, so leave it out of the box.

## Intersection, union and complement

Read `and` as passing both tests, `or` as passing at least one, and `not` as taking the complement. The next lesson unpacks the storage condition in the first row.

| Manchester expression | Set reading | What to watch for |
| --- | --- | --- |
| `Tool and (keptAt some Site)` | Intersection, both conditions | You need evidence of Tool membership as well as the restricted relation |
| `PowerTool or HandTool` | Union, membership in at least one | Both memberships would be allowed if the two classes were not disjoint |
| `Tool and (not PowerTool)` | The tools outside Power Tool | Missing power information does not put an item here |

In Turtle these constructors are `owl:intersectionOf`, `owl:unionOf` and `owl:complementOf`.

<a name="task-08-a"></a>

**Try it · 08-A**　Remove disjointness between HandTool and PowerTool. Is the wrench still safe to pack?

<details>
<summary>Show a hint</summary>

Imagine a device with both a crank and a motor.

</details>

<details>
<summary>Check your reasoning</summary>

Unknown. A hand tool is still a tool, but it could also be powered. The evidence excluding power has disappeared.

</details>

## Produce all three answers in a copy

Use the [Chapter 7 probe](07-core-owl.md#probe). Keep the original text and restore `study/library.ttl` after each experiment. All three questions use one class. Make two evidence columns for each item, “is a Tool” and “can rule out PowerTool.”

~~~sh
java -cp study/robot.jar examples/Probe.java study/library.ttl wrench a NonPowerTool
java -cp study/robot.jar examples/Probe.java study/library.ttl drill a NonPowerTool
java -cp study/robot.jar examples/Probe.java study/library.ttl unlocatedTool a NonPowerTool
~~~

Expect YES for the wrench, NO for the drill and UNKNOWN for the unclassified tool. The drill is already a PowerTool, which excludes it from the complement. The unclassified tool can fall on either side. Append **only** this statement and repeat the last command.

~~~turtle
lib:unlocatedTool a lib:HandTool .
~~~

The answer becomes `YES`. Replace the added `HandTool` with `PowerTool` to get `NO`. Keeping both lines violates disjointness. Remove the experimental line and repeat the last command to confirm you are back to `UNKNOWN`.

<a name="complement-scope"></a>

## Why test a packing list with a place?

An agent proposes a shortcut. “For the non-powered tool list, just prove the item is outside `PowerTool`.” The wrench, drill and unspecified tool all give the same answers as before. Would you approve the change?

**Add a fourth candidate on paper. No installation needed.** The east branch, `eastSite`, is a `BranchSite`. Every branch is a `Site`. Sites and tools are disjoint, and every power tool is a tool. Predict the answer for each of the four candidates under each rule.

- The original rule, `Tool and (not PowerTool)`, requires proof of tool membership and evidence ruling out power tool membership.
- The shortcut, `not PowerTool`, requires only the second proof. The complement starts with every object in the model, including places.

<details>
<summary>Check the evidence for all four candidates</summary>

| Candidate | A Tool? | A PowerTool? | Original | Shortcut |
| --- | --- | --- | --- | --- |
| Wrench `wrench` | YES | NO | YES | YES |
| Drill `drill` | YES | YES | NO | NO |
| Unspecified tool `unlocatedTool` | YES | UNKNOWN | UNKNOWN | UNKNOWN |
| East branch `eastSite` | NO | NO | NO | YES |

Only a `NO` in the PowerTool column proves `not PowerTool`. If the east branch were a power tool, it would be a tool. That contradicts the disjointness of sites and tools. We can rule out both memberships. The branch fails the very first condition of the original rule.

The unspecified tool passes that first condition. We lack evidence to rule out power, so both rules give `UNKNOWN`. If the agent also packs this item, check whether it treated a missing power tool label as proof that the item cannot be a power tool.

</details>

### Change the definition and keep every fact

Follow [Chapter 7](07-core-owl.md#probe) to prepare JDK 17 and `study/robot.jar`. In your editor open the original [examples/owl2/library.ttl](../../../examples/owl2/library.ttl) and **save a copy as** `study/scope.ttl`. Run these commands from the repository root and record the first word of each result. The last two questions concern the same place.

~~~sh
java -cp study/robot.jar examples/Probe.java study/scope.ttl wrench a NonPowerTool
java -cp study/robot.jar examples/Probe.java study/scope.ttl drill a NonPowerTool
java -cp study/robot.jar examples/Probe.java study/scope.ttl unlocatedTool a NonPowerTool
java -cp study/robot.jar examples/Probe.java study/scope.ttl eastSite a PowerTool
java -cp study/robot.jar examples/Probe.java study/scope.ttl eastSite a NonPowerTool
~~~

Find this entire block in the copy. Keep it handy for the restore step.

~~~turtle
lib:NonPowerTool a owl:Class ;
    owl:equivalentClass [
        a owl:Class ;
        owl:intersectionOf (
            lib:Tool
            [ a owl:Class ; owl:complementOf lib:PowerTool ]
        )
    ] .
~~~

**Replace the whole block** with these two lines. Keeping the class name lets us run the very same commands. Here `owl:equivalentClass` works in both directions. Ruling out power tool membership now gets an object into this class. Membership in this class also rules out being a power tool. The word `Tool` in the class name adds no requirement to be a tool.

~~~turtle
lib:NonPowerTool a owl:Class ;
    owl:equivalentClass [ a owl:Class ; owl:complementOf lib:PowerTool ] .
~~~

Save and repeat the five commands. Which result changed? Replace those two lines with the original block, save and run the last command once more.

<details>
<summary>Compare results and recover from two editing mistakes</summary>

| Definition | Wrench | Drill | Unspecified tool | East branch a power tool? | East branch on the packing list? |
| --- | --- | --- | --- | --- | --- |
| Original | YES | NO | UNKNOWN | NO | NO |
| Shortcut | YES | NO | UNKNOWN | NO | YES |

The last answer should return to `NO` after the restore. If it never changed, check that your editor and the commands both point to `study/scope.ttl`.

- **`Not enough operands`**. Deleting only the `lib:Tool` line leaves one operand. An [OWL 2 intersection](https://www.w3.org/TR/owl2-syntax/#Intersection_of_Class_Expressions) requires at least two. The probe stopped at the structural check. Replace the whole block.
- **`INCONSISTENT`**. Did you append the two lines at the end? Both definitions apply together. The new one puts the branch in `NonPowerTool`, and the old one then requires it to be a tool. This contradicts disjointness. Start from a fresh copy and keep just one definition.

</details>

**How would you test the agent?** Of these four candidates, recommend only the wrench. Ask the agent to name the missing evidence for the unspecified tool and to explain why the east branch is a place outside the requested category. An assertion that both are absent from the list misses the distinction between uncertainty and exclusion.

**Transfer the test to a training platform.** Find courses you can prove fall outside the paid course category. Free courses and paid courses are disjoint subclasses of Course. A is a free course. All we know about B is that it is a course. C is a meeting room, a venue. Venues and courses are disjoint. Write the condition. Which candidate would expose a missing part of it?

<details>
<summary>Check your rule with the same kind of counterexample</summary>

`Course and (not PaidCourse)` includes A, leaves B undecided and rules out C. Drop `Course` and C gets in while B stays undecided. A test set containing only courses would miss the mistake.

</details>

[Primer §5.1](https://www.w3.org/TR/owl2-primer/#Complex_Classes) · [OWL 2 Direct Semantics, intersection and complement in Table 4](https://www.w3.org/TR/owl2-direct-semantics/#Class_Expressions)

---

[← Previous · 7. Write your first OWL axioms](07-core-owl.md) · [Next · 8.2. Only branch sites or at least one branch site? →](08b-restrictions.md)
