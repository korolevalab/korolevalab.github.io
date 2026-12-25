"""Data for the demo on /luft/: how often a fixed stop was reached at each half hour, and real hours to place a stop in.

    cd <checkout of luft> && uv run python <this repo>/python/luft_demo.py

The Bitcoin hours are drawn at random. The forecast is Luft's own model, fitted on the bars before the first of them.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, ".")
from luft.forecast import GRID, Bars, RangeModel, ahead, frame, slots  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "src" / "data" / "luft-demo.json"


def load(name):
    z = np.load(Path("data/bars") / name)
    return Bars(z["t"].astype(np.int64), z["o"], z["h"], z["l"], z["c"])


def by_half_hour(points=10, bars=3):
    """Share of trades entered at the close of a five-minute bar whose stop was reached within 15 minutes, both directions."""
    b = load("yahoo-ESF-60d.npz")
    day, slot = slots(b.t + 300)
    down, up = ahead(b, bars)
    work = ((day + 3) % 7 < 5) & ~np.isnan(down)
    rows = []
    for s in range(48):
        w = work & (slot // 6 == s)
        if w.sum() >= 150:
            hit = np.r_[(down * b.c)[w] >= points, (up * b.c)[w] >= points]
            rows.append([f"{s // 2}:{30 * (s % 2):02d}", int(w.sum()), round(100 * float(hit.mean()))])
    return {"points": points, "minutes": 5 * bars, "days": len(set(day[work])), "from": str(np.datetime64(int(b.t[0]), "s"))[:10], "to": str(np.datetime64(int(b.t[-1]), "s"))[:10], "rows": rows}


def hours(count=12, before=42, after=12, seed=2027):
    b = load("binance-BTCUSDT-60d.npz")
    fr = frame(b, 0.1, weekend=True)
    cut = int(len(b) * .6)
    model = RangeModel(0.1, True).fit(fr, slice(0, cut))
    scale = model.scale(fr.x[60], 60)
    free = np.arange(cut + before + after, len(b) - after - 1)
    free = free[~np.isnan(scale[free]) & ~np.isnan(fr.down[60][free])]
    chosen = []
    for i in np.random.default_rng(seed).permutation(free):
        if all(abs(i - j) > 144 for j in chosen):
            chosen.append(int(i))
        if len(chosen) == count:
            break
    low, high = fr.down[60][free], fr.up[60][free]
    check = {str(q): round(float(np.r_[low >= model.distance(q, scale[free], 60), high >= model.distance(q, scale[free], 60)].mean()), 3) for q in (.1, .25, .5)}
    keep = [0, *range(20, len(GRID), 4)]
    return {
        "from": str(np.datetime64(int(b.t[cut]), "s"))[:10], "to": str(np.datetime64(int(b.t[-1]), "s"))[:10], "asked_and_reached": check,
        "curve": [[round(float(GRID[k]), 3), round(float(model.survival[60][k]), 4)] for k in keep],
        "hours": [{"at": int(b.t[i] + 300), "move": round(float(scale[i] * b.c[i]), 1),
                   "bars": [[round(float(x[j]), 1) for x in (b.o, b.h, b.l, b.c)] for j in range(i - before + 1, i + after + 1)]} for i in chosen],
        "before": before, "fee": 0.0005,
    }


data = {"es": by_half_hour(), "btc": hours()}
OUT.write_text(json.dumps(data, separators=(",", ":")))
print(OUT.stat().st_size, "bytes;", data["es"]["days"], "days;", data["btc"]["asked_and_reached"])
print(data["es"]["from"], data["es"]["to"], [(r[0], r[2]) for r in data["es"]["rows"]])
print(data["btc"]["from"], data["btc"]["to"], [h["move"] for h in data["btc"]["hours"]])
