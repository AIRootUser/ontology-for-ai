# 8.3. Does one record mean exactly one item?

[简体中文](../../zh-CN/book/08c-cardinality.md) · [Learning path](../../../README.md) · [Glossary](reference.md) · [Topic map](coverage.md)

<a name="p-5-3"></a>

Loan 17 lists a drill. Can you promise that the loan contains just one tool? Try adding a different ladder to the same loan. If all the premises still hold, your promise needs more evidence.

```mermaid
flowchart LR
    a["Exactly one"] --> b["At least one"]
    a --> c["At most one"]
    b --> d["One tool link is evidence"]
    c --> e["Rule out a distinct second tool"]
```

## Count distinct items, and say which kind counts

The property `forTool` links a loan to a tool.

| Expression | Constraint |
| --- | --- |
| `forTool min 2 Tool` | At least two distinct fillers that are Tools |
| `forTool max 1 Tool` | At most one filler that is a Tool |
| `forTool exactly 1 Tool` | At least one and at most one filler of class Tool |
| `forTool exactly 1` | Exactly one filler regardless of its type |

The first three are **qualified cardinality** expressions. The last uses no specific filler class. The sample gives `forTool` a global Tool range, so all its fillers count as Tools. With a generic property such as “relates to asset,” an exact count of one Tool can permit a manual and a charger as other fillers if they are outside Tool.

Two kinds of evidence are easy to overread:

1. One visible edge establishes at least one filler. It provides no upper bound by itself.
2. Two names do not establish two distinct fillers. Look for a difference assertion or for other axioms that prevent the objects from being the same.

The [complete sample](../../../examples/owl2/library.ttl) types `futureLoan` as a Single Tool Loan. It must have a tool even though the file gives no filler name. The explicit drill edge for `loan17` does not identify loan 17 as a Single Tool Loan. Its negative assertion rules out the wrench, and other tools may still be possible.

<a name="task-08-c"></a>

**Try it · 08-C**　“A tool has exactly one known site.” Express a logical requirement and a submission requirement. What happens with two different IRIs?

<details>
<summary>Show a hint</summary>

Distinguish two RDF nodes from two individuals proved distinct.

</details>

<details>
<summary>Check your reasoning</summary>

On a simple property use `keptAt exactly 1 Site`. A site must exist even if unnamed. Two site fillers must co-refer under this upper bound. Requiring them to differ produces a contradiction. For submissions use SHACL `sh:minCount 1`, `sh:maxCount 1`, `sh:nodeKind sh:IRI` and `sh:class lib:Site`. In the original graph before any node merging, two distinct IRIs violate the count.

</details>

## Supply half of a proof

