# 5. Design an ontology you can test

[简体中文](../../zh-CN/book/05-design-method.md) · [Learning path](../../../README.md) · [Glossary](reference.md) · [Topic map](coverage.md)

You can design a surprising amount of an ontology before you write a line of OWL. Try the process on a real request from the library coordinator: “Which tools have gone out at least twice this week, and who borrowed each one most recently?”

## Work out what a correct answer looks like

A **competency question** sets a requirement for what the model must express. Write the smallest example that lets you tell a correct answer from an incorrect one.

| Loan | Tool | Borrower | Checkout time | State |
| --- | --- | --- | --- | --- |
| L1 | T-101 | Jo | Monday, 9 a.m. | Returned |
| L2 | T-101 | Lin | Thursday, 2 p.m. | Open |
| L3 | T-102 | Jo | Tuesday, 10 a.m. | Returned |

The answer is T-101, two loans, most recently borrowed by Lin. Loans of a different drill of the same model should not count toward T-101. Count checkouts from midnight June 1, 2026 UTC up to but excluding midnight June 8. A returned item still counts once for that checkout. Keep all ties for latest. The desk supplied the Open state here. Lesson 13.2 has only a return time field, whose absence alone cannot establish that state.

**Could this sample catch a wrong implementation?** One developer counts distinct loan IDs. Another counts distinct borrowers. Both reports look identical. Change just one cell so their results diverge. Write down the row you expect to keep.

<details>
<summary>See one change that separates the two approaches</summary>

Change L2's borrower from Lin to Jo. T-101 still has two loans, L1 and L2, but only one borrower. The report should keep **T-101, two checkouts, Jo most recently on L2**. If T-101 disappears, check whether the report requires two different people.

When you design a test, write down a plausible mistake. Look for one input on which that mistake gives a different answer. Restore Lin on L2 for the rest of the chapter.

</details>

## Compare two representations

Cover the diagram. Draw two borrower arrows and put both dates beside the drill. What ties Jo to Monday? Give each checkout an identifier to keep its facts together.

```mermaid
flowchart LR
    a["L1 · Monday 09:00"] -->|item| x["T-101"]
    b["L2 · Thursday 14:00"] -->|item| x
    a -->|borrower| j["Jo"]
    b -->|borrower| l["Lin"]
    x -->|model| m["D-18"]
    y["T-103"] -->|model| m
```

The sketch isolates the two loans of T-101. Following both arrows from L2 keeps who, what and when together. L3 remains in the table even though we left it out of the drawing.

You could draw an edge from T-101 to Jo labeled “was borrowed by.” It would answer who has ever borrowed that tool. If Jo borrows it twice, recording the same RDF triple twice still gives one edge. The edge cannot express the dates of two separate checkouts.

Give each loan its own identity instead. L1 can link to an item, a borrower, and a time. L2 has its own values. This lets you represent a transaction even if it involves the same tool and person as an earlier one. A stable loan number from the source system can help you assign the loan an IRI. This is a common way to model a relation with more than two participants or details.

## Choose how to implement and test each rule

| Requirement | Implementation and test |
| --- | --- |
| A loan is a kind of event | An OWL subclass axiom, with L1 as a test individual |
| An imported loan must supply a tool and checkout time | A SHACL shape, tested by removing L1's timestamp |
| Two active loans cannot reserve the same tool concurrently | A transaction constraint, tested with simultaneous requests |
| Tools checked out at least twice this week | An aggregate query within a time window, tested on the table above |
| Same model does not imply same physical tool | Distinguish T-101 from T-103 and verify that the model does not merge them |

Keep one intended entailment, one non-entailment, and one failure case for rules you care about. A counterexample explains non-entailment. Two identical-model drills can be distinct. Give each an identifier and explicitly distinguish them in a test to detect an accidental equality axiom.

## Record the domain decisions

For each term, keep a short definition, a positive example, and a near miss. For each important axiom, keep a competency question or a regression case. Before reusing vocabulary, check its meaning, domain and range, and the axioms that come into scope via imports. Version the example data, queries, shapes, and expected answers with the ontology so that a future definition change is reviewable.

## Stage 1 review

Answer these on paper before learning any RDF syntax.

