# 4. Put the ontology in a system

[简体中文](../../zh-CN/book/04-place-in-stack.md) · [Learning path](../../../README.md) · [Glossary](reference.md) · [Topic map](coverage.md)

## The code is blank. Why did the import pass?

An AI assistant lists the items at East Site. The ladder shows `T-102`. The drill has a blank space next to it. The import report says the submission passed. A teammate suggests hiding rows with blank codes and marking the remaining items as available to borrow. **What would that actually fix?**

Try it on paper first. Take the drill with the `T-101` sticker from Chapter 1. The export uses `lib:drill` to identify the item. The `assetCode` field records the text on the sticker. All three exports say the drill is a power tool kept at East. The ladder keeps its code throughout. Give the system one version at a time.

| Version | Code on the drill record | What to draw |
| --- | --- | --- |
| A | `"T-101"` | One code arrow ending at the text T-101 |
| B | The code statement is missing | No code arrow |
| C | `""` | One code arrow ending at a string of length zero |

The desk has three rules. Every power tool is a tool. After inference the catalog lists tools stored at East with a matching code value. The receiver requires exactly one string code per tool. **Read that last rule literally.** Predict the number of catalog rows, whether the submission passes and whether the assistant can promise the drill to a borrower.

<details>
<summary>Compare the three exports and identify the one on screen</summary>

| Version | Can we infer the drill is a tool? | Catalog rows | Original validation | Can we promise the drill? |
| --- | --- | ---: | --- | --- |
| A | Yes | 2 | Pass | Check live records first |
| B | Yes | 1, the ladder alone | Missing code | Insufficient evidence |
| C | Yes | 2, the drill's code looks blank | Pass | Insufficient evidence |

**Of these three exports, only C matches the screen.** Count the arrows. In B there are none for the drill's code. The query needs a code, so the whole drill row disappears. In C there is one arrow and its destination is a string. Both the query and the check succeed. Hiding C's blank row would make the screen look like B while leaving the bad value in the import.

If you predicted zero rows for B, look for the unchanged ladder. If you expected C to fail, try writing “a code must contain at least one non-whitespace character” into the submission rules. That's an extra requirement.

</details>

