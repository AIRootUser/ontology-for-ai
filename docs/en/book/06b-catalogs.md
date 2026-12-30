# 6.2. When two catalogs say “drill”

[简体中文](../../zh-CN/book/06b-catalogs.md) · [Learning path](../../../README.md) · [Glossary](reference.md) · [Source guide](field-guide.md)

The library files electric drills under “Drills.” The repair shop files them under “Drills and drivers.” A designer wants one search to find both. Tomorrow the shop adds a screwdriver that cannot drill a hole. Should it be recommended to a patron who needs to drill through wood?

A search suggestion is useful if it finds a promising counter to visit. A promise about the capabilities of a particular tool takes more evidence. Make that distinction visible in the graph.

## Give four different things names

| What you mean | Representation | What could change |
| --- | --- | --- |
| Text on a screen | `"电钻"@zh` | An English interface shows a different label |
| An entry in a catalog | `:drills`, a SKOS concept | Editors can move or rename it while keeping links intact |
| A class that items can belong to | `:Drill`, an OWL class | Adding a necessary condition affects what follows about members |
| One physical tool | `:T101` | It can go in for repair while T103 stays on the shelf |

SKOS is a standard for representing controlled vocabularies. Think of a concept as a catalog card. The card can carry labels in several languages, belong to a scheme and point to a broader concept. Patrons take home the drill. The card stays in the catalog.

```mermaid
flowchart LR
    t["Item T101"] -->|type| d["Class Drill"]
    u["Item T103"] -->|type| d
    t -->|category| c["Concept drills"]
    u -->|category| c
    c -->|preferred label| l["电钻 · zh"]
    c -->|broader| p["Power tools"]
    p -->|broader| e["Equipment"]
```

Read these statements in the [catalog](../../../examples/fieldwork/catalog.ttl). The prefixes come from that file.

~~~turtle
:T101 a :Drill ; :category :drills ; :model :D18 .
:T103 a :Drill ; :category :drills ; :model :D18 ; owl:differentFrom :T101 .
:drills skos:prefLabel "电钻"@zh, "Electric drills"@en .
~~~

`a` asserts membership. The local property `:category` assigns a catalog entry. SKOS alone gives no rule for recovering the first assertion from the second. The two items share a model and are explicitly different. Choose a stable identifier for a published IRI. Renaming the entry “Handheld electric drills” then requires a label change. Keep at most one preferred label per language tag and put synonyms in `skos:altLabel`.

## Watch meaning drift across three catalogs

Library A lists drills. Repair desk B handles drills and drivers together. Store C has a separate entry for power screwdrivers. Someone maps A to B, then B to C.

| Relation | What it says | Consequence |
| --- | --- | --- |
| `skos:closeMatch` | Similar enough for some retrieval tasks | Suggest a repair desk. Two hops do not by themselves justify a match between the endpoints |
| `skos:exactMatch` | High confidence in interchangeability across a wide range of searches | Transitivity commits you to an exact match between A and C if both links are exact |
| `owl:sameAs` | Two individual names denote one thing | Facts about that individual carry across names. Check identity and provenance first |

If the scope of one concept is known to contain the other, investigate `skos:broadMatch` and its inverse `skos:narrowMatch`. Here the staff supplied search recommendations without full inclusion criteria. Use the weaker mapping for this task and record the use case and reviewer.

## How can a query reach an ancestor without a direct link?

It takes two steps to get from drills to equipment. Read `skos:broader+` in the [query](../../../examples/fieldwork/catalog.rq) as “follow one or more broader links.” Expect T101 and T103 with one Chinese preferred label each. Remove the plus sign and the pattern requires a single direct step. This graph yields zero rows. Traversing a path leaves the graph unchanged. SKOS also provides `skos:broaderTransitive` for the transitive hierarchy. Plain graph matching does not load those rules automatically.

