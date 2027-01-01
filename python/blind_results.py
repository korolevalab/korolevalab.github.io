"""The third blind day of the course in trading: shares on the day after their companies have reported, and what the options had expected of them.

Who reported when: the archive "earnings" by post-no-preference at DoltHub, licence CC BY-SA 4.0 (REPORTS below, a star means before the opening). Of the shares in NAMES of python/move.py, all those that reported from 3 November to 18 December 2026, and these are left out: the eight companies of python/move.py, because the page about them tells how their days went, and two whose day before the results lies further back than Yahoo's candles of five minutes.
The days: candles of five minutes from Yahoo Finance, kept for 60 days and no longer, so the folder in KEEP can't be filled again after February 2027.
What the options had expected: bid and ask at the end of the evening before, from the archive "options" of the same author and under the same licence, and the sum of python/move.py: two pairs of call and put at the strike nearest to the share price, and the ordinary days taken out. The numbers made from it (percent, low, high in src/generated/blind-results.json) stand under CC BY-SA 4.0 as well.

Left out of the draw: shares under $10, where one cent is a large step, and those for which the archive has no two expiries or gives no sensible sum.
The first day is chosen by a rule: among the shares that opened at least 5 percent away from the close of the evening before, the one that ended nearest to it. The 24 others are drawn by chance with the seed below.
The rules of the day, the plans and the coins are those of python/blind.py.

Run: KEEP=<folder with the downloads, 20 MB> uv run python python/blind_results.py
It writes src/generated/blind-results.json for the page and src/generated/blind-results-text.json for the text.
"""
import json
import math
import random
import time
from datetime import date, datetime, timedelta
from urllib.parse import quote
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

import blind as b

REPORTS = "11-03:ALAB,AMD,AMGN,ANET,SMCI,XYZ 11-04:APP,ARM,COHR,CRCL*,DDOG*,JOBY,MCD*,QCOM,SNAP,UBER* 11-05:ABNB,IONQ,IREN,LITE,NET,SMR,TEAM 11-06:MRNA*,OKLO*,VST* 11-09:ACHR,ASTS,CEG*,HIMS,MARA,RKLB,TTD 11-10:CRWV,RGTI 11-12:AMAT,CSCO,NBIS* 11-17:DIS*,HD*,NVDA 11-18:LOW*,PANW,TGT*,TJX* 11-19:INTU,ROST,WMT* 11-23:HPE 11-24:ADI*,DELL,WDAY 12-01:CRDO,MDB 12-02:SNOW 12-03:PATH 12-08:AZO*,LULU,SNPS 12-09:ADBE 12-10:CIEN* 12-16:LEN 12-17:NKE 12-18:CCL*"
ASKED = {}  # evening: the reports after it
NEW_YORK, SEED, RULE, HOLIDAYS = ZoneInfo("America/New_York"), 7, 10_000, {date(2026, 11, 26), date(2026, 12, 25), date(2027, 1, 1), date(2027, 1, 18)}
FROM, TO = 1793664000, 1798848000


def fetch(name, url):
    kept = b.KEEP / name
    if not kept.exists():
        kept.write_bytes(urlopen(Request(url, headers=b.AGENT), timeout=60).read())
        time.sleep(1)
    return json.loads(kept.read_text())


def candles(s):
    """{day: 78 candles} of the full days of a share."""
    r = fetch(f"c_{s}.json", f"https://query1.finance.yahoo.com/v8/finance/chart/{s}?period1={FROM}&period2={TO}&interval=5m")["chart"]["result"][0]
    q, days = r["indicators"]["quote"][0], {}
    for i, t in enumerate(r["timestamp"]):
        x = datetime.fromtimestamp(t, NEW_YORK)
        c = [q[k][i] for k in ("open", "high", "low", "close")]
        if 570 <= x.hour * 60 + x.minute < 960 and None not in c:
            days.setdefault(x.date(), []).append(c)
    return {d: v for d, v in sorted(days.items()) if len(v) == 78}, sorted(days), r["meta"].get("longName") or s


