# 6. Write the meaning as RDF

[简体中文](../../zh-CN/book/06-rdf-to-owl.md) · [Learning path](../../../README.md) · [Glossary](reference.md) · [Topic map](coverage.md)

It's time to write a file. Start with four statements you can draw as arrows. This uses the original small tool library, and the next chapter introduces the expanded [OWL 2 example](../../../examples/owl2/library.ttl).

```mermaid
flowchart LR
    x["lib:drill"] -->|a| p["lib:PowerTool"]
    p -->|rdfs:subClassOf| t["lib:Tool"]
    x -->|lib:keptAt| e["lib:eastSite"]
    x -->|lib:assetCode| v["T-101"]
```

Trace each arrow before reading the code. The second starts at a class. The last ends in text.

~~~turtle
@prefix lib: <https://example.org/tool-library#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .

lib:drill a lib:PowerTool .
lib:PowerTool rdfs:subClassOf lib:Tool .
lib:drill lib:keptAt lib:eastSite .
lib:drill lib:assetCode "T-101" .
~~~

In an RDF triple, the arrow starts at the subject, follows the predicate, and ends at the object. Turtle's `a` is short for `rdf:type`. The first statement types an individual. The second describes a relationship between two classes. It is legal in RDF to use Power Tool as a subject because the class has an identifier too. Interpreting the statements still requires distinguishing a member from a subclass.

The last two objects have different forms. `lib:eastSite` stands for a resource IRI, so another statement can use it as a subject. `"East Site"@en` is a literal with a language tag. `12` in Turtle denotes an integer and differs from the string `"12"`.

## Prefixes, IRIs, and display names

A prefix is a local abbreviation. If you rename `lib:` to `ex:` everywhere in a file and preserve its expansion, the full identifiers remain the same. If two files use `lib:Tool` with different namespace values, they expand to distinct IRIs. Plain RDF matching keeps the terms separate. The axioms determine whether the classes must have the same members. Check the prefix before copying a snippet between examples.

Give East Site an IRI if you want other files to refer to that place. Use `rdfs:label` for names people can read. A **blank node** is available for a resource without a global name. Two separate occurrences of `[ ... ]` introduce two separate blank nodes. Inside OWL-in-RDF they are often used to assemble expressions.

~~~
lib:drill → keptAt → lib:eastSite
lib:drill → assetCode → "T-101"
lib:eastSite → label → "East Site"@en
~~~

## Read the abbreviations

A semicolon repeats the current subject. A comma repeats the current subject and predicate. This excerpt has one subject and three triples, including one for each language label.

~~~turtle
lib:drill a lib:PowerTool ;
    rdfs:label "Drill"@en, "电钻"@zh .
~~~

Parentheses represent an RDF list. In later chapters lists assemble the pieces of an intersection or the steps of a property chain. The order of a chain determines which relation you travel first. The order of ingredients in a class intersection does not change what belongs to it.

<a name="p-1-2"></a>

## The same OWL axiom in different syntaxes

| Syntax | How it expresses the subclass relation | Typical use |
| --- | --- | --- |
| Turtle | `lib:PowerTool rdfs:subClassOf lib:Tool .` | Read or exchange an RDF graph |
| OWL Functional-Style | `SubClassOf(lib:PowerTool lib:Tool)` | Read a specification or see axiom structure |
| Manchester | `SubClassOf: lib:Tool` in the frame `Class: lib:PowerTool` | Read and edit classes and restrictions |
| RDF/XML | XML serialization of the RDF graph containing `rdfs:subClassOf` | Required exchange syntax for conformant OWL 2 tools |
| OWL/XML | OWL-specific XML elements representing the `SubClassOf` axiom | Structured OWL exchange |

An OWL expression often occupies several RDF triples. A restriction can encode the node that represents the restriction, the property under consideration, and the class of possible fillers. A parser can load these triples into a graph. A reasoner that supports their OWL meaning can draw conclusions from them as a unit.

**Exercise.** State that the ladder is a tool kept at East Site. Decide whether this tells you that it is a power tool.

