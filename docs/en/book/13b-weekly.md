# 13.2. Why did two loans turn into four?

[简体中文](../../zh-CN/book/13b-weekly.md) · [Learning path](../../../README.md) · [Glossary](reference.md) · [Source guide](field-guide.md)

Return to the [Chapter 5 request](05-design-method.md). Which items went out at least twice this week, and who borrowed each one most recently? A dashboard reports four loans for T101 and says T102 also qualifies. The desk clerk can find just three slips. Reconcile the report with those slips.

**Reporting agreement.** Use the standalone [loan snapshot](../../../examples/loans/loans.ttl). Include checkouts from 00:00 UTC on June 1, 2026 up to but excluding 00:00 on June 8. Returned loans count. Assume one stable IRI per loan and one tool, borrower and checkout time per loan. Keep every loan tied for latest. T101 here corresponds to T-101 on the paper form.

**Try it first.** Download the [interactive report](../../../examples/loans/report.html) and open it locally. Count distinct loan IDs, then remove the tags from T101. Why did the first change repair the counts while the second lost both slips?

## How can rows repeat when triples are unique?

The [diagnostic query](../../../examples/loans/fanout.rq) also requires a tool tag. Match a loan, then find every compatible tag. Write down the bindings.

| Tool | Loan | Tag |
| --- | --- | --- |
| T101 | L1 | drill |
| T101 | L1 | battery |
| T101 | L2 | drill |
| T101 | L2 | battery |
| T102 | L3 | saw |
| T102 | L3 | manual |

An RDF graph contains a given triple only once. Here SPARQL counts solutions, one for each compatible combination of values. Hiding the tag column does not automatically collapse the rows. `COUNT(*)` gives 4 and 2. `COUNT(DISTINCT ?loan)` gives 2 and 1. Counting distinct people would undercount two visits by one person.

Try removing every tag from T101. A required tag pattern now loses both of its loans. Deduplication cannot recover a missing row. The reporting agreement says nothing about needing a tag. Leave tags out of the calculation and add display metadata separately if needed.

```mermaid
flowchart LR
    a["Five slips"] -->|week filter| b["Three slips"]
    b -->|join tags| c["Six matches"]
    b -->|group by item| d["T101 twice · T102 once"]
    d -->|at least two| e["T101 and latest time"]
    e -->|rejoin slips| f["L2 · Lin"]
```

## Find the time, then find the person

Read the [complete report](../../../examples/loans/weekly.rq) from the inside out. This fragment uses the prefixes from the file.

~~~sparql
SELECT ?tool (COUNT(DISTINCT ?event) AS ?count) (MAX(?time) AS ?latest)
WHERE {
  ?event a :Loan ; :tool ?tool ; :out ?time .
  FILTER (?time >= "2026-06-01T00:00:00Z"^^xsd:dateTime &&
          ?time <  "2026-06-08T00:00:00Z"^^xsd:dateTime)
}
GROUP BY ?tool
HAVING (COUNT(DISTINCT ?event) >= 2)
~~~

1. `FILTER` selects individual events. L0 misses the start by one second. L4 belongs to next week. Adjacent reporting periods share a boundary and count the boundary event once.
2. `GROUP BY` makes a group per physical item. `HAVING` tests an entire group. For T101 the inner query now holds just the item, 2 and Thursday at 14:00.
3. `MAX` keeps the largest value without the row that supplied it. `SAMPLE(?who)` could choose either borrower. The outer pattern finds slips for the same `?tool` and reads their times into `?checkout`. The filter compares `?checkout = ?latest`. Both conditions keep the borrower tied to the right slip.

The program displays UTC as `+00:00`. Expect the equivalent of `T101 | 2 | 2026-06-04T14:00:00Z | L2 | Lin`. Later checks vary the data in memory and leave the files alone.

~~~sh
python examples/loans/check.py
~~~

## Run the stages on your own five slips

