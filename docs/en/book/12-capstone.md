# 12. Read three kinds of lab results

[简体中文](../../zh-CN/book/12-capstone.md) · [Learning path](../../../README.md) · [Glossary](reference.md) · [Topic map](coverage.md)

Ready for North Site? [The capstone is in Chapter 15](15-north-site.md). On your first pass, start here. Separate the input, expanded graph and validation report. No query writing or Protégé installation is required yet.

## Predict before running

Read [data.ttl](../../../examples/tool-library/data.ttl). The drill and ladder both have asset codes. Their locations are recorded from the tool toward East. Someone asks which Stored Tools East stores and wants a code for each. How many rows will match? Which step will flag a new sander with no code?

```mermaid
flowchart LR
    a["Original graph"] -->|match| b["First query"]
    a -->|infer types and inverse links| c["Expanded graph"]
    c -->|same query| d["Second query"]
    a -->|fresh copy and shapes| e["Validation report"]
    f["Sander without code"] -->|negative copy only| e
```

## Establish a baseline without editing

Follow the [setup instructions](../../../README.md#try-the-lab) to prepare Python. Run this from the repository root. Record the three kinds of output separately.

~~~sh
python examples/tool-library/run.py --check
~~~

<a name="task-12-a"></a>

**Try it · 12-A**　Why do the queries differ? Why can the lab pass when the final validation fails?

<details>
<summary>Show a hint</summary>

The query stays fixed. Only the deliberately invalid copy contains the sander.

</details>

<details>
<summary>Check your reasoning</summary>

First, 0 rows. The recorded graph lacks the inverse links and required types. After inference there are 2 rows, the drill T-101 and the ladder T-102. SHACL accepts the original records and flags the sander for missing `assetCode` in the invalid copy. Detecting that error is a required test, so the script ends with `All lab checks passed.`.

</details>

## Trace one answer back to four files

Run both lines at the repository root. The first is repeatable and preserves edits. If `study/west` already exists, rename it as a backup before running the commands to get a fresh copy. Match the original output on the second line before proceeding.

~~~sh
python examples/practice.py init
python study/west/run.py --check
~~~

| Question | File in `study/west/` | Trace drill T-101 |
| --- | --- | --- |
| Who put the drill at East? | `data.ttl` | Find keptAt, no stores |
| Where did the reverse edge and type come from? | `ontology.ttl` | Find inverseOf and StoredTool's equivalentClass |
| What makes the item appear? | `find-tools.rq` | Match stores, type and code on one item |
| Who flags a missing code? | `shapes.ttl` | Follow the class and storage targets to minCount on assetCode |

Now read `run.py`. It loads the data and ontology, runs the same query twice and expands the graph in memory between runs. It reloads the raw graph for validation and builds another copy including `data-invalid.ttl`. This explains why you cannot find inferred triples on disk after the run or the sander in `data.ttl`. Add the input graph to each entry in your notes.

### If your output differs

- For missing modules, run `python -m pip install -r requirements.txt` in the active environment.
- If the second query returns zero rows, check that you used the unchanged script in `examples/tool-library`. The query prefix should expand to `https://example.org/tool-library#`.
- When changing the data next, work in a copy and omit `--check`. That flag compares against the original baseline.

<a name="storage-targets"></a>

## Why does the report still show two rows after a new arrival?

**Predict first.** East records a polisher with a location but no type or asset code. The business requires one string code for each item recorded in storage. The report still lists the original two tools. Can the agent say “East has only two tools and both have codes”?

Append this fact on a new line at the end of `study/west/data.ttl`. Keep the two original tools. Edit only the practice copy.

~~~turtle
lib:polisher lib:keptAt lib:eastSite .
~~~

Run the following command after each edit. Leave off `--check` during the experiment because it compares the results with the original baseline.

~~~sh
python study/west/run.py
~~~

<details>
<summary>Check the second query and the base validation</summary>

After inference there are still 2 rows. The domain of `keptAt` lets the rules infer that the polisher is a `Tool`. East is a `Site`, so the polisher meets the definition of `StoredTool`. The rules also supply the inverse `stores` link. The report requires an `assetCode` on that same tool. The last match is missing.

Find `SHACL base data conforms: False` followed by `lib:polisher missing required value at lib:assetCode`. That error belongs to your edited base data. The second report adds the sander, so both items appear there in either order.

</details>

### Start with the storage records, then look for codes

Save this ready-made query as `study/east-audit.rq`. `UNION` accepts either direction, `OPTIONAL` keeps records without codes and `DISTINCT` combines identical item and code pairs. Query the submitted facts directly without inference.

~~~sparql
PREFIX lib: <https://example.org/tool-library#>
SELECT DISTINCT ?item ?code WHERE {
  { ?item lib:keptAt lib:eastSite }
  UNION
  { lib:eastSite lib:stores ?item }
  OPTIONAL { ?item lib:assetCode ?code }
}
ORDER BY ?item ?code
~~~

~~~sh
python examples/practice.py query study/west/data.ttl study/east-audit.rq
~~~

Expect 3 rows. The polisher's row ends with `#polisher | —`. You can report “East has three distinct tool records. Two have codes. The polisher's code needs verification.” The missing code did not erase the registration. The data alone cannot establish an exact count of physical items on site.

### Make validation miss the polisher, then restore coverage

Open `study/west/shapes.ttl` and compare it with the [original](../../../examples/tool-library/shapes.ttl). If your copy lacks the last two targets below, back it up and copy the original first. The three targets determine **which nodes to check**. Constraints such as `sh:minCount 1` determine **what to check**. Matching any one target is enough.

| Target | Which nodes does it select? |
| --- | --- |
| `sh:targetClass lib:Tool` | Items typed as tools or members of a declared subclass, even without a location |
| `sh:targetSubjectsOf lib:keptAt` | The polisher on the left of “polisher kept at East” |
| `sh:targetObjectsOf lib:stores` | The polisher on the right of “East stores polisher” |

**Step 1. Change only the validation scope.** Comment out the `sh:targetSubjectsOf lib:keptAt ;` line by adding `#` at the start. Rerun the script. The base result changes to `True`. The report still has 2 rows and the audit still has 3. No data was repaired. Validation reloads the original graph without the inferred type or inverse edge. This time the polisher escaped every target. Remove the `#` and confirm the base result is `False` again.

**Step 2. Change only the direction.** Replace the polisher line with the following line. Predict which target still selects it, then run the script and the audit.

~~~turtle
lib:eastSite lib:stores lib:polisher .
~~~

Now `sh:targetObjectsOf` selects the polisher. The report still has 2 rows, the audit still has 3 and the base data still fails. Targeting the subject of `stores` would check East Site by mistake.

**Step 3. Supply just the code.** Assume the asset register has confirmed it. Append this line to `data.ttl`.

~~~turtle
lib:polisher lib:assetCode "T-104" .
~~~

Run both commands again. The report and audit now have 3 rows each, the polisher shows `T-104` and the base data passes. The copy that includes the sander should still fail. Remove the added storage record and code, check that all targets are restored and run `python study/west/run.py --check` before continuing.

**Transfer exercise.** A system records either “refund belongs to order” or “order has refund.” Which end should you check for a missing refund reference?

<details>
<summary>Check the direction and what the agent may conclude</summary>

Select the subject in the first case and the object in the second. Both select the refund itself. Keep the class target to include known refunds with no order link. If a refund has neither the type nor either relationship, all three targets miss it. Reconcile against the source list of refunds before claiming that every refund has a reference.

</details>

See the W3C definitions of [class targets](https://www.w3.org/TR/shacl/#targetClass), [subjects-of targets](https://www.w3.org/TR/shacl/#targetSubjectsOf) and [objects-of targets](https://www.w3.org/TR/shacl/#targetObjectsOf).

---

[← Previous · Stage 2 assessment · Repair an ontology](11b-repair.md) · [Next · 13. Query with SPARQL and validate with SHACL →](13-query-validation.md)