1. How would you represent two drills of the same model that have each been borrowed twice?
2. A submission has no return date. Does that establish that the tool is still out? What extra information would help?
3. How would you test “every Loan involves a Tool” and “every submission must include a tool identifier”?

<details>
<summary>Show a hint</summary>

Count objects and events separately. Distinguish an empty field from a known absence, then compare requirements on reality with requirements on a submission.

</details>

<details>
<summary>Worked answers</summary>

1. Give the two physical items and their shared model separate identities. Represent all four loans, each linked to its item and dated individually. Calculate the counts with a query.
2. The date may be missing. Look for a reliable current status, a complete return log, or an explicit rule about what a missing value means in that source.
3. State and reason about the domain requirement in OWL, for example with an existential restriction. Check the actual identifier in the submitted graph with SHACL or in the application.

</details>

<a name="task-05-b"></a>

**Try it · 05-B**　A library has two copies of one edition with the same ISBN. You find a loan record for just one. Draw a model that supports returns. Is the other copy definitely available today?

<details>
<summary>Show a hint</summary>

Replace D-18 with an edition and the two drills with copies. Imagine a reservation for the second copy that has not synced.

</details>

<details>
<summary>Check your reasoning</summary>

Attach the ISBN to the edition, give each copy an identity, and link the loan to one copy. A pending reservation can make the other copy unavailable.

**Ready to continue?** Distinguish edition and copy, attach the event to the correct copy, and give a counterexample to guaranteed availability. Review Chapter 1 for identity, redraw L1 and L2 for events, or revisit the two situations in Chapter 3 for evidence.

</details>

## Close the example and hand over a design someone can disprove

Return to the repair sheet. Two more tickets arrive. W2 concerns S1 on Thursday and W3 concerns S2 on Tuesday. All three tickets opened independently this week. Monday's W1 has closed. “Which items had at least two tickets opened this week, and which ticket was latest?” Write **one question, the minimum links, one expected row and a change that should alter the answer**. Explain which missing field would make the question impossible to answer.

<details>
<summary>Test your design with three changes</summary>

Use one ticket per event. Link its identifier to the item and opening time. S1 groups W1 and W2, latest W2. S2 has only W3. Grouping by model would give M8 three tickets. Keeping only open tickets would lose W1.

1. Re-send W1. The count stays at two. Three suggests you counted import rows.
2. Change only W2's item to S2. Expect S2, two tickets, W2. If S1 still wins, check whether the link belongs to the ticket or to the model.
3. Restore the item and remove W2's time. You can no longer assign W2 to the week. Flag the gap. Import time cannot stand in for opening time.

If you drew just “tool has ticket,” follow that arrow and try to identify the timestamp that decides “latest.” Giving each event an identity keeps its people, item and time together. The [repair assessment](11b-repair.md) will read the link in the other direction, from tool to ticket.

</details>

Keep the three loan records L1, L2 and L3. [Lesson 13.2](13b-weekly.md) turns this question into a working report and tests it with multiple tags and tied times.

<a name="returns"></a>

## Change domains and design a returns report for an AI assistant

A support lead asks, “List products returned at least twice this week. Include the latest return so I can investigate.” You have this synthetic export. A SKU identifies a product. Times are in UTC. One return can have several lines, and line numbers start over on each document.

| Return | Line | Accepted in June 2026 | SKU | Units |
| --- | --- | --- | --- | ---: |
| R1 | 10 | 04 at 14:00 | A | 2 |
| R1 | 20 | 04 at 14:00 | A | 1 |
| R1 | 30 | 04 at 14:00 | B | 1 |
| R2 | 10 | 01 at 09:00 | B | 1 |
| R3 | 10 | 05 at 11:00 | C | 2 |

Before drawing anything, imagine you can ask the lead **one question**. What would it be? Use A and C to show why the answer matters.

<details>
<summary>Compare three answers and get the lead's counting rule</summary>

“Three units of A came back on two lines of one return. Does that count as one, two or three?” A concrete example lets the lead choose between reports that would give different answers.

| What we count per SKU | A | B | C | Products that qualify |
| --- | ---: | ---: | ---: | --- |
| Units returned | 3 | 2 | 2 | A, B, C |
| Lines | 2 | 2 | 1 | A, B |
| Distinct return documents | 1 | 2 | 1 | B |