Open `study/loans.ttl` from the [Chapter 6 copies](06-rdf-to-owl.md#desk). Here `:T101` identifies a tool and `:L1` identifies a loan. `:out` carries a checkout timestamp with a time zone. The previous lesson's `"Mon"` is useful for display but cannot order events across weeks. `^^xsd:dateTime` supplies the datatype and the Z suffix means UTC.

~~~sh
python examples/practice.py query study/loans.ttl examples/loans/fanout.rq
python examples/practice.py query study/loans.ttl study/weekly.rq
~~~

The first command gives 4 and 2 for T101, 2 and 1 for T102. The second gives only L2 for T101. To see the intermediate result, copy the two PREFIX lines from `study/weekly.rq` followed by this lesson's inner `SELECT` through `HAVING` into `study/groups.rq`. Remove the HAVING line and run the next command. Restore the line and repeat. Two groups become one. The three remaining columns still contain no borrower.

~~~sh
python examples/practice.py query study/loans.ttl study/groups.rq
~~~

To reproduce the tie exercise below, predict the result first. Then append these slips to `study/loans.ttl` and rerun the second command above. Which columns stay the same and which identify separate events? Remove both lines afterward. `examples/loans/check.py` reads its own original snapshot, so it will never show your new slips.

~~~turtle
:L5 a :Loan ; :tool :T103 ; :borrower :Jo ; :out "2026-06-04T14:00:00Z"^^xsd:dateTime .
:L6 a :Loan ; :tool :T101 ; :borrower :Jo ; :out "2026-06-04T14:00:00Z"^^xsd:dateTime .
~~~

## Audit the report yourself

Add a T103 checkout at the time of L2. Add another T101 checkout at that very time. T103 shares a model with T101. With only those changes, how many rows should you see and what count should each show? What would a global `LIMIT 1` lose?

<details>
<summary>Draw two groups, then compare</summary>

T103 has one loan and falls short. T101 has three, including two tied for latest. Return two rows with a count of 3 on each. Summing those counts would incorrectly give 6. A global limit drops a tied event and could remove entire groups when several tools qualify. If a single winner is required, agree on a tie-breaking rule first.

The automated tie case also inserts a loan at Monday midnight, bringing T101 to four. Track which premises differ between the paper exercise and the program.

</details>

<a name="same-instant"></a>

## Two clocks, one checkout time

**Predict first.** L2 says 14:00 UTC. L6 says 22:00 with an offset of +08:00. Subtract eight hours from L6 to get its UTC time. Should either slip drop out of the latest results? Should the weekly count change?

1. Open `study/weekly.rq` and look for `FILTER (?checkout = ?latest)`. If it is missing, back up your copy and replace it with the [current weekly query](../../../examples/loans/weekly.rq). The setup command preserves files you already created.
2. Add the L5 and L6 statements from the previous exercise if you removed them. Change only L6's timestamp to `"2026-06-04T22:00:00+08:00"^^xsd:dateTime`. Rerun the weekly query. Compare the loan IDs and counts, since the displayed `?latest` can use either offset.
3. Save a copy of the query as `study/weekly-term.rq`. Replace the final `?loan` pattern and its following `FILTER` in that copy with the old pattern below.

~~~sparql
  ?loan a :Loan ; :tool ?tool ; :out ?latest ; :borrower ?who .
~~~

~~~sh
python examples/practice.py query study/loans.ttl study/weekly.rq
python examples/practice.py query study/loans.ttl study/weekly-term.rq
~~~

<details>
<summary>Compare the two latest lists</summary>

| Query | Latest loan IDs for T101 | Weekly count in each row |
| --- | --- | ---: |
| Compare the two date-time values with `=` | L2, L6 | 3 |
| Reuse the timestamp term in the pattern | One of L2 or L6 | 3 |

The inner query still counts three events. `MAX` supplies one literal for the latest instant. Reusing it directly in the outer pattern asks for the same RDF term. The literals with UTC and +08:00 represent the same instant and are distinct RDF terms. Binding `?checkout` separately lets the filter compare both `xsd:dateTime` values. Keep the shared `?tool` variable so a simultaneous checkout for T103 stays out of T101's results.

</details>

Remove L5 and L6 after comparing. Use the source time zone when importing timestamps that have no offset. If the source time zone is unknown, ask for it before treating the timestamp as a known instant. The lab comparison assumes each checkout has an explicit time zone.

<a name="tickets"></a>

## Close the loan report and test the repair handoff independently

Use [`study/tickets.ttl` from Chapter 6](06-rdf-to-owl.md#desk). Revisit your [paper prediction](05-design-method.md). Write `study/tickets.rq` to answer “Which items had at least two tickets opened this week, and which ticket was latest?” Each ticket has one item and one opening time. Which variables can you keep from the loan report? Which predicates must change?

<details>
<summary>Compare one implementation, then test a resend and a reassignment</summary>

~~~sparql
PREFIX : <https://example.org/repairs#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
SELECT ?item ?count ?ticket WHERE {
  {
    SELECT ?item (COUNT(DISTINCT ?id) AS ?count) (MAX(?time) AS ?latest)
    WHERE {
      ?id :concerns ?item ; :opened ?time .
      FILTER (?time >= "2026-06-01T00:00:00Z"^^xsd:dateTime &&
              ?time <  "2026-06-08T00:00:00Z"^^xsd:dateTime)
    }
    GROUP BY ?item
    HAVING (COUNT(DISTINCT ?id) >= 2)
  }
  ?ticket :concerns ?item ; :opened ?opened .
  FILTER (?opened = ?latest)
}
ORDER BY ?item ?ticket
~~~

~~~sh
python examples/practice.py query study/tickets.ttl study/tickets.rq
~~~

Expect S1, 2, W2. Paste the identical W1 line again and rerun. The answer stays the same. Now change only W2's `:S1` to `:S2`. Expect S2, 2, W2. Seeing M8 or 3 suggests the wrong grouping key. If S1 still appears after reassignment, compare the inner grouping variable to the outer item match. Restore the original file. Now append a W4 ticket for the same item and instant as W2, using a different time zone offset. Expect three tickets for S1, with W2 and W4 tied. Remove W4 afterward.

</details>

If two systems issue different IRIs for one slip, counting distinct IRIs still overcounts it. Agree on event identity across systems. Next we will check the assumptions about each slip.

See the SPARQL sections on [aggregates](https://www.w3.org/TR/sparql11-query/#aggregates), [group filters](https://www.w3.org/TR/sparql11-query/#having) and [subqueries](https://www.w3.org/TR/sparql11-query/#subqueries), [basic graph patterns](https://www.w3.org/TR/sparql11-query/#BasicGraphPatterns) and [operators](https://www.w3.org/TR/sparql11-query/#OperatorMapping).

---

[← Previous · 13. Query with SPARQL and validate with SHACL](13-query-validation.md) · [Next · 13.3. How did a broken record pass validation? →](13c-contract.md)
