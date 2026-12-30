"""Check the two transfer exercises locally. No vocabulary downloads or inference."""
from decimal import Decimal
from pathlib import Path

from rdflib import Graph, Literal, Namespace, SKOS, SOSA

HERE = Path(__file__).resolve().parent
W = Namespace("https://example.org/workshop#")


def run(graph, name):
    return list(graph.query((HERE / name).read_text(encoding="utf-8")))


def check(condition, message):
    if not condition:
        raise AssertionError(message)
    print("PASS", message)


graph = Graph().parse(HERE / "catalog.ttl")
zh = Literal("电钻", lang="zh")
check(run(graph, "catalog.rq") == [(W.T101, zh), (W.T103, zh)], "two items, one Chinese label each")
check((W.drills, SKOS.broader, W.equipment) not in graph, "no direct edge to equipment")
check((W.drills, SKOS.closeMatch, W.drivers) not in graph, "no explicit end-to-end match")
graph.remove((W.powerTools, SKOS.broader, W.equipment))
check(not run(graph, "catalog.rq"), "removing the middle link removes both results")

expected = [(W.r1, Decimal("18.2")), (W.r2, Decimal("17.9"))]
mv = W.millivolt
raw = Literal(Decimal("17900"))
converted = Literal(Decimal("17.9"))


def volts(units=None, values=None, battery=None):
    graph = Graph().parse(HERE / "readings.ttl")
    for prop, terms in ((W.unit, units), (SOSA.hasSimpleResult, values)):
        if terms is not None:
            graph.remove((W.r2, prop, None))
            for term in terms:
                graph.add((W.r2, prop, term))
    if battery is not None:
        graph.set((W.r2, SOSA.hasFeatureOfInterest, battery))
    return [(row.reading, row.volts.toPython()) for row in run(graph, "volts.rq")]


check(volts() == expected, "18.2 V then 17.9 V")
check(volts(units=[mv, mv]) == expected, "repeating an identical triple changes nothing")
check(volts(units=[]) == expected[:1], "a missing unit cannot default to volts")
check(volts(values=[]) == expected[:1], "a missing value cannot default to zero")
check(volts(values=[Literal("17900")]) == expected[:1], "a string cannot supply a numeric result")
check(volts(units=[W.unknown]) == expected[:1], "unsupported unit excluded")
check(volts(units=[mv, W.unknown]) == expected[:1], "a known unit cannot hide an unknown one")
check(volts(units=[mv, W.volt]) == expected[:1], "two supported units cannot share one value")
check(volts(values=[raw, converted]) == expected[:1], "two values cannot share one unit")
check(volts(units=[mv, W.volt], values=[raw, converted]) == expected[:1],
      "two values and two units cannot be paired by order")
check(volts(battery=W.battery10) == expected[:1], "a different battery is out of scope")