def sessions(after, expiry):
    """Trading days from the day after the report to the expiry, both included."""
    return sum(1 for k in range((expiry - after).days + 1) if (d := after + timedelta(k)).weekday() < 5 and d not in HOLIDAYS)


def expected(s, before, after, close):
    """The move that two pairs of options leave for the report alone, in percent of the share price, or None."""
    quotes = {}
    for r in options(before):
        if r["act_symbol"] == s:
            quotes.setdefault((date.fromisoformat(r["expiration"]), float(r["strike"])), {})[r["call_put"]] = (float(r["bid"]) + float(r["ask"])) / 2
    full = {k: sum(v.values()) for k, v in quotes.items() if len(v) == 2 and k[0] > after}
    ends = sorted({k[0] for k in full})
    if len(ends) < 2:
        return None
    first, later = (min((k for k in full if k[0] == e), key=lambda k: abs(k[1] - close)) for e in ends[:2])
    a, c, n, m = 100 * full[first] / close, 100 * full[later] / close, sessions(after, first[0]), sessions(after, later[0])
    ordinary = (c * c - a * a) / (m - n)
    left = a * a - (n - 1) * ordinary
    return math.sqrt(left) if ordinary > 0 and left > 0 else None


def options(before):
    """All quotes of one evening for the shares that report next, at strikes within 7 percent of their price. One question an evening, and the archive takes about a minute for it."""
    asked, last = ASKED[before], max(r["date"] for r in ASKED[before]) + timedelta(50)
    near = " or ".join(f"(act_symbol='{r['s']}' and strike between {r['close'] * .93:.2f} and {r['close'] * 1.07:.2f})" for r in asked)
    question = f"select act_symbol,expiration,strike,call_put,bid,ask,vol from option_chain where date='{before}' and act_symbol in ({','.join(repr(r['s']) for r in asked)}) and expiration<='{last}' and ({near}) order by act_symbol,expiration,strike,call_put"
    return fetch(f"o_{before}.json", "https://www.dolthub.com/api/v1alpha1/post-no-preference/options/master?q=" + quote(question)).get("rows") or []


def everyone():
    """All reports of the table whose day and the day before are full, with what the options had expected where that can be worked out."""
    out, lost = [], {"cheap": [], "options": [], "short": []}
    for part in REPORTS.split():
        when, names = part.split(":")
        day = date(2026, int(when[:2]), int(when[3:]))
        for s in names.split(","):
            s, morning = s.rstrip("*"), s.endswith("*")
            full, every, name = candles(s)
            i = every.index(day)
            before, after = (every[i - 1], day) if morning else (day, every[i + 1])
            if before not in full or after not in full:
                lost["short"].append(s)
                continue
            real, close = full[before] + full[after], full[before][-1][3]
            row = {"s": s, "name": name, "before": before, "date": after, "real": real, "close": close, "gap": 100 * (real[78][0] / close - 1), "whole": 100 * (real[-1][3] / close - 1), "day": 100 * (real[-1][3] / real[78][0] - 1)}
            ASKED.setdefault(before, []).append(row)
            out.append(row)
    for r in out:
        r["ahead"] = expected(r["s"], r["before"], r["date"], r["close"])
        if r["close"] < 10 or r["ahead"] is None:
            lost["cheap" if r["close"] < 10 else "options"].append(r["s"])
    return [r for r in out if r["close"] >= 10 and r["ahead"] is not None], lost


def known(d):
    """The line for the page: the move expected, the close of the evening before and the two prices that far from it, scaled like the candles."""
    scale = d["real"][78][0] / 100
    at = lambda m: b.whole(100 * d["close"] * (1 + m / 100) / scale)
    return {"percent": round(d["ahead"], 1), "close": at(0), "low": at(-d["ahead"]), "high": at(d["ahead"])}


