# 2. Classes, individuals, properties, and axioms

[简体中文](../../zh-CN/book/02-building-blocks.md) · [Learning path](../../../README.md) · [Glossary](reference.md) · [Topic map](coverage.md)

## Change a sticker before you draw the graph

Take the two drills from Chapter 1. Give each physical item a card, **A** and **B**. The asset stickers read `T-101` and `T-103` respectively. Both drills use model `D-18`. The desk assistant needs to look up repairs by asset code and instructions by model.

Treat the following corrections independently. Point to the card you would edit before opening the answer.

1. A gets a new sticker with asset code `T-901`. Staff still need its repair history. What changes for B?
2. The product team corrects the manual link for D-18. Both drills should lead to the new manual. How many edits does that take?

<details>
<summary>Check both corrections, then return to the original codes</summary>

For the first correction, edit A's code. Its tickets still point to A. B stays unchanged. This assumes the tickets already refer to a stable asset identifier. If the old system saved only the printed text, preserve the mapping from both codes to the same item before replacing the sticker. Otherwise the old repairs may become hard to find.

The second correction takes one edit. Give the shared model record a card **M** and keep the manual link there. Both items reach M through “has model.” Copying the link onto each item creates two places to update and a chance to miss one.

</details>

The diagram uses the original codes. A, B and M stand for objects we track separately. The text boxes contain recorded values. Only A's type path is drawn so you can see what each arrow does.

```mermaid
flowchart LR
    a["Item A"] -->|instance of| d["Drill"]
    d -->|subclass of| p["Power tool"]
    a -->|has model| m["Model record M"]
    b["Item B"] -->|has model| m
    a -->|asset code| x["Text T-101"]
    b -->|asset code| y["Text T-103"]
    m -->|model code| z["Text D-18"]
```

**T-101 and D-18 both look like codes. Why draw a separate M?** Both codes are text here. The model record has a manual of its own, and several items refer to it. If all you need is to print the model code, recording text on the item can be enough. If you later need the date and operator of each sticker change, the change itself may deserve a record.

<a name="p-4-1"></a>

## A class groups things, and an individual is one thing

Power Tool is a class. It contains the things that count as power tools. This particular drill is an individual, and we can say it belongs to the class. That same drill can also be a Library Asset or a Tool Requiring Training. OWL class membership need not be exclusive.

| Statement | What it tells you | Mistake to watch for |
| --- | --- | --- |
| Item A is a drill | One individual belongs to a class | Making A a subclass of Drill |
| Every drill is a power tool | The members of Drill are contained in Power Tool | Reading the statement in reverse |
| A has model M | Two individuals are linked | Modeling the product-model link as a subclass relation |
| A has asset code “T-101” | One individual has a string value | Confusing an object's identity with its displayed code |

The first two statements imply that A is a power tool. Does the third make M a power tool too? Imagine lending both drills out. M remains a record in the catalog. Membership followed by a subclass link supports the inference about A. Following “has model” does not transfer A's type to M.

“Every drill is a power tool” can be true in a library with zero drills. A subclass statement alone leaves both classes free to be empty. When you assert the type of a particular drill, you give a reasoner something to classify. You can also require the existence of something without giving it a name, as you will see in the next chapter.

<a name="p-4-4"></a>

## Three kinds of properties connect different things

An **object property** connects individuals. The statement that a drill is kept at East Site allows you to ask who runs that site or what else it stores. Both ends of the relation are objects you can describe further.

A **data property** connects an individual to a value. An asset code can be a string, a year an integer, and a power rating a decimal. An inventory system that uses leading zeros needs to preserve the string `"00101"`. Converting it to the number 101 changes what the record expresses.

An **annotation property** adds descriptive information. A class can have the labels “Power tool” and “电动工具” and keep the same identity. The label contains the word “power,” but that does not give members a power-source relation. Labels, attribution, and notes on axioms do not participate in these logical inferences under OWL 2 Direct Semantics.

### Which arrow should you draw?

Read the sentence in full. **Every X is a Y** describes how two classes fit together. **This particular X belongs to Y** classifies an individual. For the other cases, replace “is” with a specific verb and inspect the far end. If you need to follow it to more records, try an object. If you need the exact text or quantity recorded, use a value.

“Has model” is a **property** you can reuse for many items. “A has model M” is one **fact** stated with that property. A relationship between two individuals uses an object property. The property gives that kind of relationship a reusable name.

**Try a real file.** Read three lines beginning at `lib:drill` in the [sample data](../../../examples/tool-library/data.ttl). Leave the syntax for later. Here `lib:drill` plays the part of A, `lib:eastSite` is another object you can follow, and `"T-101"` is the value on the sticker. Do the letters `drill` in the name prove membership in a Drill class?