<details>
<summary>Show a hint</summary>

Use `a` for membership and `keptAt` between resources. Then check the direction of the class hierarchy.

</details>

<details>
<summary>Worked answer</summary>

Write `lib:ladder a lib:Tool ; lib:keptAt lib:eastSite .`. The subclass axiom we supplied goes from Power Tool to Tool. It cannot classify the ladder as a power tool. Classification as a Stored Tool depends on whether you loaded its definition.

</details>

<a name="desk"></a>

## Save your first graph and see what the tool read

An agent generated a tool inventory and says “All six facts are there.” How would you check? First see if the file parses. Then check where each arrow points. Only then ask what the rules add. You'll use one command to tell these stages apart.

On the repository home page choose **Code → Download ZIP** and extract it. Open a terminal in the folder containing both `requirements.txt` and `examples`. Follow the [setup instructions](../../../README.md#try-the-lab) to create and activate a Python 3.12 environment and install the dependencies. If you already set it up, just reactivate it. Run these two lines. Look for `.venv` in the interpreter path and `Ready` at the end.

~~~sh
python -c "import sys; print(sys.executable)"
python examples/practice.py init
~~~

Create `first.ttl` as UTF-8 plain text in the new `study` folder. From the code just below the opening diagram copy only the lines from `@prefix lib:` through `lib:drill lib:assetCode "T-101" .`. Keep the blank line. Leave out the ladder for now. You should have seven lines in all, with two prefixes, one blank line and four statements. **Which two facts will the checker report as missing?** Make a prediction, then run this command. Save and rerun it after each edit.

~~~sh
python examples/practice.py rdf study/first.ttl
~~~

Expect two `Missing` lines and a `STOP`. The first identifier on both lines ends in `#ladder`. The last identifiers end in `#Tool` and `#eastSite`. The file parsed successfully. The ladder still needs a type and a location. Append `lib:ladder a lib:Tool ; lib:keptAt lib:eastSite .` on a new line. The semicolon lets both predicates share one subject. Run the command again and look for these three lines.

~~~text
PASS 6 triples / 六条事实正确
raw / 原始 drill a Tool = False ladder a PowerTool = False
RL / 规则扩展 drill a Tool = True ladder a PowerTool = False
~~~

`PASS` means the six asserted facts match the exercise. The checker ignores display labels and statement order. `raw` checks what you wrote. `RL` applies rules in memory and leaves your file alone. Follow drill → Power Tool → Tool to see why the first `False` becomes `True`. You can't follow the arrows backwards. Both `False` results for the ladder tell you the graph lacks a particular type assertion. They cannot prove the ladder is unpowered. Writing the conclusion yourself produces `Extra`.

### Two ways to reach STOP

Start each trial with a passing file. Make one change, predict which stage will stop and then open the answer. Get back to `PASS` after each trial.

**1. Delete the period at the end of line 4, `lib:drill a lib:PowerTool .`** Why does the checker point to line 5 when you haven't touched it?

<details>
<summary>Use the line numbers to repair the syntax</summary>

`Turtle stopped near line 5, column 1` tells you where the parser got stuck. Only when it reached `lib:PowerTool` on the next line did it discover that the previous statement was unfinished. Read lines 4 and 5 together in the diagnostic. Restore the period `.` on line 4. Neither a line break nor the ideographic full stop `。` ends this statement. There is no `Missing` yet because the checker never got to compare facts.

</details>

**2. On the ladder line alone, change `lib:eastSite` to `"eastSite"`.** You still have six triples. Can you follow the ladder's `keptAt` arrow to the same site as the drill?

<details>
<summary>Compare the two differences and try another spelling</summary>

The first two terms on the `Missing` and `Extra` lines agree on the ladder and the location property. Compare just the third term.

| Diagnostic | Where the arrow ends | Can you follow it to other facts about the site? |
| --- | --- | --- |
| `Missing` (expected) | `<https://example.org/tool-library#eastSite>` | Yes. The drill points to this IRI too. |
| `Extra` (found) | `"eastSite"` | No. A literal cannot be the subject of the next triple. |

Replace the quoted value with the full IRI in angle brackets from the table. Keep the period and rerun. The check passes even though the drill uses a short name and the ladder uses a full IRI. Expand `lib:` and both arrows land on the same node. When checking an agent's graph, compare subjects, predicates and objects in turn. A count alone would miss this error.

</details>

**3. The assistant says “just one missing quote.” Will fixing it be enough?** Keep the first seven lines. Replace the entire ladder line with the one below. The closing quote is missing on purpose. Predict what will happen if you add only that quote, then test your prediction.

~~~text
lib:ladder a lib:Tool ; lib:keptAt "eastSite .
~~~

<details>
<summary>Repair the syntax, then follow the link to the site</summary>

Save and rerun `python examples/practice.py rdf study/first.ttl` after each step. Read the reason for each `STOP` before deciding what to change.

1. **Leave the line as shown.** Look for line 8 and `Check the closing quote`. The parser is still reading the string, so it cannot check the site yet. This works whether or not your editor adds a final newline.
2. **Add only the closing quote.** The line now ends in `"eastSite" .`. Expect `Missing` and `Extra` instead. The file parses, but the ladder points to text. If you see `Check the final period`, restore the period first.
3. **Replace all of `"eastSite"` with `lib:eastSite`.** Keep the period and rerun. Expect `PASS 6 triples`. Both tools now point to the same site.

If you used the full address and see `Space inside IRI`, compare the text inside the angle brackets with the table above. Check for `east Site` in place of `eastSite`. The address must match the drill's site exactly. The checker only reads your file. Save each repair yourself.

</details>

Work in `study/` from here on. `init` fills in missing copies. To start an exercise over, rename that copy as a backup and rerun `init`. You author `first.ttl` yourself. If a file cannot be found, check for a hidden `.txt` suffix and confirm the terminal is still at the repository root.

## Bring the repair sheet into the lab

Return to the [Chapter 5 handoff](05-design-method.md). Supply opening timestamps for the three tickets. Create `study/tickets.ttl` and try writing it yourself. Use `:concerns` to link a ticket to its item, `:opened` for the timestamp and `:model` for the item's model. The empty string before the colon is also a prefix. The `^^` notation supplies a datatype for the quoted text. Follow the date format here. [Chapter 10](10-datatypes-metadata.md) discusses value ranges.

<details>
<summary>Check the input and keep it for Lesson 13.2</summary>

~~~turtle
@prefix : <https://example.org/repairs#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

:S1 :model :M8 .
:S2 :model :M8 .
:W1 :concerns :S1 ; :opened "2026-06-01T09:00:00Z"^^xsd:dateTime .
:W2 :concerns :S1 ; :opened "2026-06-04T14:00:00Z"^^xsd:dateTime .
:W3 :concerns :S2 ; :opened "2026-06-02T10:00:00Z"^^xsd:dateTime .
~~~

Follow W2 to S1 and then M8. Does the date still belong to W2? Attaching it to S1 would mix up Monday on W1 and Thursday on W2. This snapshot uses its own namespace and records just the facts. In the next stage a [working query](13b-weekly.md#tickets) will test the change you predicted on paper.

</details>

## Expand the prefix before changing examples

The small lab expands `lib:drill` to `https://example.org/tool-library#drill`. The full example expands it to `https://example.org/ontology-course/library#drill`. These are different IRIs. The labs run separately. Similar names alone establish no identity. Check `@prefix` before copying statements.

[Primer §1.2](https://www.w3.org/TR/owl2-primer/#OWL_Syntaxes) · [RDF 1.1 Concepts](https://www.w3.org/TR/rdf11-concepts/) · [Turtle](https://www.w3.org/TR/turtle/)

---

[← Previous · 5. Design an ontology you can test](05-design-method.md) · [Next · 6.2. When two catalogs say “drill” →](06b-catalogs.md)
