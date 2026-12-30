# 3. Reason by looking for counterexamples

[简体中文](../../zh-CN/book/03-thinking-in-models.md) · [Learning path](../../../README.md) · [Glossary](reference.md) · [Topic map](coverage.md)

The desk assistant searches the East Site records and finds zero rows. A customer asks, “So T-101 definitely isn’t at East?” The search could have missed a record. The file might omit the location. A separate record might explicitly rule out East. Even a record placing the drill at West leaves East possible if multiple sites are allowed.

<a name="p-3"></a>

## Look for a situation in which all the assumptions are true

Suppose you know that T-101 is a drill and that every drill is a power tool. Try to imagine a situation where both claims hold and T-101 is outside the class Power Tool. You cannot. The second statement places every member of Drill within Power Tool. We say that the given statements **entail** the conclusion.

An **interpretation** tells us what the individuals, classes, and properties refer to. An interpretation that satisfies every axiom is a **model** of those axioms. Entailment asks what holds in every such model.

Try the same method with “T-101 is at East Site.” For this exercise set aside the location record from Chapter 1. Imagine two distinct sites. One situation puts the drill only at East Site. Another puts it only at West Site. Both fit our two original statements, so neither the East Site claim nor its negation follows.

### Try two possible situations on the same sheet

Cover the location record from Chapter 1. Keep just the two premises above. The sketches describe two possible situations. For this comparison assume distinct sites and take each sketch to give the entire location of the drill in its own situation.

```mermaid
flowchart LR
    a["Case A · T-101"] -->|only kept at| e["East"]
    b["Case B · T-101"] -->|only kept at| w["West"]
    a -->|instance of| d["Drill"]
    b -->|instance of| d
    d -->|subclass of| p["Power tool"]
```

Consider the cases separately. Restore the East fact and case B no longer fits. East now follows. Without a limit on the number of sites, an additional site is still possible. Withholding a fact and asserting its negation rule out different situations.

| Question | Test | What happens here |
| --- | --- | --- |
| Does a claim follow? | It holds in every model of the assumptions | T-101 is a power tool |
| Does its negation follow? | The negation holds in every model | You need additional evidence to rule out East Site |
| Are both undecided? | You can find a model for each possibility | The graph leaves the location open |
| Are the assumptions inconsistent? | No model can satisfy all of them | For example, add both the East Site claim and its explicit negation |

The **open-world assumption** allows a graph to describe only part of the world. The actual drill has some state, and your graph may leave several states possible. Where you have trustworthy negative facts or know a particular part of the data is complete, you can model that information explicitly.

## Can an assistant say “no” when a search returns zero rows?

A customer asks, “Does loan 17 also include the wrench?” We know the loan includes a drill. The drill and wrench are distinct tools. **This loan can cover more than one tool.** Keep the question fixed and make two evidence cards.

- The **positive card** says “Loan 17 includes the wrench.”
- The **negative card** says “Loan 17 explicitly excludes the wrench.” This is a **negative assertion**. You need a source for it. A failed search for the positive card cannot supply that source.

A simple search looks only for the positive card and returns one row if it finds it. Draw four boxes. Put just the negative card in A, neither in B, just the positive card in C and both in D. Write a row count and a reply to the customer in each box. **Which boxes have the same count but need different replies?**

<details>
<summary>Check the evidence behind each reply</summary>

| Case | Rows | Reasoner check | What the assistant can say |
| --- | ---: | --- | --- |
| A Negative only | 0 | `NO` | This loan explicitly excludes the wrench. |
| B Neither | 0 | `UNKNOWN` | I can confirm the drill. I need the original record to check the wrench. |
| C Positive only | 1 | `YES` | The loan includes both the drill and the wrench. |
| D Both | 1 | `INCONSISTENT` | The records conflict. Let's pause and check both sources. |

**How do you prove B is undecided?** Sketch one loan with just the drill and another with both tools. Each fits B, yet they give opposite answers. The negative card in A rules out the second sketch. The positive card in C rules out the first. In D every possible loan would have to include and exclude the same wrench at once.

Check that the premises can hold together first. Then ask what proves the claim and what proves its negation. If you answered “no” in B, look for the premise that forbids borrowing a second tool. If you answered “yes” in D, check whether your search ever examined the negative card.