Prepare the [Chapter 7 probe](07-core-owl.md#probe) and ask both questions using a clean copy of `study/library.ttl`. The first lacks an upper bound. The second lacks a name. Both answers are UNKNOWN.

~~~sh
java -cp study/robot.jar examples/Probe.java study/library.ttl loan17 a SingleToolLoan
java -cp study/robot.jar examples/Probe.java study/library.ttl futureLoan forTool wrench
~~~

Give `loan17` just an upper bound. The third line selects Tool fillers for counting. The fourth uses `maxQualifiedCardinality` to set the upper bound to one. Append the block to `study/library.ttl` and ask the first question again. Which old fact supplied the lower bound?

~~~turtle
lib:loan17 a [ a owl:Restriction ;
    owl:onProperty lib:forTool ;
    owl:onClass lib:Tool ;
    owl:maxQualifiedCardinality "1"^^xsd:nonNegativeInteger ] .
~~~

The existing `forTool drill` supplies at least one. Add at most one and the result becomes YES. Remove that block. Test the upper bound from another angle by adding `lib:futureLoan lib:forTool lib:drill, lib:wrench .`. Repeat the second question for INCONSISTENT. The wrench and drill are explicitly different. Try `drill` and `drillFromRepair` instead. The issuer and asset code match, so the key in the full model already identifies these names as the same drill. The second answer becomes NO because the only place is taken by a drill known to differ from the wrench. Remove the test line.

<a name="site-count"></a>

## May an agent merge two location records?

The asset register requires this tool to have exactly one current storage location. A submission must supply one location ID. An import lists both East (`eastSite`) and the depot (`depot`). An agent suggests merging the master records because the reasoner says the IDs refer to the same place.

**Try it on paper before installing anything.** Both IDs name sites. We have no independent evidence about whether they name the same place. Each submission below has two lines. Which one fails the count check? Which one forces the reasoner to identify the depot with East?

| Submission | First location | Second location |
| --- | --- | --- |
| A | eastSite | eastSite |
| B | eastSite | depot |

<details>
<summary>Count lines in the file, values in the graph and places in the model</summary>

- A repeats one fact. An [RDF graph is a set of triples](https://www.w3.org/TR/rdf11-concepts/#section-rdf-graph), so the second copy adds no value. A passes the count check. Nothing links this tool to the depot, so we cannot tell whether the IDs name the same place.
- B has two distinct IRIs in the raw graph. That exceeds the submission limit. If the exact count and both storage links are correct, the two names must refer to the same site. Otherwise the tool would have two distinct locations.

The identity conclusion depends on the premises. The IDs could be aliases. The import could also have included a past location. The inference alone cannot tell you which explanation fits the records.

</details>

### Prepare two files

Follow [Chapter 7](07-core-owl.md#probe) to prepare Python, `study/`, JDK 17 and `study/robot.jar`. **Save a copy** of the original [library.ttl](../../../examples/owl2/library.ttl) as `study/site-count.ttl`. The copy from the [previous lesson](08b-restrictions.md#second-site) already declares the sites different and would introduce a conflict too early.

**File 1 contains the facts and the OWL rule.** Append the following to `study/site-count.ttl` on a new line. The first statement introduces the depot. The original file already lists East as a branch. The tool under review is `unlocatedTool`. Inside the brackets, read which property to follow, which class to count and the exact number required. We have yet to give this tool a location ID.

~~~turtle
lib:depot a owl:NamedIndividual, lib:Site .
lib:unlocatedTool a [
    a owl:Restriction ;
    owl:onProperty lib:keptAt ;
    owl:onClass lib:Site ;
    owl:qualifiedCardinality "1"^^xsd:nonNegativeInteger
] .
~~~

**File 2 checks the submission.** Create `study/site-shape.ttl` containing just the block below. `sh:targetNode` selects this one tool and `sh:path` selects the field to check. Both the minimum and maximum are one. The value must be an IRI for a site. East passes the class check because it is a branch and the input graph declares BranchSite a subclass of Site.

~~~turtle
@prefix lib: <https://example.org/ontology-course/library#> .
@prefix sh: <http://www.w3.org/ns/shacl#> .

lib:LocationShape a sh:NodeShape ;
    sh:targetNode lib:unlocatedTool ;
    sh:property [
        sh:path lib:keptAt ;
        sh:minCount 1 ;
        sh:maxCount 1 ;
        sh:nodeKind sh:IRI ;
        sh:class lib:Site
    ] .
~~~

### Ask the same two questions after every change

Run the commands **one at a time** from the repository root. The first checks the submitted graph with SHACL. The `-i none` flag disables pre-inference. The second asks HermiT whether the two IDs must refer to the same place. Run it even when the first reports a violation.

~~~sh
python -m pyshacl -i none -s study/site-shape.ttl study/site-count.ttl
java -cp study/robot.jar examples/Probe.java study/site-count.ttl depot same eastSite
~~~

On the first run, find `Conforms: False`, `MinCountConstraintComponent`, `Focus Node: lib:unlocatedTool` and `Result Path: lib:keptAt`. They tell you which object is missing a value for which field. The second command should return `UNKNOWN`.

**If OWL requires exactly one site, where is it?** Before adding a location ID, ask two extra questions.

~~~sh
java -cp study/robot.jar examples/Probe.java study/site-count.ttl unlocatedTool a StoredTool
java -cp study/robot.jar examples/Probe.java study/site-count.ttl unlocatedTool keptAt eastSite
~~~

The first answer is `YES`. This tool has at least one storage site, satisfying the definition of `StoredTool`. The second is `UNKNOWN`. Knowing a site exists gives us no basis to pick East. The agent cannot fill in the ID for us.

### Start with a duplicate and change one thing at a time

Edit only `study/site-count.ttl`. After each step save, repeat the **SHACL and `depot same eastSite`** commands and record the results side by side.

1. Append `lib:unlocatedTool lib:keptAt lib:eastSite .` on its own line.
2. Repeat that line exactly to make submission A.
3. In the second copy alone, change the final `lib:eastSite` to `lib:depot` to make submission B.
4. In the location restriction you added, replace `owl:qualifiedCardinality` with `owl:minQualifiedCardinality`. Keep the number 1. This now says at least one. Leave the original loan restriction alone.
5. Append `lib:depot owl:differentFrom lib:eastSite .` on a new line to record independent confirmation that these sites differ.
6. Keep that evidence and restore the predicate from step 4 to `owl:qualifiedCardinality`.
7. Suppose a transfer record confirms the depot was last month’s location. Remove only `lib:unlocatedTool lib:keptAt lib:depot .`. Keep the depot and the statement that the two sites differ.

<details>
<summary>Check eight runs and find the step where the identity proof disappears</summary>

Pass means `Conforms: True`. Look for `MinCount` when a value is missing and `MaxCount` when there are too many.

| File state | Location values in the raw graph | SHACL | depot same eastSite |
| --- | ---: | --- | --- |
| Initial | 0 | MinCount | UNKNOWN |
| 1 · East alone | 1 | Pass | UNKNOWN |
| 2 · A, East repeated | 1 | Pass | UNKNOWN |
| 3 · B, two IDs | 2 | MaxCount | YES |
| 4 · At least one | 2 | MaxCount | UNKNOWN |
| 5 · Confirm distinct sites | 2 | MaxCount | NO |
| 6 · Restore exactly one | 2 | MaxCount | INCONSISTENT |
| 7 · Remove the old link | 1 | Pass | NO |

The same two IDs are present in steps 3 and 4. The SHACL limit stays at one, so both submissions fail. Removing the OWL upper bound removes the proof of identity. Only in step 5 does independent evidence turn uncertainty into a proved negative.

In step 6 the probe exits with an `INCONSISTENT` exception. A single slot, two storage links and two provably different sites cannot all hold together. If you see the conflict in step 3, look for a leftover `owl:differentFrom` from the previous lesson. If step 7 still exceeds the limit, check whether you removed the depot’s type while leaving the storage link intact.

</details>

**What should the agent do?** In step 3, report both IDs and the count violation. Ask the owner to check aliases, transfer dates and whether the limit applies at one point in time. In step 7 the transfer record identifies the link to correct. Preserve the history and follow the approval process for corrections. An inference alone cannot authorize a master data merge.

**Transfer the test to order fulfillment.** An order must have exactly one billing customer. The import contains one customer IRI from CRM and another from finance. Both are typed as customers. No one has verified their identity independently. OWL infers that the names refer to the same customer. The raw graph fails `maxCount 1`. What should the invoicing agent do first?

<details>
<summary>Check the evidence needed before invoicing</summary>

Hold the invoice. Check the billing party on the order and the verified mapping between systems. For confirmed aliases, use the approved mapping to submit one canonical ID and preserve its links to both source IDs. For different customers, investigate the order and import records before choosing a customer or changing master data.

</details>

[Primer §5.3](https://www.w3.org/TR/owl2-primer/#Property_Cardinality_Restrictions) · [OWL 2 Direct Semantics, Table 4](https://www.w3.org/TR/owl2-direct-semantics/#Class_Expressions) · [SHACL cardinality constraints](https://www.w3.org/TR/shacl/#core-components-count)

---

[← Previous · 8.2. Only branch sites or at least one branch site?](08b-restrictions.md) · [Next · 8.4. How many distinct states are on the list? →](08d-enumeration.md)
