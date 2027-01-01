"""Numbers for the post on the best time to trade NQ and ES: how far the futures travel at each hour, New York time.

    cd <checkout of luft> && uv run python <this repo>/python/best_hours.py

Hourly candles cover two years, five-minute candles 60 days. Both are Yahoo's free prices, as research/fetch.py of Luft stores them.
"""
import datetime as dt
import json
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, ".")
from luft.evidence import costs_of  # noqa: E402
from luft.candles import of_desk  # noqa: E402
from luft.forecast import Bars, ahead, ny_offset, slots  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "src" / "generated" / "best-hours.json"
YEAR = 365 * 86400
STOPS = {"NQ": 40, "ES": 10}
# Days of Fed decisions, federalreserve.gov/monetarypolicy/fomccalendars.htm. The decision comes at 14:00.
FOMC = ("2025-01-29 2025-03-19 2025-05-07 2025-06-18 2025-07-30 2025-09-17 2025-10-29 2025-12-10 "
        "2026-01-28 2026-03-18 2026-04-29 2026-06-17 2026-07-29 2026-09-16 2026-10-28 2026-12-09").split()
CITIES = [("New York", "America/New_York"), ("Chicago", "America/Chicago"), ("Denver", "America/Denver"), ("Phoenix", "America/Phoenix"),
          ("Los Angeles", "America/Los_Angeles"), ("London", "Europe/London"), ("Berlin", "Europe/Berlin"), ("Johannesburg", "Africa/Johannesburg"),
          ("Dubai", "Asia/Dubai"), ("Sydney", "Australia/Sydney")]
# Cities of the readers of the translated posts. They stand first in the table there.
LOCAL = {"es": [("Madrid", "Europe/Madrid"), ("Mexico City", "America/Mexico_City"), ("Bogotá", "America/Bogota"), ("Buenos Aires", "America/Argentina/Buenos_Aires")],
         "pt-br": [("São Paulo", "America/Sao_Paulo")],
         "fr": [("Paris", "Europe/Paris"), ("Montréal", "America/Toronto"), ("Dakar", "Africa/Dakar")],
         "ar": [("الرياض", "Asia/Riyadh"), ("القاهرة", "Africa/Cairo")],
         "ru": [("Москва, Минск", "Europe/Moscow"), ("Екатеринбург, Алматы", "Asia/Yekaterinburg"), ("Новосибирск", "Asia/Novosibirsk")],
         "zh-hant": [("台北、香港", "Asia/Taipei")]}


def date(t):
    return str(np.datetime64(int(t), "s"))[:10]


def ranks(x):
    return np.argsort(np.argsort(x))


def by_hour(key):
    z = np.load(f"data/exam/{key}-1h.npz")
    t, (o, h, l, c) = z["t"].astype(np.int64), (z[k] for k in "ohlc")
    local = t + ny_offset(t)
    hour, day = local % 86400 // 3600, local // 86400
    late, size, move = t >= t[-1] - YEAR, h - l, c / o - 1
    rows, before, after, tilt = [], [], [], []
    for x in range(24):
        w = hour == x
        if w.sum() < 200:
            continue  # the market is closed from 17:00 to 18:00
        before.append(np.median((size / o)[w & ~late]))
        after.append(np.median((size / o)[w & late]))
        tilt.append((x, round(100 * float((move[w] > 0).mean())), round(float(move[w].mean() / move[w].std() * w.sum() ** .5), 2)))
        rows.append([f"{x}:00", int((w & late).sum()), round(float(np.median(size[w & late])), 1), round(float(np.quantile(size[w & late], .9)), 1)])
    # The regular session by weekday: the range from the first to the last of its hours, as a share of the price.
    ses, week = (hour >= 9) & (hour < 16), []
    for d, name in enumerate(("Monday", "Tuesday", "Wednesday", "Thursday", "Friday")):
        cells = []
        for part in (~late, late):
            days = np.unique(day[ses & part & ((day + 3) % 7 == d)])
            cells.append(round(100 * float(np.median([(h[w].max() - l[w].min()) / o[w][0] for q in days for w in [ses & part & (day == q)]])), 2))
        week.append([name, *cells])
    fed = np.isin(day, [int(np.datetime64(d, "D").astype(int)) for d in FOMC])
    two = hour == 14
    return {"from": date(t[late][0]), "to": date(t[-1]), "first": date(t[0]), "rows": rows, "same_order": round(float(np.corrcoef(ranks(before), ranks(after))[0, 1]), 2),
            "tilt": tilt, "sessions": int(np.bincount(hour).max()), "week": week,
            "fed": {"days": int((two & fed).sum()), "with": round(float(np.median((size / o)[two & fed] / 1e-4)), 1), "without": round(float(np.median((size / o)[two & ~fed] / 1e-4)), 1)}}


def by_half_hour(key, bars=3):
    """Entries at the close of a five-minute candle, long and short: was the stop reached within 15 minutes?"""
    z = np.load(f"data/bars/yahoo-{key}F-60d.npz")
    b = Bars(z["t"].astype(np.int64), z["o"], z["h"], z["l"], z["c"])
    day, slot = slots(b.t + 300)
    down, up = ahead(b, bars)
    work = ((day + 3) % 7 < 5) & ~np.isnan(down)
    price = float(np.median(b.c))
    cost = 2 * float(costs_of(of_desk(key)).fill(np.array([price]))[0])
    rows = []
    for s in range(48):
        w = work & (slot // 6 == s)
        if w.sum() < 150:
            continue
        x = np.r_[(down * b.c)[w], (up * b.c)[w]]
        both = float(np.median(((down + up) * b.c)[w]))
        rows.append([f"{s // 2}:{30 * (s % 2):02d}", int(w.sum()), round(100 * float((x >= STOPS[key]).mean())), round(float(np.quantile(x, .75)) * 4) / 4, round(both, 1), round(100 * cost / both, 1)])
    return {"stop": STOPS[key], "from": date(b.t[0]), "to": date(b.t[-1]), "days": len(set(day[work].tolist())), "cost": round(cost, 2), "rows": rows}


def clocks(cities):
    """9:30 to 11:30 in New York on the clocks of other cities, in winter and in summer."""
    out = []
    for name, zone in cities:
        cells = []
        for d in (dt.date(2027, 1, 13), dt.date(2027, 7, 14)):
            a, b = (dt.datetime.combine(d, dt.time(h, 30), ZoneInfo("America/New_York")).astimezone(ZoneInfo(zone)) for h in (9, 11))
            cells.append(f"{a:%-H:%M} to {b:%-H:%M}" + (", next day" if a.date() > d else ""))
        out.append([name, *cells])
    return out


data = {k: {"hours": by_hour(k), "halves": by_half_hour(k)} for k in ("NQ", "ES")} | {"clocks": clocks(CITIES), "local": {k: clocks(v) for k, v in LOCAL.items()}}
OUT.write_text(json.dumps(data, indent=1) + "\n")
for k in ("NQ", "ES"):
    x = data[k]["hours"]
    print(k, x["first"], x["from"], x["to"], "same order", x["same_order"], "sessions", x["sessions"], "week", x["week"], "fed", x["fed"])
    print("  most tilted hours", sorted(x["tilt"], key=lambda r: -abs(r[2]))[:3], "up share", min(r[1] for r in x["tilt"]), max(r[1] for r in x["tilt"]))
    print("  halves", data[k]["halves"]["days"], data[k]["halves"]["cost"], [r[0] + " " + "/".join(map(str, r[2:])) for r in data[k]["halves"]["rows"]])
for r in data["clocks"]:
    print(r)