Three spaces can also look blank on screen. Could you tell from that row alone whether the export contained an empty string? [Try both inputs](#blank-codes).

## Trace one record through the system

```mermaid
flowchart LR
    f["Submitted facts<br/>Drill, site, code"] -->|apply ontology| g["Infer types and inverse links"]
    g -->|catalog query| q["Which rows appear?"]
    f -->|validate submission| v["Can we accept it?"]
    q -->|select an item| s["Lending service"]
    db["Live loans, holds and repairs"] -->|recheck at write time| s
```

The lab runs two paths side by side so you can compare visibility and acceptance. A production system could reject an invalid submission before publishing it. The lending service is part of the design here. The catalog script only reads files.

| Question | Where to look | Evidence |
| --- | --- | --- |
| What did the source send about this item? | [Fact graph in data.ttl](../../../examples/tool-library/data.ttl) | Follow `lib:drill` to its type, site and code. A shared identifier lets another system link to the same item |
| Which meanings apply across items? | [Ontology in ontology.ttl](../../../examples/tool-library/ontology.ttl) | Every power tool is a tool. Reading “the drill is kept at East” in reverse gives “East stores the drill” |
| Which rows appear? | [Query in find-tools.rq](../../../examples/tool-library/find-tools.rq) | Start at East, follow the inverse link, then require a stored tool with a code. All three conditions must match the same item |
| Can we accept this submission? | [Checks in shapes.ttl](../../../examples/tool-library/shapes.ttl) | Count the codes on each tool and check the datatype. These rules leave the string contents open |
| What if two desks request the drill at once? | Lending service and transactional database | Recheck eligibility, repairs, holds and open loans when writing. Make the check and claim atomic so at most one request succeeds even if both desks saw the item as free |

The **knowledge graph** connects individual things and facts. The **ontology** gives reusable meanings to the terms and relationships. You can store both in one graph. Source records can stay in a database while a mapping program turns rows into graph statements. **RDF** describes how the graph fits together. **Turtle** and **RDF/XML** are two ways to write it to a file.

Now match the names to the jobs. **RDFS and OWL** describe classes and relationships that a reasoner can use to derive facts. Adding those conclusions to the graph used for queries is called **materialization**. **SPARQL** matches patterns against a dataset. **SHACL** checks a particular graph against submission rules. Changing the input graph can change both the matching rows and the set of items checked.

## Can a missing code be consistent with the ontology?

For a thought experiment, add “every tool has at least one code” to the ontology. The sample ontology itself has no such rule. B can still be consistent. Imagine the sticker is on the drill at the desk and the export dropped a column. A code exists, yet the file supplies no value. The assistant cannot guess T-101 from the rule.

SHACL's `minCount 1` counts values in the graph being checked. B has zero and fails. C has one empty string and meets the count. To reject C we need a constraint on the contents.

<a name="blank-codes"></a>

<details>
<summary>Optional lab · Change one input, then change one acceptance rule</summary>

1. Use the [setup instructions](../../../README.md#try-the-lab) to prepare Python. If you already have a `study/west` folder, rename it to keep your work. Run `python examples/practice.py init` from the repository root. Only edit the fresh files under `study/west/`.
2. **A**　Run `python study/west/run.py --check`. Look for `All lab checks passed.` Record `SPARQL after inference` and `SHACL base data conforms`. Expect 2 rows and `True`. Before inference the query returns zero rows because the inverse link and required type are missing. The final `base + missing-code record` check adds a sander with a deliberately missing code. That result stays `False`. Identify violations by item name, since their order can vary.
3. **B**　In the `lib:drill` section of `data.ttl`, delete the entire `lib:assetCode "T-101" .` line. Change the semicolon at the end of the preceding line to a period, giving `lib:keptAt lib:eastSite .` Save. After each edit run `python study/west/run.py`. Leave off `--check` because it compares against the original answers. Expect 1 row and `False`. The report names `lib:drill` and its missing `lib:assetCode`.
4. **C**　Undo both edits from B, including the punctuation. Replace only `"T-101"` with `""`. Save and rerun. Expect 2 rows and `True`. Find `lib:drill [blank, length=0]`. The script adds the bracketed hint for display. The file still contains an empty string.
5. **Make a second export that looks the same on screen.** Press the space bar three times between the quotes. Predict the result, then save and rerun. You still get 2 rows and `True`, but now you see `[blank, length=3]`. The script counts characters in the original value. A minimum length of one would reject C and let all three spaces through.
6. **Change only the acceptance rule.** Keep the three spaces. In `shapes.ttl`, insert the following line immediately above `sh:datatype xsd:string`.

~~~turtle
sh:pattern "\\S" ;
~~~

Type two backslashes in the file. The regular expression receives `\S` and requires at least one non-whitespace character. Save and rerun. The catalog still has 2 rows. Base validation changes to `False` and the report names `lib:drill` and `PatternConstraintComponent`. Keep the new rule and try `""`, `"T-102"` and `"T-101"` on the drill in turn. Save and rerun each time. Compare your results with the table. Which change removes the entire drill row?

| Drill code | Drill in the catalog after inference | Original rule | With `pattern` |
| --- | --- | --- | --- |
| Statement omitted | No drill row, only the ladder | Missing value | Missing value |
| Empty string | `[blank, length=0]` | Pass | Pattern violation |
| Three ordinary spaces | `[blank, length=3]` | Pass | Pattern violation |
| T-102, same as the ladder | `lib:drill T-102` | Pass | Pass |
| T-101 restored | `lib:drill T-101` | Pass | Pass |

**A borrower asks for T-102. Can the assistant pick the first row?** Circle `lib:drill` and `lib:ladder` in the run with duplicate codes. Each item has one acceptable string, yet the code identifies two candidates. The assistant should explain the ambiguity and ask the desk to check the physical item against the register. Even after resolving the identity, it can confirm a loan only when the lending service has rechecked live records and returned a success receipt.

Leave `"T-101"` in place, remove the added rule and rerun `python study/west/run.py --check`. If parsing fails, check the semicolon, period and backslashes before drawing conclusions about validation. [Chapter 12](12-capstone.md) walks through the inputs used by the script.

</details>

## Which part would you change?

The asset register says T-101 but the export looks like C. Operations wants the code back on screen today, future blank submissions rejected and two desks prevented from lending the same item simultaneously. Which requests can a query edit alone satisfy? Now suppose both the catalog and the repair system also need the new definition “every cordless drill is a power tool.” Where should that change go?

<details>
<summary>Give each request a separate acceptance test</summary>

A query edit alone meets none of the first three requests. It can change which rows people see. It cannot restore a missing fact, reject an import or claim the item.

- **Restore the fact.** Compare the register and export. Fix the mapping that lost the code and export again. The catalog should display T-101. If the register itself is blank, ask the registrar to verify it.
- **Reject bad values.** Add the content requirement to validation. Retest B, C and the spaces. Check that A still passes.
- **Prevent double lending.** Have two requests compete for the same item and verify that at most one active loan is created. The assistant needs a successful receipt before claiming the loan went through. [Chapter 21](21-approval.md) reproduces the same race with a stock reservation.
- **Share a definition.** Make Cordless Drill a subclass of Power Tool in the ontology. Give both systems those rules and an item classified only as a cordless drill. Check that both derive Power Tool and Tool. Changing the sticker on one drill would only change that item’s record.

</details>

## When a lightweight vocabulary is enough

A navigation menu for powered and manual equipment may only need well-maintained terms and a hierarchy. If you need alternative labels, concept mappings, or links for navigation, explore SKOS. An OWL model earns its keep when you need to classify things from multiple facts or detect incompatible axioms across teams.

A relational database can enforce keys and handle transactions. When there is an explicit completeness guarantee, an application can use a missing SQL row as evidence of absence. That guarantee needs a scope, for example a specific data source, interval, and refresh point. A graph drawn from open sources has a different contract.

**Exercise.** Who should answer “Which tool has no open loan at 2 p.m. and has been borrowed more than five times in the last six months?”

<details>
<summary>Show a hint</summary>

Underline the time window. Which records must be complete to rule out an open loan?

</details>

<details>
<summary>Check your reasoning</summary>

Use the operational database or query a well-defined dataset for time, completeness, and counts. An ontology can align terms such as Loan, Return, and Tool and help discover the assets to consider.

</details>

## Hand one ticket to four different people

Switch inputs. The technician confirmed W1 concerns S1, but the export contains only “W1 is a repair ticket, number W1.” The receiving system has no access to the desk notes. Keep the rule that each ticket concerns exactly one tool. Separate what you know from what the system received. Who can fill in S1?

<details>
<summary>Compare the results before and after restoring the link</summary>

| Question | Export alone | After adding W1 concerns S1 |
| --- | --- | --- |
| Reasoner — must an item exist? | Yes, identity unknown | Yes, S1 is known |
| Query — require number and item | 0 rows | 1 row with W1 and S1 |
| Validation — require one submitted item identifier per ticket | Missing value | This check passes |
| Desk — can we lend S1 now? | Insufficient evidence | Still check repair closure, reservations and current loans |

Someone with access to the source ticket should re-export it. Similar labels, a shared model or even one visible candidate cannot confirm the link for the source. Another desk could still lend the item a moment later. The lending service must check again and prevent a double loan when it writes the transaction.

</details>

**Keep for the next step**　Note which row vanishes, which field is missing and which type still follows. Next decide what to add so you can answer who borrowed the item.

[RDF 1.1 Primer](https://www.w3.org/TR/rdf11-primer/) · [SHACL · minCount](https://www.w3.org/TR/shacl/#MinCountConstraintComponent) · [SHACL · pattern](https://www.w3.org/TR/shacl/#PatternConstraintComponent)

---

[← Previous · 3. Reason by looking for counterexamples](03-thinking-in-models.md) · [Next · 5. Design an ontology you can test →](05-design-method.md)