def hit(p, away, lo, hi, hold=12):
    """How many of a hundred random trades of an hour, both ways, are stopped at this distance in the candles lo to hi."""
    n = k = 0
    for i in range(lo, hi - hold):
        c, rest = p[i][3], p[i + 1:i + 1 + hold]
        k += (c - min(x[2] for x in rest) >= away) + (max(x[1] for x in rest) - c >= away)
        n += 2
    return 100 * k / n


def middle(v):
    v = sorted(v)
    n = len(v)
    return (v[n // 2] + v[~(n // 2)]) / 2


def main():
    r, (pool, lost) = b.SHARES_RULES, everyone()
    first = min((d for d in pool if abs(d["gap"]) >= 5), key=lambda d: abs(d["whole"]))
    others = random.Random(SEED).sample([d for d in pool if d is not first], b.MORE)
    rows, packs = [], {}
    for d in pool:
        digits = 2
        row, p = b.packed(d["name"], str(d["date"]), d["real"], digits, 78)
        packs[d["s"]] = p
        d["row"] = row | {"ahead": known(d)}
    rows = [d["row"] for d in [first, *others]]
    p, away = packs[first["s"]], b.noise(r, packs[first["s"]])
    calm = {d["s"]: b.noise(r, packs[d["s"]]) for d in pool}
    far = {d["s"]: b.noise(r, packs[d["s"]][78:]) for d in pool}
    wide = [d for d in pool if abs(d["gap"]) >= 5]
    text = {
        "name": first["s"], "date": str(first["date"]), "ahead": round(first["ahead"], 1), "gap": round(first["gap"], 1), "whole": round(first["whole"], 1), "day": round(first["day"], 1), "last": round(first["close"], 2), "away": away / 100, "units": b.fits(r, RULE, 10_000, away), "known": first["row"]["ahead"],
        "story": b.story(r, p, first["real"]), "plans": b.plans(r, p, RULE, away),
        "pool": {"n": len(pool), "lost": {k: len(v) for k, v in lost.items()}, "wide": len(wide),
                 "ahead": round(sum(d["ahead"] for d in pool) / len(pool), 1), "gap": round(sum(abs(d["gap"]) for d in pool) / len(pool), 1), "whole": round(sum(abs(d["whole"]) for d in pool) / len(pool), 1), "day": round(sum(abs(d["day"]) for d in pool) / len(pool), 1),
                 "gap_over": sum(abs(d["gap"]) > d["ahead"] for d in pool), "whole_over": sum(abs(d["whole"]) > d["ahead"] for d in pool), "on": sum(d["gap"] * d["day"] > 0 for d in pool), "with_gap": round(sum(d["day"] * (1 if d["gap"] > 0 else -1) for d in pool) / len(pool), 2),
                 "closed": sum(min(x[2] for x in d["real"][78:]) <= d["close"] <= max(x[1] for x in d["real"][78:]) for d in wide),
                 "calm": round(middle(list(calm.values())) / 100, 2), "times": round(middle([far[s] / calm[s] for s in calm]), 1), "hit": round(sum(hit(packs[s], calm[s], 78, 156) for s in calm) / len(calm)), "hit_first": round(sum(hit(packs[s], calm[s], 78, 78 + 24) for s in calm) / len(calm)),
                 "hit_double": round(sum(hit(packs[s], 2 * calm[s], 78, 156) for s in calm) / len(calm))},
    }
    text["others"] = b.elsewhere(r, [packs[d["s"]] for d in others], RULE)
    (b.ROOT / "blind-results.json").write_text(json.dumps(r | {"days": rows}, separators=(",", ":")) + "\n")
    (b.ROOT / "blind-results-text.json").write_text(json.dumps(text, indent=1) + "\n")
    print(lost, [d["s"] for d in others])


if __name__ == "__main__":
    main()