After [setting up Python](../../../README.md#try-the-lab), run the checks. The last lines preview Lesson 10.2.

~~~sh
python examples/fieldwork/check.py
~~~

**Transfer exercise.** Two libraries use “History” as a preferred label. One collects local history and the other general histories of the world. Can you generate exact matches by joining on labels? What if two holdings also share an ISBN?

<details>
<summary>Hint and worked answer</summary>

Check inclusion criteria and the granularity of the identifier. A label match gives you a review candidate. The scope notes might justify a hierarchical mapping, a different link or none. An ISBN can help identify an edition or product form. Each physical copy still needs its library and barcode. Test your design by losing one copy while the other remains available.

</details>

## Run the catalog search yourself

Use the [practice folder](06-rdf-to-owl.md#desk). The `.ttl` file holds facts and the `.rq` file holds a question. Run this line and open `study/catalog.rq`. Start at `WHERE`. A question mark introduces a slot. Every occurrence of a slot must take the same value in a match. `SELECT` chooses the columns you see.

~~~sh
python examples/practice.py query study/catalog.ttl study/catalog.rq
~~~

Trace T101. Fill in `?concept = :drills`, follow `:powerTools` to `:equipment`, then take the Chinese preferred label of the starting concept. T103 follows the same path. Both items appear with “电钻”. Delete only the plus sign in `broader+`. Rerun for **0 rows** because both categories are two steps from equipment. Restore the plus, change `"zh"` to `"en"` and look for two rows with `Electric drills`. Undo the edit.

Why separate the changes? If you change both conditions, zero rows could mean the ancestor was unreachable or the starting concept lacked a label in the chosen language.

<a name="catalog-evidence"></a>

## Test an agent's answer after a catalog rename

A patron asks, “**Which items in the library’s drill category have passed the test for drilling through wood?**” The search box now covers the repair desk too. Work out which results belong in the answer before you run any code. You'll run two queries an agent could call, without starting a model.

| Item | Entry | Preferred Chinese label | Test for this particular item |
| --- | --- | --- | --- |
| T101 | Library `:drills` | 电钻 (electric drills) | Passed |
| T103 | Library `:drills` | 电钻 (electric drills) | No record |
| R7 | Repair desk `:driversAndDrills` | 钻拧工具 (drills and drivers) | Failed |

The repair desk changes its Chinese label to “电钻” too. **How many items match that exact label before and after the rename? Which items can the agent confirm for the patron each time?** Write down both lists. Assume at most one trusted, current test result per item.

### Reproduce the label collision in a copy

If you came straight from the home page, follow the [previous lesson](06-rdf-to-owl.md#desk) to set up Python and run `python examples/practice.py init` from the repository root. In your editor open [examples/fieldwork/catalog.ttl](../../../examples/fieldwork/catalog.ttl) and use **Save As** to create `study/search.ttl`. Keep all prefixes and facts. Append the following on new lines. The local property `:passedWoodTest` takes a Boolean result, `true` or `false`. Leave T103 without a test record.

~~~turtle
:T101 :passedWoodTest true .
:R7 :category :driversAndDrills ; :passedWoodTest false .
~~~

Create `study/names.rq` with this query. Read the patterns inside `WHERE`. The first follows an item to an entry. The second looks for the Chinese label on that **same** `?concept`. The `OPTIONAL` pattern adds a test result for the item when available and keeps the row when it finds none. `ORDER BY` sorts the items so you can compare the runs.

~~~sparql
PREFIX : <https://example.org/workshop#>
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
SELECT ?item ?concept ?passed WHERE {
  ?item :category ?concept .
  ?concept skos:prefLabel "电钻"@zh .
  OPTIONAL { ?item :passedWoodTest ?passed }
}
ORDER BY ?item
~~~

~~~sh
python examples/practice.py query study/search.ttl study/names.rq
~~~

Run it once. In `study/search.ttl`, find the `:driversAndDrills` entry. **Replace** only `"钻拧工具"@zh` with `"电钻"@zh`, save and rerun. Avoid adding a second Chinese preferred label. Each entry can have at most one preferred label per language tag. Separate entries can share the same label.

<details>
<summary>Check both runs and identify the edge that changed</summary>

Initially you see T101 and T103. R7 appears after the rename. The terminal prints full IRIs. This table shows just the part after `#`.

| item | concept | passed |
| --- | --- | --- |
| R7 | driversAndDrills | `false` |
| T101 | drills | `true` |
| T103 | drills | `—` |

R7 still points to the repair desk entry. Only the entry's `skos:prefLabel` changed. The query never followed `skos:closeMatch`. You can search both catalogs together. Merging their entries on the strength of a shared label would lose a difference in scope. The repair desk also accepts screwdrivers.

R7 has a recorded failure. The practice tool prints `—` for an unbound value on T103. Its outcome is unknown. Sharing model D18 with T101 gives us no test result for T103.

</details>

### Turn both of the patron's conditions into a query

Keep the shared label. Create `study/passed.rq`. The first pattern fixes the library entry by identifier. The second requires a pass for the **same item**. Neither condition depends on the display name.

~~~sparql
PREFIX : <https://example.org/workshop#>
SELECT ?item WHERE {
  ?item :category :drills .
  ?item :passedWoodTest true .
}
ORDER BY ?item
~~~

~~~sh
python examples/practice.py query study/search.ttl study/passed.rq
~~~

Restore the original repair desk label and run this query again. Then put the shared label back.

**Try two independent checks.** Change R7's `false` to `true` and rerun both queries. Undo that change, append `:T103 :passedWoodTest true .` on a fresh line and rerun. Which edit changes the answer?

<details>
<summary>Check the evidence and write a reply to the patron</summary>

Only T101 qualifies before and after the rename. What if you just kept the `true` rows from the label search? That looks correct at first, but it would include R7 as soon as R7 passed. The second query still excludes it because it belongs only to the repair desk entry. Recording a pass for T103 brings the result from one row to two.

With only the rename, a suitable reply is “T101 has a recorded pass among the library’s drills. We still need to verify T103.” Nothing here establishes availability or a reservation. Revisit the library exercise above and try replacing the catalog entry, tool and test result with a subject heading, physical copy and shelf record.

</details>

### Both rows show `true`. Why is one item missing from the pass list?

Continue with the last copy. Both entries are labeled “电钻”, R7 has `false`, and T101 and T103 each have one `true` result. Check that `passed.rq` returns T101 and T103. Now simulate an export error. In `study/search.ttl`, put double quotes around T103's value only. **Replace** the line with `:T103 :passedWoodTest "true" .` and remove the old version.

Predict which list will change. Save and rerun both commands below. An assistant reads only the first result and says both tools passed. What should it check next?

~~~sh
python examples/practice.py query study/search.ttl study/names.rq
python examples/practice.py query study/search.ttl study/passed.rq
~~~

<details>
<summary>Inspect the types before reporting a pass for T103</summary>

The search still shows `T103 | drills | true`. Only T101 remains on the pass list. The practice tool prints each value as text and leaves its type out of the display. Save the following query as `study/result-types.rq`. It finds library drills with recorded results and uses [`DATATYPE`](https://www.w3.org/TR/sparql11-query/#func-datatype) to show the type of each value in the third column.

~~~sparql
PREFIX : <https://example.org/workshop#>
SELECT ?item ?passed (DATATYPE(?passed) AS ?type) WHERE {
  ?item :category :drills .
  ?item :passedWoodTest ?passed .
}
ORDER BY ?item
~~~

~~~sh
python examples/practice.py query study/search.ttl study/result-types.rq
~~~

Read the names at the ends of the addresses.

| Item | Displayed value | Type | Matches `passed.rq`? |
| --- | --- | --- | --- |
| T101 | `true` | `#boolean` | Yes |
| T103 | `true` | `#string` | No |

Under the [Turtle rules for literals](https://www.w3.org/TR/turtle/#literals), `true` is a Boolean and plain `"true"` is a string. Both lines parse. `passed.rq` looks for a record with the Boolean value `true` on that item.

**Reply to the patron first.** “T101 has a recorded pass. T103's result arrived as text, so we need to check the original test report.” The type mismatch gives no evidence of a failed test. The assistant should leave the meaning of the text open until it can verify the source.

**Verify the repair.** Suppose the original report confirms T103 passed and the exporter added quotes by mistake. Restore just that line to `:T103 :passedWoodTest true .`, save and rerun all three queries. The search display stays the same. T103's type changes to `#boolean` and the pass list contains T101 and T103 again.

</details>

Check the SKOS sections on [labels](https://www.w3.org/TR/skos-reference/#labels), [semantic relations](https://www.w3.org/TR/skos-reference/#semantic-relations) and [mapping](https://www.w3.org/TR/skos-reference/#mapping). See also [SPARQL optional patterns](https://www.w3.org/TR/sparql11-query/#optionals).

---

[← Previous · 6. Write the meaning as RDF](06-rdf-to-owl.md) · [Next · 7. Write your first OWL axioms →](07-core-owl.md)
