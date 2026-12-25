"""Turns Luft's exam into the table of /luft/tested-setups/. Run it again when the exam was repeated.

    python python/setups.py ../../luft
"""
import json
import re
import sys
from pathlib import Path

luft = Path(sys.argv[1]) / "luft"
exam = json.loads((luft / "exam.json").read_text())
found = re.findall(r'@setup\("(\w+)", "([^"]+)", "(\w+)", "([^"]+)"', (luft / "setups.py").read_text())
TFS = ["5m", "15m", "1h", "4h", "1d"]
rows = {(r["setup"], r["tf"]): r for r in exam["rows"] if r["market"] == "ALL"}
# A setup that exists on two markets only has no row for all of them together.
single = [r for r in exam["rows"] if r["setup"] not in {k for k, _ in rows}]

setups = []
for key, name, kind, buys in found:
    cells = {}
    for tf in TFS:
        r = rows.get((key, tf))
        if r and r["status"] != "few" and r["new"]["mean"] is not None:
            cells[tf] = {"n": r["new"]["n"], "r": r["new"]["mean"], "older": r["old"]["mean"], "faded": r["status"] == "faded"}
    for tf in {r["tf"] for r in single if r["setup"] == key}:
        rs = [r["new"] | {"o": r["old"]["mean"]} for r in single if r["setup"] == key and r["tf"] == tf]
        n = sum(x["n"] for x in rs)
        cells[tf] = {"n": n, "r": round(sum(x["n"] * x["mean"] for x in rs) / n, 4), "older": round(sum(x["n"] * x["o"] for x in rs) / n, 4), "faded": False}
    setups.append({"key": key, "name": name, "kind": kind, "buys": buys, "cells": cells})

def share(tf, field):
    """The average trade of the newer half over all setups of one timeframe, each trade counted once."""
    rs = [r for r in [*rows.values(), *single] if r["tf"] == tf and r["new"]["n"]]
    n = sum(r["new"]["n"] for r in rs)
    return n, round(sum(r["new"]["n"] * (r["new"]["mean"] if field == "net" else r["new"].get("gross", r["gross"])) for r in rs) / n, 3)

out = {
    "tests": len(exam["rows"]), "candidates": sum(r["status"] == "faded" for r in exam["rows"]), "passed": sum(r["status"] == "passed" for r in exam["rows"]),
    "noise": exam["noise"]["noise"]["any_passed"][0], "shuffled": exam["noise"]["shuffled"]["any_passed"][0],
    "sums": {tf: dict(zip(("n", "net", "gross"), (*share(tf, "net"), share(tf, "gross")[1]))) for tf in TFS},
    "setups": setups,
}
Path("src/data/setups.json").write_text(json.dumps(out, indent=1) + "\n")
print({k: v for k, v in out.items() if k != "setups"}, len(setups), [s["name"] for s in setups if not s["cells"]])
