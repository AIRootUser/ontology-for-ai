"""Offline what-if exercise. Keep one order and stock snapshot fixed across projects."""
import argparse
from datetime import datetime
from pathlib import Path

from rdflib import Literal, RDF

from pipeline import (CLOCK, F, HERE, Stop, decide, expand, ingest, inspect_lots,
                      inspect_order, iri, local, read_model, validate_raw)


def one(graph, version, field):
    values = list(graph.objects(version, field))
    if len(values) != 1:
        raise Stop(f"CONTRACT_FIELD {local(version)} {field}")
    return values[0]


def applicable(terms, customer, project, instant):
    """Return version identities. Equal flags on different versions stay distinct."""
    matches = []
    for version in terms.subjects(RDF.type, F.ContractVersion):
        if one(terms, version, F.forCustomer) != customer:
            continue
        if one(terms, version, F.project) != Literal(project):
            continue
        start = one(terms, version, F.validFrom).toPython()
        end = one(terms, version, F.validUntil).toPython()
        if not all(isinstance(t, datetime) and t.tzinfo for t in (start, end, instant)) or start >= end:
            raise Stop("CONTRACT_TIME " + local(version))
        if start <= instant < end:
            matches.append(version)
    return sorted(matches)


def evaluate(terms, customer, project, instant, requested, lots):
    matches = applicable(terms, customer, project, instant)
    if len(matches) != 1:
        return matches, None
    version = matches[0]
    flag = one(terms, version, F.partialAllowed)
    if not isinstance(flag, Literal) or flag.ill_typed or not isinstance(flag.toPython(), bool):
        raise Stop("CONTRACT_POLICY " + local(version))
    return matches, decide({"requested": requested, "partial_allowed": flag.toPython()}, lots)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lang", choices=("zh", "en"), default="zh")
    parser.add_argument("--terms", type=Path, default=HERE / "contracts.ttl",
                        help="local Turtle file of synthetic contract versions")
    args = parser.parse_args()
    zh = args.lang == "zh"
    manifest, raw = ingest()
    validate_raw(raw)
    order = inspect_order(raw, "SO-1042/10")
    customer = raw.value(iri("line", *order["line"].split("/")), F.forCustomer)
    lots = inspect_lots(expand(raw), order)
    # The alternative contract graph supplies the policy. Never fall back to the CRM flag.
    terms = read_model(args.terms)
    instant = datetime.fromisoformat(CLOCK)
    print(order["line"], local(customer), order["warehouse"], order["spec"],
          "需求" if zh else "requested", order["requested"])
    print(manifest["batch"], "@", manifest["as_of"], "|", "决策时间" if zh else "decision time", CLOCK)
    print("项目 | 生效版本 | 结果 | 建议件数" if zh else "Project | Active versions | Outcome | Proposed units")
    for project in ("A", "B", "C", "D"):
        versions, decision = evaluate(terms, customer, project, instant, order["requested"], lots)
        names = ", ".join(local(v) for v in versions) or "—"
        if decision is None:
            outcome = "NO_CONTRACT" if not versions else "AMBIGUOUS_CONTRACT"
            print(project, names, outcome, "未计算" if zh else "not calculated", sep=" | ")
        else:
            print(project, names, decision["outcome"], decision["proposed"], sep=" | ")


if __name__ == "__main__":
    try:
        main()
    except (Stop, OSError) as exc:
        raise SystemExit(f"STOP {exc}") from None
