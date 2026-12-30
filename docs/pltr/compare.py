"""Compare independent and shared stock plans. All balances are disposable."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "examples" / "fulfillment"))

from agent import allocate
from pipeline import decide, expand, ingest, inspect_lots, inspect_order, validate_raw

LARGE = "SO-1042/10"
SMALL = "SO-1044/10"


def plan(graph, lines, *, shared):
    """Both lines use East F7. Only a shared plan carries proposed units forward."""
    used = {}
    proposals = {}
    for line in lines:
        order = inspect_order(graph, line)
        lots = inspect_lots(graph, order)
        if shared:
            for row in lots:
                row["free"] -= used.get(row["lot"], 0)
        decision = decide(order, lots)
        items = allocate(lots, decision["proposed"])
        for item in items:
            key = item["lot"]
            used[key] = used.get(key, 0) + item["units"]
        proposals[line] = decision["proposed"]
    return proposals, used


def main():
    _, raw = ingest()
    validate_raw(raw)
    graph = expand(raw)
    lots = inspect_lots(graph, inspect_order(graph, LARGE))
    supply = {row["lot"]: row["free"] for row in lots if row["eligible"]}
    print("plan            SO-1042/10  SO-1044/10  total  overbooked")
    for label, lines, shared, expected in [
        ("independent", (LARGE, SMALL), False, (6, 3, 3)),
        ("large-first", (LARGE, SMALL), True, (6, 0, 0)),
        ("small-first", (SMALL, LARGE), True, (3, 3, 0)),
    ]:
        proposals, used = plan(graph, lines, shared=shared)
        excess = sum(max(0, units - supply[lot]) for lot, units in used.items())
        big, small = proposals[LARGE], proposals[SMALL]
        print(f"{label:14} {big:11} {small:11} {big + small:6} {excess:11}")
        if (big, small, excess) != expected:
            raise SystemExit(f"Check {label} against the original lab data. Expected {expected}.")


if __name__ == "__main__":
    main()