</details>

<a name="evidence-lab"></a>

<details>
<summary>Optional lab · Reproduce all four cases with the course files, now or after Chapter 7</summary>

Follow the [first two steps of Chapter 6](06-rdf-to-owl.md#desk) for Python and `study/`, then [Chapter 7](07-core-owl.md#probe) to set up and verify Java and `robot.jar`. Work from the repository root. Back up any previous work with the same filenames. Save a copy of the [full example](../../../examples/owl2/library.ttl) as `study/evidence.ttl`. Edit only this copy. Keep the drill entry throughout. The one-tool limit applies to `SingleToolLoan`. Nothing in the file requires `loan17` to be a single-tool loan.

Find these four lines near the end of the copy. Read the subject `loan17`, the relationship `forTool` and the object `wrench`. The opening `NegativePropertyAssertion` negates the whole relationship. Together the lines form one negative card.

~~~turtle
[] a owl:NegativePropertyAssertion ;
    owl:sourceIndividual lib:loan17 ;
    owl:assertionProperty lib:forTool ;
    owl:targetIndividual lib:wrench .
~~~

Here is the positive card. Save it for step C.

~~~turtle
lib:loan17 lib:forTool lib:wrench .
~~~

Save this query in `study/wrench.rq`. `VALUES` fixes the loan. The next line looks only for a positive link from that loan to the wrench.

~~~sparql
PREFIX lib: <https://example.org/ontology-course/library#>
SELECT ?loan WHERE {
  VALUES ?loan { lib:loan17 }
  ?loan lib:forTool lib:wrench .
}
~~~

Run the same two commands after each save. The first counts matches in the raw graph. The second asks a reasoner to check the whole file.

~~~sh
python examples/practice.py query study/evidence.ttl study/wrench.rq
java -cp study/robot.jar examples/Probe.java study/evidence.ttl loan17 forTool wrench
~~~

1. **A**　Run both commands on the untouched copy. Check the first row of the table.
2. **B**　Remove all four lines of the negative card. Save and rerun. Still seeing `NO`? Check which file you edited.
3. **C**　Append the positive card on a new line to B. Save and rerun. Still getting zero rows? Check capitalization and the final period.
4. **D**　Keep the positive card and paste all four negative lines back at the end. The query still finds a row. The second command exits with a nonzero status. Look for `INCONSISTENT` in the exception. A spelling or parsing error doesn't count.

**Try a one-tool limit.** Remove both cards from D. Check that you are back at B with zero rows and `UNKNOWN`. Now add only the line below. It says this loan covers exactly one tool. Will the row count change? Do you still need a negative card to answer “no”?

~~~turtle
lib:loan17 a lib:SingleToolLoan .
~~~

Run both commands again. Expect zero rows and `NO`. The loan includes the drill, and the file says the wrench is distinct from the drill (`owl:differentFrom`). Including the wrench would exceed the one-tool limit. This time you **derived a negative** and can point to all three premises.

**Will removing the statement of difference change the answer?** Keep the one-tool limit and the drill entry, with neither card present. Make these two edits in sequence. Predict the result, save and run both commands after each edit.

1. In the `lib:wrench` record, remove `owl:differentFrom lib:drill .` and replace the semicolon at the end of the preceding `lib:assetCode "T-101"` line with a period. You still get zero rows and `NO`. Another proof survives. The drill is a power tool and the wrench is a hand tool. [These classes are disjoint](https://www.w3.org/TR/owl2-direct-semantics/#Class_Expression_Axioms), so no single item can belong to both.
2. In the `lib:HandTool a owl:Class` block only, remove `owl:disjointWith lib:PowerTool .` and again end the preceding line with a period. Now you get zero rows and `UNKNOWN`. Two readings fit. If both names refer to one item, the single slot already covers it. If they refer to different items, the wrench is excluded. Removing evidence of difference does not establish identity.

These edits test which premises a proof needs. Restore A by copying the original over `study/evidence.ttl`. Run both commands to confirm zero rows and `NO`.

</details>

<a name="zero-rows"></a>

### How can four empty results lead to four different answers?

The desk record `desk17` lists the wrench. The warehouse record `loan17` lists just the drill and allows multiple tools. The assistant searches for a direct link from `loan17` to the wrench. Both identifiers end in 17. Can we use the desk entry to answer the warehouse question?

On paper, answer “Does `loan17` include the wrench?” four times. ① Nobody has checked the two IDs. ② The original receipt confirms they refer to the same loan. ③ The warehouse also supplies a negative card for `loan17`. ④ In a copy, withdraw only the identity confirmation from step ②. Keep the negative card.

<details>
<summary>Check each reply against the evidence that changed</summary>

| Step | Raw rows | Reasoner check | What to tell the desk |
| --- | ---: | --- | --- |
| ① Only the desk lists the wrench | 0 | `UNKNOWN` | The matching digits cannot establish that these records describe the same loan |
| ② Same loan confirmed | 0 | `YES` | The desk entry puts the wrench on the loan the warehouse calls `loan17` |
| ③ Add the negative card | 0 | `INCONSISTENT` | The same loan includes and excludes the wrench. Pause and check both sources |
| ④ Suppose we lack the identity confirmation | 0 | `NO` | The warehouse explicitly excludes the wrench. The desk entry remains, but we can no longer attribute it to this loan |

**Why doesn't step ② return one row?** The query looks in the file for `loan17 → forTool → wrench`. All four versions contain `desk17 → forTool → wrench` instead. The reasoner can also use the evidence that both names refer to the same loan. Drawing that conclusion leaves the original file unchanged. Step ④ tests a premise. In a real conflict, reconcile the sources before changing any evidence.

</details>

<details>
<summary>Optional replay · Use the same copy, query and two commands as above</summary>

Use the files and commands from the [four-case lab](#evidence-lab). Start from a fresh copy of A and remove the four negative lines to get B. Check for zero rows and `UNKNOWN`. There is no one-tool limit here. Save and rerun both commands after each step. Keep `loan17` in the query and in the Java command throughout.

① Append the desk record on a new line in `study/evidence.ttl`.

~~~turtle
lib:desk17 a owl:NamedIndividual ; lib:forTool lib:wrench .
~~~

② Add this line to record the verified identity. Use `owl:sameAs` only when two names refer to the same object. A possible match is insufficient.

~~~turtle
lib:desk17 owl:sameAs lib:loan17 .
~~~

③ Paste back all four negative lines. The second command should exit with a nonzero status and report `INCONSISTENT`.

④ Remove just the `owl:sameAs` line from step ②. Keep the desk entry and the negative card. If you get a row at any step, check whether you used `lib:loan17` as the subject of the desk entry or left the positive card from C in place. Restore A from the original file when done.

</details>

## When the drill moves, how do we retire an old conclusion?

On Monday we assert that the drill is at East Site. On Tuesday we add that it is at West Site. Keep both statements as current facts and the first conclusion still follows. Adding axioms preserves earlier entailments. This property is called **monotonicity**. Requiring exactly one location and stating that the sites are distinct would introduce a contradiction.

To answer “Where is it now?” the stock system can maintain a current snapshot, withdrawing the outdated location on a move. To answer historical questions as well, give each move an identity, a source, a destination, and a timestamp, then query for the time you care about. Choose according to the evidence you need to preserve.

## Something can be required to exist without a recorded value

Add “Every Stored Tool is kept at at least one Site” and “T-101 is a Stored Tool.” A site must exist in every model. Its name remains unknown. A query for an explicit site in the graph can still return no row. To enforce that a submission includes an actual site value, validate the submission graph with SHACL or with the application.

Compare two rules about a toolbox. “Everything inside is a tool” allows an empty box. “There is at least one tool inside” provides evidence of contents. Later you will write these conditions using `only` and `some`.

## Two names can refer to one item

The asset register calls a drill T-101, and a repair system calls it R-44. Names can differ while identifying one physical item. OWL does not generally assume that different names denote different things. If you assert that a drill has at most one current storage site and give two site identifiers, OWL can reconcile the two statements by identifying the sites. If those sites really are distinct, record that fact and inspect the resulting inconsistency.

## Separate two kinds of trouble

The library says that Site and Physical Tool are disjoint. A class defined as the intersection of those two classes cannot have a member. It is **unsatisfiable**, but an ontology containing this empty class can still be consistent. Adding T-101 as a member would make the whole ontology **inconsistent**, because no model could contain that member.

Consistency alone cannot tell you if you represented the domain correctly. If someone classifies a person as equipment and the axioms allow it, OWL can find an interpretation in which that is true. Use business counterexamples to challenge definitions that are consistent yet too broad.

## Work an example without syntax

A tool has at most one storage site. It is kept at East Site and also at West Site. Describe a situation that satisfies all three assertions. Then add one fact that makes this impossible.

<details>
<summary>Show a hint</summary>

Try giving one place two names. Which extra fact would rule that out?

</details>

<details>
<summary>Worked answer</summary>

Treat East Site and West Site as two identifiers for the same place. This fits the at-most-one condition. Declare the sites different and the joint assertions can no longer be satisfied. If the real tool can occupy several sites over time, review whether the axiom should instead describe its current location.

</details>

## How much evidence rules out a possibility?

S1 and S2 are tools. W1 concerns S1, each repair ticket concerns exactly one item, and S1 and S2 are explicitly distinct. Mark each claim ✓, ✗ or ? — “W1 concerns S2” and “S2 has a repair ticket.” Do they get the same mark?

<details>
<summary>Compare one specific ticket with the existence of any ticket</summary>

| Situation satisfying every premise | W1 concerns S2 | Some ticket concerns S2 |
| --- | --- | --- |
| Only W1, concerning S1 | No | No |
| Also an unsynced W2 concerning S2 | No | Yes |

The ✗ in the middle column needs a proof. If W1 also concerned S2, the upper bound would force S1 and S2 to be identical, contradicting their stated difference. The last column gets ?. Each row rules out certainty in one direction. Two examples with “no” alone could never prove “always no.”

Use just the W1 premises here. They assign no disjoint types to S1 and S2. Remove only the assertion of difference. The identifiers could now refer to one item and the middle column becomes ? too. This is the evidence we will need when counting objects in [Lesson 8.3](08c-cardinality.md).

</details>

## Back to the opening order. Do the two exclusions mean the same thing?

Order `SO-1042/10` needs F7. The plan leaves out nine units from B13 and six from B14 at East. Sales asks, “Can you confirm B13 was unreleased? Can you confirm B14 is incompatible with F7?” Write one reply to each question using these facts.

- In the [stock file](../../../examples/fulfillment/data/wms.csv), B13 is on `HOLD`, which the import maps to quarantine. B14 passed inspection and carries code M-C.
- The [catalog](../../../examples/fulfillment/data/catalog.csv) lists M-C as approved for F9.
- The [model](../../../examples/fulfillment/model.ttl) makes quarantine and release disjoint. A lot cannot have both statuses in this snapshot. A product can match multiple specifications.

<details>
<summary>Check whether your reply turned a planning decision into a product claim</summary>

**B13**　We can rule out release in this snapshot. Assuming it was released would contradict its quarantine record and the disjointness rule.

**B14**　We found approval for F9. A product that matches only F9 and one that matches both F9 and F7 would each fit the evidence. Ask the product team for the F7 approval record. A claim of proven incompatibility would go too far.

In the [lot query](../../../examples/fulfillment/lots.rq), `released=false` and `matched=false` each report a missing positive match. Ruling out release for B13 takes the additional quarantine record and rule. Both lots lack a required positive match, so only B11 and B12 count, **4 + 2 = 6 units**. A proposal reserves no stock. [Chapter 19](19-decision.md) walks through the two rows.

</details>

**Keep for the next step**　Check whether the premises can hold together. If they conflict, identify the conflicting premises first. Once the check passes, mark each claim ✓ for entailed, ✗ for a proved negative or ? when neither follows.

[Primer §3](https://www.w3.org/TR/owl2-primer/#Modeling_Knowledge:_Basic_Notions) · [Primer §4.4](https://www.w3.org/TR/owl2-primer/#Object_Properties) · [OWL 2 Direct Semantics §2.3.6](https://www.w3.org/TR/owl2-direct-semantics/#Assertions) · [SPARQL §5.1](https://www.w3.org/TR/sparql11-query/#BasicGraphPatterns)

---

[← Previous · 2. Classes, individuals, properties, and axioms](02-building-blocks.md) · [Next · 4. Put the ontology in a system →](04-place-in-stack.md)
