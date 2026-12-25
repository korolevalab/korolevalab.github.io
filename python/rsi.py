"""Numbers for the post on RSI: Luft's exam of the three RSI setups, and a search through 168 versions of the signal.

    cd <checkout of luft> && uv run python <this repo>/python/rsi.py

Trades, costs and halves are those of Luft's exam (luft/evidence.py): a stop of two ATR, a target of the same distance, 16 candles at most.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
sys.path[:0] = [".", "research"]
from exam import load_fields  # noqa: E402
from luft.indicators import Context, mean  # noqa: E402
from luft.setups import TURN, get, over, sides, under  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "src" / "generated" / "rsi.json"
NAMES = {"BTC": "Bitcoin perpetual", "ETH": "Ether perpetual", "SOL": "Solana perpetual", "ES": "E-mini S&P 500", "NQ": "E-mini Nasdaq 100", "CL": "Crude oil", "GC": "Gold", "ZN": "10-year Treasury note"}
# Periods, levels, buying on the way back or on the way in, with or without the 200-candle average as a filter.
GRID = [(n, level, way, trend) for n in (2, 3, 5, 7, 9, 14, 21) for level in (10, 15, 20, 25, 30, 35) for way in ("back", "in") for trend in (False, True)]
LEAST, SHIFTS = 30, 400
F, S = {}, {}


def signal(f, n, level, way, trend):
    r = get("rsi", f.c, Context(f.symbol, f.tf), n=n)[0]
    a, b = (over(r, level), under(r, 100 - level)) if way == "back" else (under(r, level), over(r, 100 - level))
    if trend:
        m = mean(f.c.c, 200)
        with np.errstate(invalid="ignore"):
            a, b = a & (f.c.c > m), b & (f.c.c < m)
    return sides(a, b)


def start():
    F.update({k: f for (k, _), f in load_fields(("5m",)).items()})
    S.update({(k, g): signal(F[k], *g) for k in F for g in GRID})


def search(keys, shift=None):
    """The average trade of every version in the older and the newer half. `shift` moves the signals to another time of the same half."""
    out = []
    for g in GRID:
        got = []
        for k in keys:
            s = S[k, g]
            if shift:
                h = len(s) // 2
                s = np.r_[np.roll(s[:h], shift[0]), np.roll(s[h:], shift[1])]
            got.append(F[k].trades(s, TURN))
        r, part = (np.concatenate([t[x] for t in got]) for x in ("r", "part"))
        a, b = r[part == 0], r[part == 1]
        if min(len(a), len(b)) >= LEAST:
            out.append((g, len(a), float(a.mean()), len(b), float(b.mean())))
    return sorted(out, key=lambda x: -x[2])


def best_of_both(shift=None):
    return max(min(x[2], x[4]) for x in search(("ES", "NQ"), shift))


def market(k, g=(14, 30, "back", False)):
    t = F[k].trades(S[k, g], TURN)
    w = t["part"] >= 0
    f = F[k]
    return {"name": NAMES[k], "n": int(w.sum()), "win": round(100 * float((t["r"][w] > 0).mean())), "gross": round(float(t["gross"][w].mean()), 3), "net": round(float(t["r"][w].mean()), 3),
            "cost": round(100 * float(np.nanmedian(2 * f.costs.fill(f.c.c) / (2 * f.atr)))), "days": round((f.c.t[-1] - f.c.t[0]) / 86400)}


def next_hour(k, bars=12):
    f = F[k]
    c, t, s, move = f.c.c, f.c.t, S[k, (14, 30, "back", False)], np.full(len(f.c), np.nan)
    move[:-bars] = np.where(t[bars:] - t[:-bars] == bars * 300, c[bars:] / c[:-bars] - 1, np.nan)
    up = lambda w: [int((w & ~np.isnan(move)).sum()), round(100 * float((move[w & ~np.isnan(move)] > 0).mean()))]
    return {"name": NAMES[k], "after30": up(s > 0), "after70": up(s < 0), "any": up(np.ones(len(c), bool))}


if __name__ == "__main__":
    start()
    exam = json.loads(Path("luft/exam.json").read_text())
    row = {(r["setup"], r["tf"], r["market"]): r for r in exam["rows"]}
    both = lambda r: (r["old"]["n"] + r["new"]["n"], round((r["old"]["n"] * r["old"]["mean"] + r["new"]["n"] * r["new"]["mean"]) / (r["old"]["n"] + r["new"]["n"]), 3))
    setups = {s: {tf: {"n": both(row[s, tf, "ALL"])[0], "net": both(row[s, tf, "ALL"])[1], "newer": round(row[s, tf, "ALL"]["gross"], 3)} for tf in ("5m", "15m", "1h", "4h", "1d")} for s in ("rsi", "rsi2", "divergence")}
    markets = [market(k) for k in F]
    for k, m in zip(F, markets):  # the same trades as in the exam
        assert (m["n"], m["net"]) == both(row["rsi", "5m", k]), (k, m, both(row["rsi", "5m", k]))
    versions = {}
    for name, keys in (("all", tuple(F)), ("index", ("ES", "NQ"))):
        x = search(keys)
        versions[name] = {"tried": len(x), "older_up": sum(v[2] > 0 for v in x), "both_up": sum(v[2] > 0 and v[4] > 0 for v in x),
                          "top_older": round(float(np.mean([v[2] for v in x[:10]])), 2), "top_newer": round(float(np.mean([v[4] for v in x[:10]])), 2)}
        if name == "index":
            g, na, a, nb, b = max(x, key=lambda v: min(v[2], v[4]))
            versions["held"] = {"period": g[0], "level": g[1], "way": g[2], "trend": g[3], "n": na + nb, "older": round(a, 2), "newer": round(b, 2)}
    real = best_of_both()
    rng = np.random.default_rng(7)
    shifts = [tuple(int(v) for v in rng.integers(250, 5400, 2)) for _ in range(SHIFTS)]
    with ProcessPoolExecutor(6, initializer=start) as ex:
        luck = np.array(list(ex.map(best_of_both, shifts, chunksize=10)))
    versions["luck"] = {"runs": SHIFTS, "as_good": round(100 * float((luck >= real).mean()))}
    d = row["rsi2", "1d", "ES"]
    daily = {"n": both(d)[0], "older": round(d["old"]["mean"], 2), "newer": round(d["new"]["mean"], 2), "p": round(100 * d["new"]["p"], 1), "needed": round(100 * d["line"], 1), "from": str(np.datetime64(int(d["from"]), "s"))[:4]}
    data = {"setups": setups, "total": sum(setups[s]["5m"]["n"] for s in setups), "markets": markets, "versions": versions, "next": [next_hour(k) for k in ("ES", "NQ", "BTC")], "daily": daily,
            "to": str(np.datetime64(int(F["ES"].c.t[-1]), "s"))[:10]}
    OUT.write_text(json.dumps(data, indent=1) + "\n")
    print(json.dumps(data))
