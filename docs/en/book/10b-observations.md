# 10.2. Reuse a model for observations

[简体中文](../../zh-CN/book/10b-observations.md) · [Learning path](../../../README.md) · [Glossary](reference.md) · [Source guide](field-guide.md)

A technician measures the battery in T101 twice. The log shows 18.2 V, then 17900 mV. Did the voltage go up? Before doing arithmetic, ask whether the technician swapped batteries between readings.

Attach two voltage values and two times directly to the drill. Now swap the times. Both histories produce exactly the same triples. No query can recover a pairing that was never recorded. This is the same problem we saw in Chapter 5 when we removed the loan record.

## Read a working model for its reusable parts

Open the [W3C phone barometer example](https://github.com/w3c/sdw/blob/7bd73ac1f7e19a252db2f68a6c0d6f96c0094687/ssn/integrated/examples/iphone_barometer-sosa.ttl#L20-L53). Find a phone, a sensor, the atmosphere and two observations. The phone hosts the sensor. The sensor makes observations about a property of the atmosphere. Starting at each observation keeps its time and result together.

| Question | SOSA term | Workshop example |
| --- | --- | --- |
| Which measurement happened? | `sosa:Observation` | r1 or r2 |
| Whose property was measured? | `sosa:hasFeatureOfInterest` | battery9 |
| Which property? | `sosa:observedProperty` | terminalVoltage |
| What took the reading? | `sosa:madeBySensor` | meter |
| What value came out? | `sosa:hasSimpleResult` | 18.2 or 17900 |
| When was the result ready? | `sosa:resultTime` | 09:00 or 10:00 UTC |

```mermaid
flowchart LR
    t["Drill T101"] -->|contains| b["Battery 9"]
    r1["Observation r1"] -->|feature| b
    r2["Observation r2"] -->|feature| b
    r1 -->|sensor| m["Meter"]
    r2 -->|sensor| m
    r1 --> x["09:00 · 18.2 V"]
    r2 --> y["10:00 · 17900 mV"]
```

The [local graph](../../../examples/fieldwork/readings.ttl) uses standard SOSA terms and two local properties, `:hasBattery` and `:unit`. Prefix spellings can change as long as they expand to the intended IRIs. Referencing terms here requires no network download. If your answers rely on upstream axioms, record which modules and versions you actually load.

## Trace one reading through the computation

The [query](../../../examples/fieldwork/volts.rq) follows the link from T101 to battery9 and selects observations of that battery's terminal voltage. A two-row lookup supplies conversion factors. In this exercise each observation has one number and one unit.

~~~sparql
VALUES (?unit ?factor) { (:volt 1.0) (:millivolt 0.001) }
BIND (?value * ?factor AS ?volts)
~~~

The first reading stays at 18.2 V. The second becomes 17.9 V after multiplication by 0.001. In result-time order the second reading is 0.3 V lower. These measurements alone cannot tell us why. Sorting the raw numbers would put 17900 above 18.2 even if both literals are valid decimals.

Follow the [setup instructions](../../../README.md#try-the-lab) and run this command from the repository root.

~~~sh
python examples/fieldwork/check.py
~~~

This checks the bundled examples, including changes to the value, unit and battery. Expect every line to start with `PASS`. Now trace the results in your own files.

## Can the agent report a voltage drop?

**Predict first.** An importer keeps `17900` and `:millivolt` on r2, then writes the report's `17.9` and `:volt` back to r2 as well. Both representations are correct. Can you still tell which number goes with which unit from the graph? Would you let the agent report a difference?

### Inspect the source before reading the report

Prepare a working copy. `init` preserves existing files. If you tried this lesson before, back up your changes and copy the latest `readings.ttl` and `volts.rq` from `examples/fieldwork/` into `study/`. Edit only the study copies.

~~~sh
python examples/practice.py init
~~~

Save this query as `study/units.rq`. Start with each observation ID and look for a value and a unit independently. `OPTIONAL` keeps the row when a field is missing. The empty cell shows `—`. This query includes observations of other batteries too.

~~~sparql
PREFIX : <https://example.org/workshop#>
PREFIX sosa: <http://www.w3.org/ns/sosa/>
SELECT ?reading ?value ?unit WHERE {
  ?reading a sosa:Observation .
  OPTIONAL { ?reading sosa:hasSimpleResult ?value }
  OPTIONAL { ?reading :unit ?unit }
}
ORDER BY ?reading ?value ?unit
~~~

Run both commands in order after each edit. The first lists combinations that match the graph. The second produces the voltage report for T101. With the original file, expect two rows in each result. Look for `#r1` and `#r2` at the ends of the full identifiers. The report shows `18.20` and `17.900`, a difference of 0.3 V.

~~~sh
python examples/practice.py query study/readings.ttl study/units.rq
python examples/practice.py query study/readings.ttl study/volts.rq
~~~

### Reproduce a faulty import

**Append** this line to `study/readings.ttl`, keeping the original facts about r2. Run both commands again. Focus on r2. Which edge connects `17.9` specifically to `:volt`?

~~~turtle
:r2 :unit :volt ; sosa:hasSimpleResult "17.9"^^xsd:decimal .
~~~

<details>
<summary>Why does the first query return five rows and the second only one?</summary>

That edge is missing. The semicolon reuses the subject `:r2`. Writing both facts on one line still adds two independent triples. Each number matches each unit. Try converting the four combinations for r2 from the first query by hand.

| Value on r2 | Matching unit | Volts if converted blindly |
| --- | --- | --- |
| 17900 | `:millivolt` | 17.9 |
| 17900 | `:volt` | 17900 |
| 17.9 | `:millivolt` | 0.0179 |
| 17.9 | `:volt` | 17.9 |

Add r1 and you have five rows. Even if you collapse the two occurrences of 17.9, the two incorrect combinations survive. Choosing the first row has no evidential basis either.

Open [volts.rq](../../../examples/fieldwork/volts.rq) and find the inner `SELECT`. `GROUP BY ?reading` groups matches by observation. The two `COUNT(DISTINCT …)` expressions count distinct raw values and unit identifiers separately. Here both counts are 2. `HAVING` keeps only IDs with exactly one of each. If either field is missing, there is no complete match in the first place. The outer query then checks the value with `isNumeric` and looks up the unit with `VALUES`. Only r1 reaches the report.

The agent could say “At 09:00 the reading was 18.2 V. At 10:00 r2 has two values and two units with no reliable pairing. I need the meter log before I can calculate a change.” With only the report, even the reason for exclusion is unknown.

</details>

### Remove the appended line and change one thing at a time

Start each row from the original file. Predict, then run both commands. Count only r2 here. The report always retains r1. To remove a property, delete its whole line.

| Change to r2 | Evidence for r2 in the first query | Does r2 reach the report? |
| --- | --- | --- |
| Replace `:millivolt` with `:mV` | One row with an unregistered unit | No |
| Keep the original unit and append `:r2 :unit :mV .` | Two rows with two unit identifiers | No |
| Append `:r2 :unit :millivolt .` | One row, the same triple written twice | Yes, 17.9 V |
| Append only `:r2 sosa:hasSimpleResult "17.9"^^xsd:decimal .` | Two rows with two values and one unit | No |
| Remove `:unit :millivolt ;` | One row with `—` for the unit | No |
| Replace `"17900"^^xsd:decimal` with `"17900"` | One row, still displayed as 17900, now a string in the file | No |

The second row is easy to miss. Looking up units first would silently drop `:mV` and leave a plausible 17.9 V. Counting in a separate subquery lets us see both identifiers before filtering. An abbreviation alone cannot confirm the source system's meaning.

**Repair and retry.** The [source record](../../../examples/fieldwork/readings.ttl) confirms one measurement for r2. Keep 17900 millivolts and let the query compute volts. Restore the file and check that both rows return. If the source really recorded two measurements, give each its own observation ID, time, value and unit. This exercise assumes one feature and one result time per observation. The query does not check those two counts.

**Transfer exercise.** A refrigerator sensor records `4 °C`. Its display shows `39.2 °F` for the same sample. The importer attaches both numbers and both units to one ID. Can an agent issue an “above 8 °C” alert from that graph?

<details>
<summary>Check the evidence for the alert</summary>

Flag the pairing problem for review. Pairing 39.2 with Celsius would trigger a false alarm. If the source confirms that Fahrenheit is for display, keep the original 4 °C and convert on demand. This sample is below the limit. One sample cannot establish compliance for the whole day.

</details>

See [SPARQL subqueries](https://www.w3.org/TR/sparql11-query/#subqueries) and [aggregates](https://www.w3.org/TR/sparql11-query/#aggregates).

## Where do the assumptions break?

- **Time.** The meter samples at 09:00, computes a result at 09:05 and uploads at 09:20. Use 09:05 as the result time. Link the instant or interval the measurement describes through `sosa:phenomenonTime`. Record ingestion separately.
- **Replacement.** This example assumes a fixed installation. With replaceable batteries, record installation events and validity periods. Joining last month's measurements to today's parts list can hide valid history.
- **Exchange.** A local unit field works under the one-value agreement. To describe uncertainty, units and calibration together, consider linking to a result resource with `sosa:hasResult` and choosing an appropriate quantity vocabulary.

**Transfer exercise.** Two probes trade shelves in a refrigerator at noon. How would you compare the top shelf in the morning and afternoon?

<details>
<summary>Sketch the links before opening the answer</summary>

Identify each shelf separately. Link each observation to the relevant area, temperature property, time and probe. Filter by the top shelf to follow that location across the swap. Grouping by probe gives the history of the instrument. If only probe IDs were recorded, you need a time-indexed installation log to reconstruct the locations.

</details>

See the SOSA definitions of [observation](https://www.w3.org/TR/vocab-ssn/#SOSAObservation), [phenomenon time](https://www.w3.org/TR/vocab-ssn/#SOSAphenomenonTime) and [result time](https://www.w3.org/TR/vocab-ssn/#SOSAresultTime).

---

[← Previous · 10. Datatypes, annotations, and ontology versions](10-datatypes-metadata.md) · [Next · 11. Choose semantics, profiles, and tools →](11-semantics-tools.md)
