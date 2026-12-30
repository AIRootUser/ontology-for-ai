# 8.2. Only branch sites or at least one branch site?

[简体中文](../../zh-CN/book/08b-restrictions.md) · [Learning path](../../../README.md) · [Glossary](reference.md) · [Topic map](coverage.md)

<a name="p-5-2"></a>

The coordinator says every storage location of this tool must be a branch. Does a branch actually store it? Try to satisfy the instruction in two ways.

## Two situations that obey the rule

```mermaid
flowchart LR
    r["Only branch sites"] --> a["A · No locations at all"]
    r --> b["B · Kept at East branch"]
    a --> c["No offending location"]
    b --> c
```

In A there are no locations, so none can violate the rule. In B every location qualifies. Both satisfy `only`. Adding `some` rules out A. A missing entry alone cannot tell you which situation holds.

Now reverse the question. A known East branch proves existence. Does it prove that every location is a branch? Imagine an additional site that is not a branch. Unless another axiom rules it out, the universal claim does not follow.

## Ask about the other end of an edge

| Restriction | Read it aloud | Implication |
| --- | --- | --- |
| `keptAt some Site` | At least one `keptAt` edge ends at a Site | When the restriction holds, there must be a site even if you cannot name it |
| `keptAt only BranchSite` | Every `keptAt` edge ends at a Branch Site | This can be true when there are zero such edges |
| `keptAt value eastSite` | One of the fillers is the particular individual East Site | East Site is required and further fillers are allowed |
| `nextStep Self` | The individual has a `nextStep` edge to itself | It describes the individuals with a self-link |

A universal restriction can express local closure. For a particular tool, `keptAt only {eastSite}` says that any storage site it has is East Site. Add `some` or `value` to require that it has one. Observing that the one visible site is East Site does not establish this universal statement, since there might be other sites beyond the visible fact.

Here is the Stored Tool definition in Turtle.

~~~turtle
lib:StoredTool owl:equivalentClass [
    a owl:Class ;
    owl:intersectionOf (
        lib:Tool
        [ a owl:Restriction ;
          owl:onProperty lib:keptAt ;
          owl:someValuesFrom lib:Site ]
    )
] .
~~~

The subproperty axiom gives the drill a `keptAt` relation. East Site is a Site, so the existential restriction holds. The drill is already known to be a Tool, and the equivalence classifies it as a Stored Tool. Replace equivalence with a subclass axiom from Stored Tool to the expression, and the classification no longer follows from those facts.

<a name="task-08-b"></a>

**Try it · 08-B**　The full example types `unlocatedTool` only as Tool. Can we prove that all its locations are Sites? What about BranchSites?

<details>
<summary>Show a hint</summary>

Read the range of `keptAt` in Chapter 7 and check the direction of the subclass axiom.

</details>

<details>
<summary>Check your reasoning</summary>

All locations are Sites because the range applies to every `keptAt` edge. Whether all are BranchSites is unknown. A non-branch Site is possible. Neither conclusion requires a location to exist.

</details>

### Change the premises

Download [restrictions.html](../../../examples/owl2/restrictions.html) using **Download raw file** on GitHub. Open it locally in a browser. Start with `only`, add `some`, then add zero locations. Predict each result before checking. You can also work through the cases below.

<details>
<summary>Results for the paper exercise</summary>

With `only` alone existence is unknown. Add `some` and existence follows, but no particular branch is required. Adding zero locations makes the set inconsistent. With zero locations alone, `only` follows and `some` is refuted.

</details>

## Translate a sentence into a restriction and read it back

