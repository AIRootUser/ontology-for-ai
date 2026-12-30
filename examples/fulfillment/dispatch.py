"""Chapter 22. Check one synthetic service window offline. Never book a technician."""
import argparse
from datetime import datetime
from pathlib import Path

from rdflib import Graph, Literal, Namespace

from pipeline import HERE, Stop, expand

D = Namespace("https://example.org/dispatch/")
JOB = D["WO42-10"]
SHIFT = D.Shift7


def label(node):
    return str(node).removeprefix(str(D))


def one(graph, subject, field):
    values = list(graph.objects(subject, field))
    if len(values) != 1:
        raise Stop(f"FIELD {label(subject)} {label(field)}")
    return values[0]


def window(graph, subject):
    start, end = (one(graph, subject, p).toPython() for p in (D.start, D.end))
    if not all(isinstance(t, datetime) and t.tzinfo for t in (start, end)) or start >= end:
        raise Stop("WINDOW " + label(subject))
    return start, end


def revision(graph):
    value = one(graph, SHIFT, D.revision).toPython()
    if type(value) is not int or value < 1:
        raise Stop("REVISION")
    return value


def evaluate(graph):
    if one(graph, SHIFT, D.complete).toPython() is not True:
        raise Stop("INCOMPLETE_ROSTER")
    start, end = window(graph, JOB)
    skill, zone = one(graph, JOB, D.needs), one(graph, JOB, D.zone)
    # This export contains bookings for one shift only. Validate the owner
    # before reading from the roster, or a typo can hide a conflicting visit.
    members = set(graph.objects(SHIFT, D.member))
    for owner, visit in sorted(graph.subject_objects(D.booked)):
        if owner not in members:
            raise Stop(f"UNKNOWN_BOOKING_OWNER {label(owner)} {label(visit)}")
    rows = []
    for person in sorted(members):
        relevant = []
        valid = []
        for cert in sorted(graph.objects(person, D.holds)):
            if one(graph, cert, D.covers) == skill:
                relevant.append(cert)
                first, last = window(graph, cert)
                if first <= start and end <= last:
                    valid.append(cert)
        # Check the inferred hint against its evidence. A broken chain needs repair.
        if bool(relevant) != ((person, D.skillHint, skill) in graph):
            raise Stop("SKILL_CHAIN " + label(person))
        reasons = []
        if not valid:
            reasons.append("SHORT_VALIDITY" if relevant else "NO_SKILL")
        if one(graph, person, D.serves) != zone:
            reasons.append("WRONG_ZONE")
        for visit in sorted(graph.objects(person, D.booked)):
            first, last = window(graph, visit)
            if first < end and start < last:
                reasons.append("BUSY " + label(visit))
        evidence = ", ".join(map(label, valid or relevant)) or "-"
        rows.append((person, evidence, ", ".join(reasons) or "CANDIDATE"))
    return rows


def plan(graph):
    version = revision(graph)
    rows = evaluate(graph)
    candidates = [person for person, _, status in rows if status == "CANDIDATE"]
    # No ranking policy in this exercise. Only one candidate can produce a draft.
    draft = (candidates[0], version) if len(candidates) == 1 else None
    return rows, draft


def add_competing_visit(graph, person):
    # The scheduling service records another job covering the requested window.
    graph.add((person, D.booked, D.NewVisit))
    for field in (D.start, D.end):
        graph.add((D.NewVisit, field, one(graph, JOB, field)))
    graph.set((SHIFT, D.revision, Literal(revision(graph) + 1)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=HERE / "dispatch.ttl")
    parser.add_argument("--lang", choices=("zh", "en"), default="zh")
    parser.add_argument("--race", action="store_true", help="simulate another booking before approval")
    args = parser.parse_args()
    graph = expand(Graph(), args.data)
    rows, draft = plan(graph)
    print("技师 | 相关证书 | 判断" if args.lang == "zh" else "Technician | Relevant certificate | Result")
    for person, evidence, status in rows:
        print(label(person), evidence, status, sep=" | ")
    if not draft:
        print("REVIEW | 无唯一候选，不派工" if args.lang == "zh" else "REVIEW | No unique candidate, no dispatch")
        return
    person, version = draft
    print(f"DRAFT {label(person)} | {label(SHIFT)} v{version} |", "待审批" if args.lang == "zh" else "pending approval")
    if args.race:
        add_competing_visit(graph, person)
        current = revision(graph)
        if current != version:
            print(f"STALE_DRAFT | v{version} → v{current}")
            for worker, _, status in evaluate(graph):
                if worker == person:
                    print(label(worker), status, sep=" | ")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as exc:
        raise SystemExit(f"STOP {exc}") from None