<details>
<summary>Check only what the files support</summary>

This smaller example assigns the item directly to `lib:PowerTool`. It links the item to a site with `lib:keptAt` and records its code with `lib:assetCode`. It leaves out the diagram's Drill class and model record. A human may recognize the name. A program needs a type assertion or axioms that imply the type. The [vocabulary](../../../examples/tool-library/ontology.ttl) and the sample data identify `lib:PowerTool` as a class and `lib:drill` as an individual. Capitalization is a naming convention here.

</details>

### How can one code per tool still lead to the wrong tool?

Return to the [sample file](../../../examples/tool-library/data.ttl). The clerk has checked that the drill and the ladder are two different physical items. The last three columns are snapshots. Each sticker change updates just the drill's code.

| Item we keep tracking | Original | First change | Second change |
| --- | --- | --- | --- |
| Drill `lib:drill` | T-101 | T-901 | T-102 |
| Ladder `lib:ladder` | T-102 | T-102 | T-102 |

The desk asks the assistant to send T-102 for repair. Work through one column at a time. Start from each item and count its codes in that column. Now circle every T-102 in the column and trace each row back to its item. **When does the “one code per item” check pass even though the assistant needs to stop and ask for evidence?**

<details>
<summary>Check the candidates and draft a reply to the desk</summary>

Only the ladder matches at first and after the first change. After the second change, each item has one code, yet the lookup finds both. Try replying, “T-102 matches a drill and a ladder. I haven't opened a ticket. Please check the serial number on the tool or its asset record.” Choosing the first row treats display order as evidence. Merging the records loses a physical item.

Take it one step further. Imagine a year has passed. The ladder has been retired and only the drill has T-102. Can today's single match tell you which tool was repaired a year ago if the ticket lists only T-102? Look up the code assignment when the ticket was opened. If the code was shared then too, look for the serial number recorded at the time or a verified link to the item. Keep any verified ticket links intact when a sticker changes.

</details>

<details>
<summary>Optional lab · Change one value and see two matches pass validation</summary>