The lead chooses **distinct return documents**. Use the same UTC week as before. Include returns accepted at or after midnight June 1 and before midnight June 8. For each SKU, keep all documents tied for the latest acceptance time within that week. Each document has one acceptance time and an ID unique within this system.

</details>

**Write a design of your own.** Give four short answers on paper. What counts as one occurrence? What needs an identity? Which result do you expect and which lines support it? What single cell could you edit to change which product qualifies? If the lead also wants unit totals tomorrow, what would your model have to preserve?

<details>
<summary>Compare designs and check what each link preserves</summary>

Rewrite the request as a testable **competency question**. “Which SKUs appear on at least two distinct returns accepted during the specified week? For each qualifying SKU, give its return count and all latest return IDs.”

B is on R1/30 and R2/10. R1 was accepted on June 4, later than R2 on June 1. The assistant can report **B, two returns, latest R1**. R3 arrived on June 5 but has no B. Find the documents for the product first, then the latest time in that group.

- **For this report alone** keep the return, SKU, acceptance time and a link saying which products appear on the return. A single link from R1 to A preserves the fact that R1 includes A.
- **For unit totals and an audit trail** identify each line by its return ID and line number together. Follow R1 → R1/10 → A for two units and R1 → R1/20 → A for one. Quantity belongs to the line. Acceptance time belongs to the return. Using 10 alone would merge lines from three documents.
- **For input checks** require each line to belong to one return and identify one product. If two rows disagree about the acceptance time of one return, ask the source team to resolve it. A query handles the week, distinct counts and latest returns. Two returns alone cannot establish a product defect.

Sketch just the two A lines on R1. Cover the line-level design and look at the single link from R1 to A. Changing the quantity on line 10 from 2 to 20 would leave that link untouched. If the question requires unit totals, those two inputs disprove the simpler design.

```mermaid
flowchart LR
    d["Return R1"] -->|includes| a["Product A"]
    r["Return R1"] -->|line| x["R1/10"]
    r -->|line| y["R1/20"]
    x -->|product| p["Product A"]
    y -->|product| p
    x -->|units| n["2"]
    y -->|units| m["1"]
```

Start from the original table for each change. Edit just one cell.

| Change | Expected result | Where to look if it fails |
| --- | --- | --- |
| Change B to A on R2/10 | Only A, two returns, latest R1, one output row | A count of three suggests you counted lines. Duplicate output can come from R1's two A lines |
| Change the quantity on R3/10 from 2 to 20 | Still only B, two returns, latest R1 | Did units replace the return count? |
| Move R2 to June 8 at 00:00 | Zero rows | Did you include the start of next week? |
| Move R2 to June 4 at 14:00 | B has two returns. Both R1 and R2 are latest, one row each | Did you discard a tie? |

</details>

