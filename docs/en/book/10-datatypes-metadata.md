# 10. Datatypes, annotations, and ontology versions

[简体中文](../../zh-CN/book/10-datatypes-metadata.md) · [Learning path](../../../README.md) · [Glossary](reference.md) · [Topic map](coverage.md)

The library wants to classify loans planned for 1 through 24 whole hours as short loans. Decide who supplies the duration, how units are normalized, and whether the upper endpoint is included. OWL can classify an individual from that normalized value. Compute the elapsed time from two timestamps in the data pipeline or source system.

<a name="p-7"></a>

## Values, data ranges, and restrictions on individuals

```mermaid
flowchart LR
    h["Planned hours"] --> a["12 hours"]
    h --> b["25 hours"]
    a --> c["A qualifying value exists"]
    b --> d["This value lies outside"]
    c --> e["ShortLoan follows"]
    d --> f["Could another value qualify?"]
```

A datatype gives you a set of values such as the integers. A facet selects values from that set. Applied together, `minInclusive 1` and `maxInclusive 24` keep the integer endpoints. Using an exclusive facet removes the respective endpoint.

~~~turtle
lib:ShortDurationHours a rdfs:Datatype ;
    owl:equivalentClass [
        a rdfs:Datatype ;
        owl:onDatatype xsd:integer ;
        owl:withRestrictions ( [ xsd:minInclusive 1 ] [ xsd:maxInclusive 24 ] )
    ] .
~~~

This definition contains integer values. Short Loan contains individual loan events. The sample defines it as `Loan and (durationHours some ShortDurationHours)`. The value 12 falls in the range, so loan 17 is a Short Loan. The value 25 does not put loan 18 in that class. Since the sample does not make duration functional, that record on its own also fails to prove that loan 18 is outside the class. It might have another duration value.

| Requirement | How to express it |
| --- | --- |
| Use a value within an interval | A datatype restriction with facets supported by the base datatype |
| Allow exactly three status-code values | `DataOneOf` enumerates values. `ObjectOneOf` enumerates individuals |
| Constrain every recorded duration to a range | A data property `only` restriction. Add an existence condition if needed |
| Require a specific value, such as 24 | A data property `value` restriction |
| Allow at most one duration | A functional data property. This constrains values, which can have different lexical forms |
| Require a supplied integer between 1 and 24 | Validate the submission graph's presence, datatype, and boundaries with SHACL or in the application |

You can also take intersections, unions, and complements of data ranges. “1 through 24 or 48 through 72” names a union of two intervals. Check that your tool supports the datatypes and facets involved. Validate units and representations before running a reasoner, particularly when the original file supplies `"12"` as a string.

<a name="short-form"></a>

## Why can a short loan fail the short-loan form?

**Try this on paper.** The library bills on return using the duration planned at checkout. A borrower plans to keep a tool for 25 hours. A second system later sends the number 1. The importer puts both numbers in `durationHours`. A billing agent proposes the short-loan rate. Answer these two questions separately.

| Who is asking? | What evidence is needed? |
| --- | --- |
| OWL reasoner | Given a loan, can we establish that at least one duration is an integer from 1 through 24? |
| Short-loan form | Is there exactly one submitted planned duration, and is it an integer from 1 through 24? |

<details>
<summary>Decide what the agent should do first</summary>

The value 1 satisfies `some`, so `ShortLoan` follows. The form has two problems. The planned duration has two distinct values and 25 exceeds the limit. Keep both source records, pause submission and find out what each number measures. Picking the smaller value, averaging the two or letting the latest arrival win would lose evidence.

</details>

### Run both checks on the same file