“These tools are kept only at branches.” Underline **the starting individual**, **the property** and **the required destination type**. Follow the [Chapter 7 probe setup](07-core-owl.md#probe) and append this block to a clean copy of `study/library.ttl`. The brackets describe a condition. `a` applies it to one tool, leaving the global range of `keptAt` alone.

~~~turtle
lib:unlocatedTool a [
    a owl:Restriction ;
    owl:onProperty lib:keptAt ;
    owl:allValuesFrom lib:BranchSite
] .
~~~

~~~sh
java -cp study/robot.jar examples/Probe.java study/library.ttl unlocatedTool a StoredTool
~~~

| Edit in order and repeat the command at each step | Result | Explanation |
| --- | --- | --- |
| Add only the restriction above | UNKNOWN | Both zero sites and storage at East satisfy the rule |
| Change only `allValuesFrom` to `someValuesFrom` | YES | At least one branch exists and every branch is a Site |
| Keep some and change `owl:equivalentClass` to `rdfs:subClassOf` only in the StoredTool definition | UNKNOWN | A qualifying tool can remain outside StoredTool |

Return to step two. Restore `owl:equivalentClass` and keep `someValuesFrom`. A destination must exist, but you still cannot name East. Confirm UNKNOWN with the next command and remove the appended block. “At least one location and every location a branch” needs both restrictions.

~~~sh
java -cp study/robot.jar examples/Probe.java study/library.ttl unlocatedTool keptAt eastSite
~~~

<a name="second-site"></a>

## The register lists one branch. Why does the reasoner recognize two?

A dispatcher asks an agent, “**Which storage locations for this tool are explicitly listed as branches in the register?**” The tool has two distinct locations. East (`eastSite`) is listed as a branch. The depot (`depot`) is listed only as a site. Every branch is a site. In this exercise the explicit types in the file stand in for the register.

**Predict the results on paper.** A coordinator says at least one location is a branch (`some`), then changes that to every location is a branch (`only`). What if the register later states that the depot is outside the branch class? Ask two questions at each step.

1. Which branches can you list by reading the register directly?
2. Can the reasoner establish that the depot is a branch?

<details>
<summary>Follow the two storage links to check your reasoning</summary>

- `some` requires at least one qualifying location. East already meets the requirement. Whether the depot is a branch remains unknown.
- `only` applies to **every** storage location of this tool. Combine “all its locations are branches” with “the tool is stored at the depot” and the depot must be a branch. An object can be both a Site and a BranchSite. The inference adds no entry to the source file.
- If the register explicitly rules out branch membership for the depot, `only` still entails it. The two claims contradict each other and the ontology is inconsistent. If the actual rule is `some`, East still qualifies and the depot can be ruled out.

The register lists only East as a branch throughout these changes. The two questions can have different answers. Now verify the difference.

</details>

### Keep both storage links and change one condition at a time

If you came straight from the home page, follow [Chapter 7](07-core-owl.md#probe) to prepare Python, `study/`, JDK 17 and `study/robot.jar`. Open the original [library.ttl](../../../examples/owl2/library.ttl) in your editor, **save a copy as** `study/two-sites.ttl` and append the following on a new line. We keep the existing identifier `unlocatedTool` even after adding locations.

~~~turtle
lib:depot a owl:NamedIndividual, lib:Site ;
    owl:differentFrom lib:eastSite .
lib:unlocatedTool lib:keptAt lib:eastSite, lib:depot .
~~~

The comma connects the same tool to both places. `owl:differentFrom` tells us they are distinct. Save this query as `study/listed.rq`. The first pattern finds the tool’s storage locations. The second keeps those with a branch type in the input graph.

~~~sparql
PREFIX lib: <https://example.org/ontology-course/library#>
SELECT ?place WHERE {
  lib:unlocatedTool lib:keptAt ?place .
  ?place a lib:BranchSite .
}
ORDER BY ?place
~~~

Run both commands from the repository root. Save the file and repeat both commands after each change. Leave off `--rl` so the first command reads the original graph directly. The second asks HermiT about the depot’s type. Record your starting results.

~~~sh
python examples/practice.py query study/two-sites.ttl study/listed.rq
java -cp study/robot.jar examples/Probe.java study/two-sites.ttl depot a BranchSite
~~~

**Step 1. Add `some`.** Append this block to `study/two-sites.ttl`.

~~~turtle
lib:unlocatedTool a [
    a owl:Restriction ;
    owl:onProperty lib:keptAt ;
    owl:someValuesFrom lib:BranchSite
] .
~~~

**Step 2. Switch to `only`.** In the block you just added, replace `owl:someValuesFrom` with `owl:allValuesFrom`. Leave the earlier `StoredTool` definition alone. Which command gives a different result?

**Change only the query mode.** Keep the file from step 2 and try the same query once with `--rl`.

~~~sh
python examples/practice.py query study/two-sites.ttl study/listed.rq --rl
~~~

Expect two rows. The program applies OWL RL rules in memory before running the query. Remove `--rl` and run it again. Only East remains. The file is unchanged. Use the original pair of commands for the remaining steps.

**Step 3. Add an explicit negative.** Keep `only` and append this line. The [complement from the previous lesson](08-class-expressions.md#complement-scope) tells us that the depot is known to fall outside the branch class.

~~~turtle
lib:depot a [ a owl:Class ; owl:complementOf lib:BranchSite ] .
~~~

**Step 4. Locate the conflict.** Keep the negative and change just the `allValuesFrom` from step 2 back to `someValuesFrom`. This isolates the conflicting claims. In a real investigation, verify the policy and the source records before changing either.

**Step 5. Compare a real entry.** Keep `some`, delete the entire line from step 3 and run both commands. Now simulate receiving a verified branch entry. Append this line and run both commands once more.

~~~turtle
lib:depot a lib:BranchSite .
~~~

<details>
<summary>Check seven runs and explain the two YES answers</summary>

The query prints full addresses. The table shows the part after `#`.

| File state | Branches listed directly | Is the depot a branch? |
| --- | --- | --- |
| Initial | eastSite | UNKNOWN |
| Add some | eastSite | UNKNOWN |
| Switch to only | eastSite | YES |
| Add an explicit negative to only | eastSite | INCONSISTENT |
| Switch back to some, keep the negative | eastSite | NO |
| Remove the negative | eastSite | UNKNOWN |
| Add the branch entry | depot, eastSite | YES |

The first `YES` depends on the tool’s `only` restriction and the storage link. For the last `YES` you can point straight to a branch type in the register. If the direct query already lists two places in step 2, check for an accidental `--rl` flag or an early branch entry.

At `INCONSISTENT` the probe exits with an exception. The direct query can still read the source records. Pause the business decision and identify the conflicting claims. If the final step still reports a conflict, look for a leftover negative from step 3.

</details>

**Write the agent’s reply to the dispatcher at step 2.** Assume dispatch requires an explicit entry. Explain the evidence behind the reply.

> East is the only location explicitly listed as a branch. The rule that this tool can only be stored at branches implies that the depot is also a branch. Verify the depot’s registration before dispatching there.

**Try a publishing workflow.** A manuscript has two reviewers. A is registered as an editor. B is listed only as an employee. Which rule lets you infer that B is an editor, “at least one reviewer is an editor” or “every reviewer is an editor”? What if HR explicitly rules out that role for B?

<details>
<summary>Check the evidence in the new domain</summary>

A already satisfies “at least one”, leaving B’s role unknown. “Every” implies B is an editor, but gives no evidence of an HR entry. An explicit negative is compatible with “at least one” and contradicts “every”. If publication requires a verified appointment, check the HR record.

</details>

[Primer §5.2](https://www.w3.org/TR/owl2-primer/#Property_Restrictions) · [OWL 2 Direct Semantics, existential and universal restrictions in Table 4](https://www.w3.org/TR/owl2-direct-semantics/#Class_Expressions) · [OWL 2 Manchester Syntax](https://www.w3.org/TR/owl2-manchester-syntax/)

---

[← Previous · 8.1. Combine classes to select tools](08-class-expressions.md) · [Next · 8.3. Does one record mean exactly one item? →](08c-cardinality.md)
