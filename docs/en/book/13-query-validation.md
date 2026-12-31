# 13. Query with SPARQL and validate with SHACL

[简体中文](../../zh-CN/book/13-query-validation.md) · [Learning path](../../../README.md) · [Glossary](reference.md) · [Topic map](coverage.md)

Return to the original [quick lab directory](../../../examples/tool-library) and follow the [setup commands](../../../README.md#try-the-lab). Open [find-tools.rq](../../../examples/tool-library/find-tools.rq) to see how the query finds tools stored at East Site and their asset codes.

```mermaid
flowchart LR
    a["East"] -->|stores| b["One shared tool"]
    b -->|type| c["StoredTool"]
    b -->|asset code| d["Value to return"]
```

~~~sparql
PREFIX lib: <https://example.org/tool-library#>

SELECT ?tool ?code WHERE {
    lib:eastSite lib:stores ?tool .
    ?tool a lib:StoredTool ;
          lib:assetCode ?code .
}
ORDER BY ?code
~~~

Read the three conditions in `WHERE`. East Site stores an item, the item belongs to `StoredTool`, and it has an asset code. The shared variable `?tool` requires the same item to satisfy all three. Imagine a wrench at the site being queried. If you removed its code, the first two patterns could still match in the inferred graph. The third had no value for `?code`, so the whole row disappeared.

Before inference, the graph says that tools are kept at East Site. The query looks for the inverse direction, `stores`, and also expects the `StoredTool` type. The plain RDFLib query initially finds no matches. After the rule engine adds those triples, SPARQL returns T-101 and T-102. Other SPARQL environments may use different entailment settings.

[shapes.ttl](../../../examples/tool-library/shapes.ttl) requires exactly one string asset code per target node. Validation uses a fresh graph containing the ontology vocabulary without OWL rule expansion. The sander qualifies in two ways. Its declared Power Tool type is a subclass of Tool, and it is the subject of `keptAt`. Either route still works if you remove the other. The [polisher exercise in Chapter 12](12-capstone.md#storage-targets) also checks the object of `stores`.

~~~text
SPARQL before inference: 0 rows
SPARQL after inference: 2 rows
  lib:drill T-101
  lib:ladder T-102
SHACL base data conforms: True
SHACL base + missing-code record conforms: False
  lib:sander missing required value at lib:assetCode
All lab checks passed.
~~~

## Start with one variable

Use the `study/west/` copy from [Chapter 12](12-capstone.md) throughout. Leave inference off for now. Save the next query as `study/east.rq`. The first command reads just the facts. Use the second command later each time you edit `study/west/find-tools.rq` or the data.

~~~sparql
PREFIX lib: <https://example.org/tool-library#>
SELECT ?tool ?code WHERE {
  ?tool lib:keptAt lib:eastSite .
  ?tool lib:assetCode ?code .
}
ORDER BY ?code
~~~

~~~sh
python examples/practice.py query study/west/data.ttl study/east.rq
python study/west/run.py
~~~

`PREFIX` expands names. Each period in `WHERE` ends a pattern. The first pattern binds `?tool` to drill or ladder. Reusing it in the second pattern selects the code of that same item, giving two rows. `SELECT` picks columns and `ORDER BY` sorts them. Change only the second `?tool` inside the braces to `?other` and rerun the first command. Each tool can now pair with both codes. Two of the four rows assign someone else's code. Undo the change. Chapter 11 had two identifiers for one object. Here independent variables created false pairs. Removing duplicate rows alone cannot fix either problem.

**Exercise.** Change the query temporarily to match the recorded direction and drop the `StoredTool` type pattern. Run the script without `--check`, then restore the query. How many rows are visible before inference?

<details>
<summary>Show a hint</summary>

Read data.ttl and bind the location and code directly for each item.

</details>

<details>
<summary>Check your reasoning</summary>

Both rows are already visible with `?tool lib:keptAt lib:eastSite ; lib:assetCode ?code .`. To experiment with validation, append `lib:sander lib:assetCode 103 .` on a new line in `study/west/data-invalid.ttl`, run the copy and remove that line. That value is present, but the SHACL report graph will show a datatype violation because Turtle interprets it as an integer.

</details>

<a name="count-tools"></a>

## Three rows and three registered tools. Why reject the report?

**Try this on paper.** The East Site storage list names a drill, a ladder and a polisher. An agent sees these rows and proposes to sign off on the claim that each tool has exactly one code. Would you approve? Cover the right column and cross each tool off the storage list as you find it.

| Tool | Asset code |
| --- | --- |
| Drill | T-101 |
| Ladder | T-102 |
| Drill | T-104 |

<details>
<summary>Find two things to investigate</summary>

The drill appears twice. The polisher never appears. Each row represents a tool and code pair. The extra row for the drill exactly offsets the missing row for the polisher. Even three distinct codes give you no authority to reassign T-104. It could be an old sticker on the drill while the polisher still awaits its first sticker.

</details>

### Make three changes, one at a time. Get three rows every time.

If you came straight from the homepage, follow [Chapter 12](12-capstone.md) to initialize `study/west`. Run `python study/west/run.py --check` from the repository root. Look for `All lab checks passed.` If it fails, back up your work and follow Chapter 12 to restore the original files. Edit only the copy below.

Save this query as `study/code-counts.rq`. It reads storage records in either direction directly from the file. Start with the registered tools, then count their codes.

~~~sparql
PREFIX lib: <https://example.org/tool-library#>
SELECT ?tool (COUNT(DISTINCT ?code) AS ?codes) WHERE {
  { ?tool lib:keptAt lib:eastSite }
  UNION
  { lib:eastSite lib:stores ?tool }
  OPTIONAL { ?tool lib:assetCode ?code }
}
GROUP BY ?tool
ORDER BY ?tool
~~~

- `OPTIONAL` keeps the polisher in the result even without a code. A required match would drop the whole record.
- `GROUP BY ?tool` gathers matches for the same tool IRI into one group, producing one row per group.
- `COUNT(DISTINCT ?code)` counts different code values in each group. A missing value contributes zero. With `COUNT(*)`, even a row missing its code counts as one. An empty string is a value, as [Chapter 4](04-place-in-stack.md#blank-codes) shows.

Use the two lines below **one at a time**. Open `study/west/data.ttl` and append only the first line for now.

~~~turtle
lib:drill lib:assetCode "T-104" .
lib:polisher lib:keptAt lib:eastSite .
~~~

Run both commands after each step. In the first output, read the rows after inference and the section starting with `SHACL base data conforms`. Set aside the separate report that adds the sander. The second command counts codes per registered tool.

~~~sh
python study/west/run.py
python examples/practice.py query study/west/data.ttl study/code-counts.rq
~~~

1. **Add a code.** With just the first line added, how many report rows do you see? How many different tool IRIs appear in them?
2. **Register a tool.** Keep the first line and append the second. Which report row changed? What changed in the counts?
3. **Verify ownership.** Suppose the signed receipt now confirms T-104 belongs to the polisher. In the first line you added, replace `lib:drill` with `lib:polisher`. Keep the second line and the original T-101 assignment. Run both commands again.

<details>
<summary>Compare the results and explain why only the last step passes</summary>

| Step | Report rows | Distinct tool IRIs in the report | Codes per registered tool | Base validation |
| --- | ---: | ---: | --- | --- |
| 1 | 3 | 2 | drill 2, ladder 1 | Fails |
| 2 | 3 | 2 | drill 2, ladder 1, polisher 0 | Fails |
| 3 | 3 | 3 | drill 1, ladder 1, polisher 1 | Passes |

Step 2 reproduces the opening report. In the second command’s output, read the tool IRI on the left and its code count on the right. Find the lines ending in `#drill | 2` and `#polisher | 0`. In the first command’s base validation report, look for `lib:drill violates sh:MaxCountConstraintComponent` and `lib:polisher missing required value`. One exceeds the maximum and the other falls below the minimum. Either can appear first. At step 3 the tool on the T-104 row changes while the row count stays the same.

At step 2 even `SELECT DISTINCT ?tool ?code` returns three rows because the two drill rows have different codes. With `SELECT DISTINCT ?tool` you get two names. The required code match already excluded the polisher. To find omissions, start from the storage list. At step 3 the graph has three tool IRIs with one string code each. A physical count still needs a stocktake or verified identity records.

</details>

**Reset the copy.** Remove the two lines you added. Check that `python study/west/run.py --check` passes before starting the West Site exercise.

**Try shipping instead.** An order ships in two parcels. Each needs exactly one current tracking number. Both report rows name parcel A. Parcel B only appears on the packing list. Can the agent mark tracking complete? Which list and grouping key would you use?

<details>
<summary>Check your acceptance plan</summary>

Start with A and B on the packing list. Group by parcel ID and keep parcels without tracking numbers. Check whether A repeats one number or has two different current numbers. B alone is reason to hold sign-off. Check the carrier's parcel assignments before moving any number between parcels.

</details>

See the W3C definitions of [DISTINCT](https://www.w3.org/TR/sparql11-query/#modDistinct), [COUNT](https://www.w3.org/TR/sparql11-query/#defn_aggCount) and [SHACL maximum count](https://www.w3.org/TR/shacl/#MaxCountConstraintComponent).

## Warm-up · Why did the West Site wrench disappear from the results?

West Site receives a wrench. Your revised model should answer two questions. Which tools does West Site store? Which tools have records that pass the asset code requirements?

1. Edit `study/west/data.ttl`. Add `westSite` as a Site and `wrench` as a Tool, then record where the wrench is kept and assign T-201.
2. In the copy of `find-tools.rq`, change `lib:eastSite` to `lib:westSite`. Run the copied `run.py` without `--check` because the verification mode expects the original answers.
3. Replace the semicolon after `lib:westSite` in the wrench record with a period, delete the code line, and run again. Look at the SHACL result for the base data separately from the result that also includes the intentionally incomplete sander. Restore the code to pass the base check again.

<details>
<summary>Worked answer</summary>

Append this to the copy of `data.ttl`.

~~~turtle
lib:westSite a owl:NamedIndividual, lib:Site .
lib:wrench a owl:NamedIndividual, lib:Tool ;
    lib:keptAt lib:westSite ;
    lib:assetCode "T-201" .
~~~

With the West Site query, there are zero rows before inference and one row afterward, `lib:wrench T-201`. The base records conform. Removing the code makes the base records fail and removes the wrench from the query output, since the query requires a code. The inverse relation and inferred type still follow from the remaining statements.

</details>

**Further exercise.** The same wrench went out twice. Who borrowed it each time, when, and which loans have a return date? Use the [loan model from Chapter 5](05-design-method.md) to give each loan a separate record linked to the tool, borrower, and dates. Write a query that uses `OPTIONAL` for the return date so it keeps loans that lack this value.

<details>
<summary>One solution to the extra exercise</summary>

Keep the `lib:` prefix in the copy and add these two records.

~~~turtle
lib:l1 lib:item lib:wrench ; lib:borrower lib:jo ; lib:out "Mon" ; lib:back "Tue" .
lib:l2 lib:item lib:wrench ; lib:borrower lib:lin ; lib:out "Thu" .
~~~

Append the two lines above to `study/west/data.ttl`. Save the following query as `study/back.rq`. Run it separately because it returns four columns. Keep the original two-column `find-tools.rq`.

~~~sparql
PREFIX lib: <https://example.org/tool-library#>
SELECT ?loan ?who ?out ?back WHERE {
    ?loan lib:item lib:wrench ; lib:borrower ?who ; lib:out ?out .
    OPTIONAL { ?loan lib:back ?back }
}
ORDER BY ?loan
~~~

~~~sh
python examples/practice.py query study/west/data.ttl study/back.rq
~~~

Look for `—` on row `l2`. Replace `OPTIONAL { ?loan lib:back ?back }` with `?loan lib:back ?back .`, save and rerun.

Both loans have a checkout time. The second has no binding for the return time. Requiring the return pattern leaves only the first row. A delayed record can also explain the missing value.

</details>

[W3C SPARQL Query Language](https://www.w3.org/TR/sparql11-query/) · [W3C SHACL](https://www.w3.org/TR/shacl/)

---

[← Previous · 12. Read three kinds of lab results](12-capstone.md) · [Next · 13.2. Why did two loans turn into four? →](13b-weekly.md)