Follow [Chapter 7](07-core-owl.md#probe) to set up Python, `study/`, JDK 17 and `study/robot.jar`. Copy the original [library.ttl](../../../examples/owl2/library.ttl) to `study/hours.ttl`. Find these two existing lines and **leave them unchanged for now**.

~~~turtle
lib:loan18 a owl:NamedIndividual, lib:Loan ;
    lib:durationHours 25 .
~~~

Create `study/short-form.ttl` containing only the following. `sh:targetNode` selects `loan18` even if its duration is missing. `sh:path` selects the planned duration. The two count constraints together require exactly one value. The remaining three constraints check its type and bounds. **This form applies only to short-loan requests.** An ordinary loan can be planned for 25 hours.

~~~turtle
@prefix lib: <https://example.org/ontology-course/library#> .
@prefix sh: <http://www.w3.org/ns/shacl#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

lib:ShortForm a sh:NodeShape ;
    sh:targetNode lib:loan18 ;
    sh:property [
        sh:path lib:durationHours ;
        sh:minCount 1 ;
        sh:maxCount 1 ;
        sh:datatype xsd:integer ;
        sh:minInclusive 1 ;
        sh:maxInclusive 24
    ] .
~~~

Run the commands **separately** from the repository root. Edit only `study/hours.ttl` and repeat both checks after each save. HermiT tests class membership. pySHACL checks the submitted graph with pre-inference disabled by `-i none`. A violation gives the second command a nonzero exit status and a report you can read.

~~~sh
java -cp study/robot.jar examples/Probe.java study/hours.ttl loan18 a ShortLoan
python -m pyshacl -i none -s study/short-form.ttl study/hours.ttl
~~~

Expect `UNKNOWN` and `Conforms: False`. Look for `Focus Node: lib:loan18`, `Result Path: lib:durationHours`, `MaxInclusiveConstraintComponent` and the value 25. One out-of-range value suffices to fail the form. The original model still allows another value that qualifies, so it cannot rule out a short loan.

### Find out what the second value measures

1. **Keep 25.** Append the following on a new line at the end of `hours.ttl`. Save and rerun. Find both causes under `Results (2)`. The order can vary.

~~~turtle
lib:loan18 lib:durationHours 1 .
~~~

2. Suppose you check the original records. The planned duration was 25 hours. The actual duration recorded at return was one hour. **Replace only the line you just appended with the two lines below.** Keep the original plan. Rerun both commands. Which violation disappears?

~~~turtle
lib:actualHours a owl:DatatypeProperty .
lib:loan18 lib:actualHours 1 .
~~~

<details>
<summary>Check the repair and decide whether to submit</summary>

Step 1 gives `YES` together with `MaxCountConstraintComponent` and `MaxInclusiveConstraintComponent`. Step 2 returns to `UNKNOWN` with only the upper-bound violation. The definition of a short loan never looks at `actualHours` and the form counts only `durationHours`. If two violations remain, check for a leftover `durationHours 1`.

The fields now have separate meanings. The plan is still 25 hours. Check the ordinary loan process. Changing the plan to 24 just to pass this form would misrepresent the request. In a real system keep the source, unit and timestamp too.

</details>

### Change one condition to distinguish unknown, false and inconsistent

Remove both `actualHours` lines to return to the original 25 hours. Suppose the business confirms that a loan has at most one planned duration. Append this axiom. It affects **every** record that uses the property.

~~~turtle
lib:durationHours a owl:FunctionalProperty .
~~~

Rerun once. Then keep the axiom and append `lib:loan18 lib:durationHours 1 .` again. Even if the first command throws an exception, run the form check separately.

<details>
<summary>Why does one case give NO and the other an exception?</summary>

With 25 alone the answer is `NO`. Functionality rules out any other distinct planned duration, and the only possible value is out of range. The form still reports just the upper-bound violation.

With both 25 and 1, two distinct integers would have to be the same value. The probe exits with an `INCONSISTENT` exception. Stop using the classification. The form can still report both the extra value and the exceeded limit. Functionality neither chooses a winner nor requires a value to be supplied.

</details>

### Test the endpoints and the quotation marks

Make a fresh copy of the original example at `study/hours.ttl` with no functionality axiom or second value. Replace only the `25` for `loan18`, trying `0`, `1`, `24` and `"24"` in turn. Finally try an empty field by replacing the entire `loan18` block with the single line `lib:loan18 a owl:NamedIndividual, lib:Loan .` including the final period. Run both commands after each edit.

<details>
<summary>Check five results and decide what to fix first</summary>

| Submitted value | HermiT | Form report keywords |
| --- | --- | --- |
| `0` | UNKNOWN | MinInclusive |
| `1` | YES | Pass |
| `24` | YES | Pass |
| `"24"` | INCONSISTENT | Datatype, MinInclusive, MaxInclusive |
| Missing | UNKNOWN | MinCount |

In Turtle, `24` is an integer and `"24"` is a string. The full model gives `durationHours` an integer range, so the string causes a conflict. The course version of pySHACL also reports both boundary comparisons because the string cannot be compared to the integers in this way. Check the import type before checking the number. One faulty input can explain all three reports.

</details>

**Try a delivery workflow.** The express service accepts promised durations of 1 through 24 whole hours. A completed delivery has `promised_minutes = 1500` and `actual_minutes = 60`. May the agent use the second number to claim an express fee based on one hour? What if the promise changes to 1,440 minutes?

<details>
<summary>Check the field, unit and approval decision</summary>

Separate the fields before converting the units. The promise of 1,500 minutes is 25 hours. The actual duration of 60 minutes is one hour. Only the promise counts here. A promise of 1,440 minutes is exactly 24 hours and meets the time condition. If the minutes do not divide evenly by 60, check the policy for fractional hours. Passing the duration check still leaves approval to the authorized process.

</details>

[OWL data property axioms](https://www.w3.org/TR/owl2-direct-semantics/#Data_Property_Expression_Axioms) · [SHACL counts](https://www.w3.org/TR/shacl/#core-components-count) · [SHACL bounds](https://www.w3.org/TR/shacl/#core-components-range)

<a name="p-8-1"></a>

## Document the entity, the axiom, or the whole ontology

An entity annotation may carry a label, synonym, or definition for a reader. An axiom annotation can record the source or rationale for one modeling decision. An ontology annotation describes the whole ontology, for example its title, maintainer, or version description.

In the [sample](../../../examples/owl2/library.ttl), an `owl:Axiom` node points to the source, property, and target of the subclass statement and carries a `sourceNote`. The actual subclass triple stays in the graph. Under Direct Semantics, removing the note does not change class membership. To make a policy affect reasoning, express its logical content as an axiom where appropriate.

<a name="p-8-3"></a>

## Keep declarations, identifiers, and imports separate

- An **entity declaration** specifies the role of an IRI, such as class, named individual, object property, data property, annotation property, or datatype. A declaration of a class supplies no member. Clear declarations also give editors and parsers the intended category.
- An **ontology IRI** identifies an ontology. A **version IRI** identifies one version. Renaming a file need not change either. In the sample, `owl:versionInfo "1.0"` is a label for readers, and `owl:versionIRI` identifies the version.
- A **prefix** abbreviates an IRI. Referencing an external name or adding its prefix does not load that organization's axioms.
- **`owl:imports`** brings axioms from another ontology and its transitive imports into scope. To reproduce results, pin the dependency version and use a local catalog to map its version IRI to a controlled file. Check what is loaded before reasoning.
- **Compatibility metadata** such as `owl:priorVersion`, `owl:backwardCompatibleWith`, and `owl:incompatibleWith` records maintainer claims about versions. Confirm the actual behavior with regression questions, queries, and validation.

**Exercise.** A maintainer removes the disjointness of Tool and Site and marks the release backward-compatible. What test would you run?

<details>
<summary>Show a hint</summary>

Try putting one individual in both formerly disjoint classes in each version.

</details>

<details>
<summary>Check your reasoning</summary>

The old release is inconsistent if an individual is asserted to belong to both classes. The new release may accept it. Run the counterexample on both and inspect whether downstream queries or validation relied on that disjointness.

</details>

<a name="p-8-2"></a>

### Does renaming a file change the dependency?

Two teams may abbreviate the same IRI with `tools:` and `lib:`. Both still refer to the same name. Conversely, with an unchanged file name and prefix, a new import version could introduce a disjointness axiom. Record the ontology IRI, version IRI and the file actually loaded. Compare versions using the overlap test above.

[Primer §7](https://www.w3.org/TR/owl2-primer/#Advanced_Use_of_Datatypes) · [Primer §8.1](https://www.w3.org/TR/owl2-primer/#Annotating_Axioms_and_Entities) · [Primer §8.2](https://www.w3.org/TR/owl2-primer/#Ontology_Management) · [Primer §8.3](https://www.w3.org/TR/owl2-primer/#Entity_Declarations) · [OWL 2 Structural Specification](https://www.w3.org/TR/owl2-syntax/)

---

[← Previous · 9. Design property chains and identity rules](09-property-rules.md) · [Next · 10.2. Reuse a model for observations →](10b-observations.md)