**Check the documents the assistant cites.** Two reports both say “B appeared on two returns.” Each lists two documents as the latest. Circle every line for B in the [original export](#returns). Try each change separately, starting from the original table. Which documents would you send to the lead?

| Change one acceptance time | Documents the assistant cites | Can you point to a line for B on each one? |
| --- | --- | --- |
| Move R2 to June 4 at 14:00 | R1 and R2 | Write down both line IDs |
| Move R3 to June 4 at 14:00 | R1 and R3 | Which document lacks evidence? |

<details>
<summary>Follow each return to a line and then to its product</summary>

In both runs, only R1/30 and R2/10 point to B. The weekly count of **two returns** holds up both times. The evidence for “latest” changes.

- **Move R2.** R1 and R2 tie and both contain B. Keep both. The 2 on each row repeats the same weekly count. Adding them would give a spurious 4.
- **Move R3.** R3/10 points to C. Sharing R1's acceptance time cannot make R3 evidence for B. R2 is back on June 1. It still counts toward the total. Only R1 is latest.

For each document the assistant cites, trace a line to the requested product, then check the acceptance time. Checking the total alone would let the second report through.

</details>

<details>
<summary>Optional lab · Check your work with the course query runner, now or after Chapter 6</summary>

Follow the [first two steps of Chapter 6](06-rdf-to-owl.md#desk) to prepare Python and `study/`. Work from the repository root. Save the next two blocks as `study/returns.ttl` and `study/returns.rq` respectively, including the prefixes. This version preserves the lines. `:R1_10` stands for R1/10.

~~~turtle
@prefix : <https://example.org/returns#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

:R1 a :Return ; :accepted "2026-06-04T14:00:00Z"^^xsd:dateTime ;
    :line :R1_10, :R1_20, :R1_30 .
:R2 a :Return ; :accepted "2026-06-01T09:00:00Z"^^xsd:dateTime ;
    :line :R2_10 .
:R3 a :Return ; :accepted "2026-06-05T11:00:00Z"^^xsd:dateTime ;
    :line :R3_10 .

:R1_10 a :ReturnLine ; :sku :A ; :qty 2 .
:R1_20 a :ReturnLine ; :sku :A ; :qty 1 .
:R1_30 a :ReturnLine ; :sku :B ; :qty 1 .
:R2_10 a :ReturnLine ; :sku :B ; :qty 1 .
:R3_10 a :ReturnLine ; :sku :C ; :qty 2 .
~~~

~~~sparql
PREFIX : <https://example.org/returns#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
SELECT DISTINCT ?sku ?count ?last WHERE {
  {
    SELECT ?sku (COUNT(DISTINCT ?doc) AS ?count) (MAX(?time) AS ?latest)
    WHERE {
      ?doc a :Return ; :accepted ?time ; :line ?line .
      ?line :sku ?sku .
      FILTER (?time >= "2026-06-01T00:00:00Z"^^xsd:dateTime &&
              ?time <  "2026-06-08T00:00:00Z"^^xsd:dateTime)
    }
    GROUP BY ?sku
    HAVING (COUNT(DISTINCT ?doc) >= 2)
  }
  ?last a :Return ; :accepted ?latest ; :line ?lastLine .
  ?lastLine :sku ?sku .
}
ORDER BY ?sku ?last
~~~

Once both files are saved, run this command in the terminal. The query assumes the inputs have already passed the checks above.

~~~sh
python examples/practice.py query study/returns.ttl study/returns.rq
~~~

The columns give the SKU, its weekly return count and a latest return ID. Read the names at the ends of the addresses. Expect one row, **B, 2, R1**. Open “Compare designs and check what each link preserves” above. Try the four changes in its final table, restoring the original data before each one. For the first change, replace `:B` with `:A` only on the line starting with `:R2_10 a :ReturnLine`. For the last two, edit the time on `:R2` to `2026-06-08T00:00:00Z` and `2026-06-04T14:00:00Z` in turn. Keep the quotes and datatype.

**Reproduce the incorrect citation.** In the original `study/returns.ttl`, change only `:R3`'s time from `2026-06-05T11:00:00Z` to `2026-06-04T14:00:00Z`. Run the same command. Expect only `B | 2 | R1`. Keep the data fixed. Near the end of `study/returns.rq`, delete the entire line `?lastLine :sku ?sku .`, save and rerun. You now get an extra `B | 2 | R3`. Why didn't duplicate elimination help?

The inner `MAX(?time)` finds the latest acceptance time for B. Looking up `?last` by that time finds both R1 and R3. The deleted line requires a line on the candidate document to point to the same `?sku`. Only R1 passes. The two document IDs differ, so `DISTINCT` keeps both rows. Put the deleted line back in its original place. Check that R3 disappears, then restore the data.

**Try two more mistakes.** Start with the original data and query. Replace `?doc` with `?line` in both occurrences of `COUNT(DISTINCT ?doc)` and run again. A slips in because it has two lines on R1. Restore the counts, change B to A on R2/10 and remove only the `DISTINCT` after the outer `SELECT`. You now get A, 2, R1 twice. The inner [aggregate](https://www.w3.org/TR/sparql11-query/#aggregates) counts distinct returns. The outer [duplicate elimination](https://www.w3.org/TR/sparql11-query/#modDistinct) shows each combination of product, count and latest return ID once. Tied returns with different IDs both survive. Restore both files when done.

</details>

Bring your W1, W2 and W3 sketches to the next chapter. Match each statement in the data to a link you drew.

---

[← Previous · 4. Put the ontology in a system](04-place-in-stack.md) · [Next · 6. Write the meaning as RDF →](06-rdf-to-owl.md)