Follow the [setup instructions](../../../README.md#try-the-lab) and run these commands from the repository root. Run the first line only once to make a separate copy. If you get `FileExistsError`, pick a fresh directory name and update the paths below too.

~~~sh
python -c "from shutil import copytree; copytree('examples/tool-library', 'sticker-lab')"
python sticker-lab/run.py
~~~

In `sticker-lab/data.ttl`, replace `"T-101"` with `"T-901"`, keeping the quotes. Save and rerun only the second command. Replace that same value with `"T-102"`, save and rerun. Skip the initial zero rows for now. Each time, compare the two lines under `SPARQL after inference` with the table by item name. Row order can change. On the last run look for `lib:drill T-102`, `lib:ladder T-102` and `SHACL base data conforms: True` together.

Why does it still say `True`? The [validation rules here](../../../examples/tool-library/shapes.ttl) count codes for each tool. They require [at least one and at most one](https://www.w3.org/TR/shacl/#MinCountConstraintComponent) string code. They never count tools for each code. The final `False` on the `missing-code` line comes from a separate test that deliberately omits the sander's code. [Chapter 13](13-query-validation.md) explains why the query returns zero rows before inference and two after it. This lab reads and checks local data only. It sends no repair requests.

</details>

## Keep identity apart from names and classifications

East Site can rename “Drill A” to “Portable drill” and add a second-language label without minting a new identifier. Two sites can each own something called “Drill A” and need separate identifiers for them. Compare what each record refers to before joining data from different sources.

The same phrase can play different modeling roles. A catalog may maintain “power tools” as an entry that an editor can move in a menu. A reasoner may need a class whose members satisfy a set of conditions. The labels may match, but the modeler should be able to say what each resource represents.

## An expression describes, and an axiom says something

Picture one circle for tools and another for things kept at some library site. Their overlap is a **class expression**. We can name a class Stored Tool and write one of two **axioms** about it.

- Every Stored Tool is in the overlap. These are necessary conditions for membership.
- Stored Tool consists of exactly the overlap. These conditions work both ways. A known tool that is kept at East Site is enough to infer membership.

This difference accounts for many surprising first attempts at classification. Say both directions aloud: “A member must satisfy the condition” and “satisfying the condition gets you into the class.” Decide which one your domain supports.

You may hear **TBox** for general vocabulary axioms, **ABox** for individual assertions, and **RBox** for property axioms such as inverse relations or subproperties. They are useful discussion terms. Files and business modules may be organized differently, and inference depends on the axioms taken together.

**Check your understanding.** Every sander is a power tool and T-105 is a power tool. Is T-105 a sander?

<details>
<summary>Show a hint</summary>

Draw two subclasses pointing to Power Tool. Where else could T-105 belong?

</details>

<details>
<summary>Check your reasoning</summary>

The statements allow T-105 to be a drill. If the library knows conditions that really characterize sanders and has evidence that T-105 meets them, an equivalent class definition may support the classification.

</details>

## Turn the repair note into claims you can challenge

Take W1 again. “This is a repair ticket. The item is S1. The number is W1.” Give each “is” a precise verb. You need to look up an item from a ticket and all tickets for an item. Which things need identities?

<details>
<summary>Read the drawing one line at a time</summary>

| Your drawing should say | Roles of the two ends | What a wrong arrow would do |
| --- | --- | --- |
| W1 is an instance of Repair Ticket | Individual, class | Drawing W1 as a subclass leaves the ticket's own type unstated |
| W1 concerns S1 | Two individuals | A text value would break the path through S1 to its model |
| W1 has number “W1” | Individual, string | Using the displayed number as a company-wide key can mix up branches |
| Every Repair Ticket is a Work Order | Two classes | Reversing this would classify cleaning orders as repair tickets |

Read the link backwards. You can find W1 starting from S1 without making S1 a ticket. Suppose we define a ticketed tool as exactly a tool that at least one repair ticket concerns. Mark S1 as a tool and tick off both conditions before classifying it. Sharing M8 gives S2 no ticket evidence.

</details>

## Try a new domain with a cinema assistant

A cinema has two different films called *Coast*. The cinema manager says, “007 and 008 show the same film. 009 shows the other one.” The assistant needs the running time and film type for each screening. Use only the evidence below and sketch your answer on paper.

| Film ID | Title | Minutes | Recorded type |
| --- | --- | ---: | --- |
| F1 | Coast | 80 | Documentary |
| F2 | Coast | 95 | Film |

Every documentary is a film. Keep the leading zeros when displaying screening codes. Screenings 007 and 008 show F1. Screening 009 shows F2.

1. Write one statement of membership, one subclass statement, one link between individuals and one statement about a value. Which two objects should point to the same destination?
2. A customer asks, “Is 008 a documentary?” Restate the question with a precise subject. What can you say about 009?
3. The cinema switches only 008 to F2. Predict all three running times. Which single link should change?

<details>
<summary>Hint · How many rows would a title lookup produce?</summary>

Match each screening to the film table by title. Three screenings hit two rows each, giving six rows. Even if you keep just one row per screening, you have no basis for choosing between 80 and 95. Try letting two screenings share one film object.

</details>

<details>
<summary>Check the four statements and the result of switching films</summary>

| Your drawing should support | Modeling decision |
| --- | --- |
| F1 is a documentary | An individual belongs to a class |
| Documentary is a subclass of Film | Every documentary is a film. The reverse needs more evidence |
| Screenings 007 and 008 each show F1 | Two individuals use the same object property to reach one film |
| F1 runs for 80 minutes and screening 007 has code `"007"` | Two data properties. One records minutes and the other preserves the printed code |

The question is “Is **the film shown at 008** a documentary?” Before the switch, yes. Screening 008 shows F1. We can also infer that F1 is a film. The screening itself does not inherit the film's type through “shows.” F2 is recorded as a film. Whether it is a documentary remains unknown.

| Screening | Before | After |
| --- | --- | --- |
| 007 | F1 · 80 | F1 · 80 |
| 008 | F1 · 80 | F2 · 95 |
| 009 | F2 · 95 | F2 · 95 |

Remove the old link from 008 to F1 and point 008 to F2. Adding a second link alone would return two films for 008. If 007 also changed to 95, check whether you edited the shared F1 record. If 008 still shows 80, check whether you copied the running time onto the screening.

**Reverse the test.** Start from the original schedule. Correct F1's duration to 82 minutes. Both 007 and 008 should change. Screening 009 should stay the same. Can the same drawing explain both changes?

</details>

**Keep for the next step**　From here on, T-101 is shorthand for item A wearing that sticker. Trace the path from A to Power Tool on paper. Read each arrow aloud in its direction. In the next chapter we isolate this path.

[Primer §4.1](https://www.w3.org/TR/owl2-primer/#Classes_and_Instances) · [Primer §4.2](https://www.w3.org/TR/owl2-primer/#Class_Hierarchies) · [Primer §4.4](https://www.w3.org/TR/owl2-primer/#Object_Properties) · [Primer §4.8](https://www.w3.org/TR/owl2-primer/#Datatypes)

---

[← Previous · 1. What problem does an ontology solve?](01-why-ontology.md) · [Next · 3. Reason by looking for counterexamples →](03-thinking-in-models.md)
