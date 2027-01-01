"""Numbers, the data of the instrument and the document of the post on the first minutes of breaking news: the false headline of 7 April 2025 and the true one of 9 April, all sudden jumps of bitcoin from 2023 to 2026, and all posts about tariffs on the president's account.

Sources, all without a key, kept in the folder that KEEP names (about 125 MB):
  - candles of one minute of BTCUSDT, the perpetual contract on bitcoin at Binance, from the files at data.binance.vision, January 2023 to 31 December 2026 (a file a month, for December 2026 a file a day). Times are the start of a minute in UTC. No live interface is asked
  - candles of one second of BTCUSDT on the spot market of Binance for 7 and 9 April 2025, from the same place, for the order of things within a minute
  - the archive of the president's posts on Truth Social that CNN keeps at ix.cnn.io (the same data as github.com/stiles/trump-truth-social-archive, CC0). It gives the millisecond of every post. Only times and counts are written out. Posts that were taken down and sent again stand there with their second time
  - Executive Order 14266 in the Federal Register of 15 April 2025 (public domain)
The times of the false headline are typed in from PolitiFact (8 April 2025) and NBC News (7 April 2025).

The rules of the count. A jump is the first minute whose close is 2 percent or more away from the close ten minutes before. The next one counts 24 hours later at the earliest. Jumps within an hour after figures of the calendar (jobs, consumer and producer prices, decisions of the Fed) are struck out, they stand in STRUCK. The program prints all others that fall into the hour after 8:30 or 14:00 on a working day, so that a person can look them up.
A trade: in at the first price of the minute after the one that was waited for, out at the stop or at the last price of the 60th minute. A stop is filled at its level, or at the first price of a minute that begins beyond it. Fees are 0.05 percent each way. The size follows from $100 of loss at the stop, fees included.

Needs numpy, pymupdf and pillow. Run: KEEP=<folder> uv run --with numpy --with pymupdf --with pillow python python/headline.py
It writes src/generated/headline.json for the text, src/generated/headline-tapes.json for the instrument and src/assets/headline/order.webp. The trade is made a second time in src/components/headline/trade.ts.
"""
import gzip
import json
import os
import re
import time
import zipfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

import numpy as np
import pymupdf
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
KEEP = Path(os.environ.get("KEEP", "."))
NUMBERS, TAPES, FOLDER = ROOT / "src/generated/headline.json", ROOT / "src/generated/headline-tapes.json", ROOT / "src/assets/headline"
BINANCE = "https://data.binance.vision/data/"
POSTS = "https://ix.cnn.io/data/truth-social/truth_archive.json"
ORDER = "https://www.govinfo.gov/content/pkg/FR-2025-04-15/pdf/2025-06462.pdf"
NY = ZoneInfo("America/New_York")
MIN = 60_000
FALSE, TRUE = "2025-04-07T14:09", "2025-04-09T17:17"  # the last whole minute before the price answered, UTC
WAITS, STOPS = [1, 3, 5, 9], [x / 4 for x in range(2, 13)]
STRUCK = {  # jumps within an hour after figures of the calendar
    "2023-02-01": "Fed", "2023-03-14": "consumer prices", "2023-03-15": "producer prices", "2023-03-22": "Fed", "2024-05-03": "jobs", "2024-05-15": "consumer prices", "2024-06-12": "consumer prices",
    "2025-01-10": "jobs", "2025-01-29": "Fed", "2025-02-12": "consumer prices", "2025-08-14": "producer prices", "2026-12-09": "Fed",
}


def get(name, url):
    f = KEEP / name
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        raw = urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0 (article figures)"}), timeout=100).read()
        f.write_bytes(gzip.compress(raw) if name.endswith(".gz") else raw)
        time.sleep(1)
    return f


def rows(f):
    with zipfile.ZipFile(f) as z:
        for line in z.read(z.namelist()[0]).decode().splitlines():
            p = line.split(",")
            if p[0].isdigit():
                yield p


def minutes():
    files = [(f"BTCUSDT-1m-{y}-{m:02}.zip", "monthly") for y in range(2023, 2027) for m in range(1, 13) if (y, m) != (2026, 12)]
    files += [(f"d-BTC-1m-2026-12-{d:02}.zip", "daily") for d in range(1, 32)]
    out = [(int(p[0]), float(p[1]), float(p[2]), float(p[3]), float(p[4]))
           for name, kind in files for p in rows(get(name, f"{BINANCE}futures/um/{kind}/klines/BTCUSDT/1m/{name.replace('d-BTC', 'BTCUSDT')}"))]
    a = np.array(out)
    assert (np.diff(a[:, 0]) == MIN).all(), "a minute is missing"
    return a[:, 0].astype("int64"), *a[:, 1:].T


T, O, H, L, C = minutes()
at = lambda s: int((datetime.fromisoformat(s + "+00:00").timestamp() * 1000 - T[0]) // MIN)
ny = lambda i: datetime.fromtimestamp(T[i] / 1000, NY)
pc = lambda x, d=2: round(float(x) * 100, d)


def trade(i, side, stop, hold=60, risk=100, worse=0.0):
    """Dollars, minutes until the end, and whether the stop did it. `worse` is how much worse than the candle each fill is, in percent."""
    enter = O[i] * (1 + side * worse / 100)
    level, size = enter * (1 - side * stop / 100), risk / ((stop + 0.1) / 100)
    for k in range(i, i + hold):
        if (L[k] <= level) if side > 0 else (H[k] >= level):
            out = level if k == i else (min(level, O[k]) if side > 0 else max(level, O[k]))
            return size * (side * (out * (1 - side * worse / 100) / enter - 1) - 0.001), k - i, True
    return size * (side * (C[i + hold - 1] * (1 - side * worse / 100) / enter - 1) - 0.001), hold, False


def jumps(first, last, win=10, size=0.02, gap=1440):
    move = np.zeros(len(C))
    move[win:] = C[win:] / C[:-win] - 1
    found, before = [], -(10**9)
    for i in np.where(np.abs(move) >= size)[0]:
        if at(first) <= i < at(last) and i - before >= gap:
            found.append(int(i))
            before = i
    return found, move


def day(i):
    return datetime.fromtimestamp(T[i] / 1000, timezone.utc).strftime("%Y-%m-%d")


def count(E, move, wait=1, stop=1.0, worse=0.0):
    along = np.array([trade(i + wait + 1, np.sign(move[i]), stop, worse=worse)[0] for i in E])
    against = np.array([trade(i + wait + 1, -np.sign(move[i]), stop, worse=worse)[0] for i in E])
    return along, against


def say(x):
    return {"n": len(x), "won": int((x > 0).sum()), "mean": round(float(x.mean()), 1), "error": round(float(x.std() / len(x) ** 0.5), 1)}


def count_all():
    E, move = jumps("2025-01-01T00:00", "2026-12-31T19:00")
    F, _ = jumps("2023-01-01T00:00", "2025-01-01T00:00")
    for i in F + E:
        m = ny(i).hour * 60 + ny(i).minute
        if day(i) not in STRUCK and ny(i).weekday() < 5 and (510 <= m <= 570 or 840 <= m <= 900):
            print("look up:", ny(i).strftime("%Y-%m-%d %H:%M"))
    all_new, all_old = len(E), len(F)
    E, F = ([i for i in x if day(i) not in STRUCK] for x in (E, F))
    b, s = np.array(E), np.sign(move[E])
    kept, further = s * (C[b + 60] / C[b - 10] - 1) / np.abs(move[b]), s * (C[b + 60] / C[b] - 1)
    along, against = count(E, move)
    rng = np.random.default_rng(1)
    coin = np.where(rng.random((20000, len(E))) < 0.5, along, against).mean(1)
    best = int(np.argmax(along))
    hour = np.abs(C[60:] / C[:-60] - 1)[at("2025-01-01T00:00"):at("2026-12-31T22:00")]
    other = {}
    for name, kw in {"1.5": {"size": 0.015}, "2.5": {"size": 0.025}, "five": {"win": 5, "size": 0.015}, "one": {"win": 1, "size": 0.01}, "gap": {"gap": 60}}.items():
        X, mv = jumps("2025-01-01T00:00", "2026-12-31T19:00", **kw)
        X = [i for i in X if not (day(i) in STRUCK and abs(i - min(E + F + X, key=lambda e: abs(e - i))) < 90)]
        p, q = count(X, mv)
        other[name] = {"along": say(p), "against": say(q), "days": len({day(i) for i in X})}
    p, q = count(F, move)
    w = count(E, move, worse=0.05)
    return {
        "found": all_new, "struck": all_new - len(E), "n": len(E), "up": int((s > 0).sum()),
        "half": int((kept >= 0.5).sum()), "gone": int((kept <= 0).sum()), "gone_day": [day(E[k]) for k in np.where(kept <= 0)[0]], "further": int((further > 0).sum()),
        "along": say(along), "against": say(against), "both_lost": int(((along < 0) & (against < 0)).sum()), "best": {"day": day(E[best]), "won": round(float(along[best]))},
        "along_without_true": round(float(np.delete(along, [day(i) for i in E].index("2025-04-09")).mean()), 1),
        "true_in_count": round(float(along[[day(i) for i in E].index("2025-04-09")])),
        "coin": {"mean": round(float(coin.mean()), 1), "as_good": pc((coin >= along.mean()).mean(), 1), "as_bad": pc((coin <= against.mean()).mean(), 1)},
        "worse": [say(w[0]), say(w[1])], "hour_one_percent": pc((hour >= 0.01).mean(), 1), "back_one_percent": int((further <= -0.01).sum()),
        "slot_taken": [ny(i).strftime("%Y-%m-%d %H:%M") for i in E if day(i) == "2025-04-07"],
        "old": {"found": all_old, "struck": all_old - len(F), "n": len(F), "along": say(p), "against": say(q), "half": int(((np.sign(move[F]) * (C[np.array(F) + 60] / C[np.array(F) - 10] - 1) / np.abs(move[F])) >= 0.5).sum()), "further": int((np.sign(move[F]) * (C[np.array(F) + 60] / C[np.array(F)] - 1) > 0).sum())},
        "other": other, "list": sorted([[pc(abs(move[i])), pc(float(k) * abs(move[i])), day(i)] for i, k in zip(E, kept)], key=lambda r: r[1] - r[0]),
    }, E, F, move


def text(x):
    try:
        return x.encode("latin1").decode("utf8")
    except UnicodeError:
        return x.encode("latin1", "ignore").decode("utf8", "ignore")


def posts():
    data = json.loads(gzip.decompress(get("truth.json.gz", POSTS).read_bytes()))
    mine = sorted((int(datetime.fromisoformat(x["created_at"].replace("Z", "+00:00")).timestamp() * 1000), text(x["content"])) for x in data if "2025-01-20T17" <= x["created_at"] < "2026-12-31T20")
    about = [(m, s) for m, s in mine if re.search("tariff", s, re.I) and not s.startswith("RT ")]
    first, last = [], 0
    for m, s in about:
        if m - last >= 60 * MIN:
            first.append(m)
        last = m
    i = np.array([(m - T[0]) // MIN for m in first])
    ten, hour = C[i + 10] / C[i - 1] - 1, C[i + 60] / C[i - 1] - 1
    j = np.concatenate([i + 1440 * k for k in (-14, -7, 7, 14)])
    j = j[(j > 10) & (j + 61 < len(C))]
    usual = np.abs(C[j + 10] / C[j - 1] - 1)
    big = np.where(np.abs(ten) >= 0.01)[0]
    p = next(s for m, s in mine if m == int(datetime.fromisoformat("2025-04-09T17:18:40.629+00:00").timestamp() * 1000)).split()
    return {
        "all": len(mine), "about": len(about), "n": len(i), "big": len(big), "big_share": pc(len(big) / len(i), 1), "usual_share": pc((usual >= 0.01).mean(), 1), "median": pc(np.median(np.abs(ten))), "usual_median": pc(np.median(usual)),
        "rows": [[datetime.fromtimestamp(first[k] / 1000, NY).strftime("%Y-%m-%d %H:%M"), pc(ten[k]), pc(hour[k]), round(float(trade(int(i[k]) + 11, np.sign(ten[k]), 1)[0]))] for k in big],
        "words": len(p), "pause": next(k for k, w in enumerate(p, 1) if "PAUSE" in w),
    }


def seconds(d, first, n):
    """Last price of every second as percent of the first one, spot market."""
    out = {}
    for p in rows(get(f"s-BTCUSDT-1s-{d}.zip", f"{BINANCE}spot/daily/klines/BTCUSDT/1s/BTCUSDT-1s-{d}.zip")):
        out[int(p[0]) // (1_000_000 if len(p[0]) > 14 else 1000)] = float(p[4])
    s = int(datetime.fromisoformat(f"{d}T{first}+00:00").timestamp())
    return [out[s + k] for k in range(n)]


def case(s, buy_at=()):
    b = at(s)
    return {
        "before": float(C[b]), "high": float(H[b:b + 60].max()),
        "waits": [{"wait": n, "price": float(C[b + n]), "move": pc(C[b + n] / C[b] - 1), "along": round(float(trade(b + n + 1, np.sign(C[b + n] - C[b]), 1)[0])), "after": trade(b + n + 1, np.sign(C[b + n] - C[b]), 1)[1],
                   "against": round(float(trade(b + n + 1, -np.sign(C[b + n] - C[b]), 1)[0])), "buy": round(float(trade(b + n + 1, 1, 1)[0]))} for n in WAITS],
        "hour": pc(C[b + 60] / C[b] - 1), "range": pc(((H - L) / O)[b + 1:b + 11].mean()),
    }


def order():
    """The title of the order and the sentence with the 90 days, two cuts from the Federal Register, the words that matter marked."""
    doc = pymupdf.open(get("eo14266.pdf", ORDER))
    zoom, cuts = 3.2, []
    for page, a, b, marks in ((0, "Executive Order 14266", "Retaliation and Alignment", ["of April 9, 2025"]), (1, "Pursuant to section 4(c) of", "Order 14257, as modified by this order", ["for a period", "of 90 days, except with respect to the PRC"])):
        p = doc[page]
        top, end = p.search_for(a)[0], p.search_for(b)[0]
        box = pymupdf.Rect(p.search_for("Order 14257")[0].x0 - 14 if page else top.x0 - 14, top.y0 - (3 if page else 9), 560, end.y1 + (4 if page else 9))
        text_box = [r for r in p.get_text("blocks") if r[1] < end.y1 and r[3] > top.y0]
        box.x0, box.x1 = min(r[0] for r in text_box) - 14, max(r[2] for r in text_box) + 14
        pix = p.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), clip=box)
        im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        over = Image.new("RGB", im.size, "white")
        d = ImageDraw.Draw(over)
        for m in marks:
            for r in p.search_for(m):
                if box.y0 <= r.y0 <= box.y1:
                    d.rectangle([(r.x0 - box.x0) * zoom - 4, (r.y0 - box.y0) * zoom + 2, (r.x1 - box.x0) * zoom + 4, (r.y1 - box.y0) * zoom - 1], fill="#e2d3f8")
        cuts.append(Image.fromarray(np.minimum(np.array(im), np.array(over))))
    w = max(c.width for c in cuts)
    sheet = Image.new("RGB", (w, sum(c.height for c in cuts) + 26), "white")
    y = 0
    for k, c in enumerate(cuts):
        sheet.paste(c, (0, y))
        y += c.height
        if not k:
            ImageDraw.Draw(sheet).line([(0, y + 12), (w, y + 12)], fill="#d9d4e1", width=3)
            y += 26
    sheet = sheet.resize((1600, round(sheet.height * 1600 / w)), Image.LANCZOS)
    FOLDER.mkdir(parents=True, exist_ok=True)
    sheet.save(FOLDER / "order.webp", quality=84, method=6)
    print("order", sheet.size)


def main():
    counted, E, F, move = count_all()
    month = at("2025-04-07T00:00")
    usual = ((H - L) / O)[month - 30 * 1440:month].mean()
    adverse = [x for i in range(month - 30 * 1440, month, 7) for x in ((O[i] - L[i:i + 60].min()) / O[i], (H[i:i + 60].max() - O[i]) / O[i])]
    buy = lambda s, side=1, stop=1: [round(float(v)) for v in trade(at(s), side, stop)[:2]]
    spot = seconds("2025-04-09", "17:18:20", 101)
    low = int(np.argmin(spot[20:60])) + 20
    funds = {}
    for name, s in (("site", "2023-10-16T13:23"), ("account", "2024-01-09T21:10"), ("order", "2024-01-10T20:54")):
        b = at(s)
        funds[name] = {"before": float(C[b]), "waits": [[n, pc(C[b + n] / C[b] - 1), round(float(trade(b + n + 1, 1, 1)[0])), trade(b + n + 1, 1, 1)[1]] for n in WAITS], "high": pc(H[b + 1:b + 61].max() / C[b] - 1), "low": pc(L[b + 1:b + 61].min() / C[b] - 1), "hour": pc(C[b + 60] / C[b] - 1),
                       "top_minute": ny(b + 1 + int(np.argmax(H[b + 1:b + 61]))).strftime("%H:%M")}
    a, z = at("2024-01-10T20:40"), at("2024-01-10T21:40")
    funds["order"]["around"] = [float(C[a]), float(C[z]), pc(H[a:z].max() / C[a] - 1)]
    b = at(FALSE)
    data = {
        "false": case(FALSE), "true": case(TRUE), "usual_range": pc(usual, 3), "quarter": pc(np.percentile(adverse, 75)),
        "false_line": [[k, pc(C[b + k] / C[b] - 1), pc(H[b + k] / C[b] - 1), pc(L[b + k] / C[b] - 1)] for k in range(-4, 37)], "false_prices": {k: float(C[at(f"2025-04-07T14:{k}")]) for k in ("17", "20", "24", "28", "33")}, "false_spike": float(H[at("2025-04-07T14:33")]),
        "interview": [float(C[at("2025-04-07T12:29")]), float(C[at("2025-04-07T12:59")])],
        "reuters": buy("2025-04-07T14:21"), "second_voice": buy("2025-04-09T17:38"), "second_price": float(C[at("2025-04-09T17:37")]),
        "spot": [pc(v / spot[20] - 1, 3) for v in spot], "spot_low": [low - 20, pc(spot[low] / spot[20] - 1)], "spot_back": next(k for k in range(low, 101) if spot[k] >= spot[20]) - 20,
        "stops": {str(s): [[round(float(trade(at(x) + n + 1, np.sign(C[at(x) + n] - C[at(x)]), s)[0])) for n in WAITS] for x in (FALSE, TRUE)] for s in STOPS},
        "count": counted, "posts": posts(), "funds": funds,
    }
    NUMBERS.write_text(json.dumps(data, separators=(",", ":")) + "\n")
    tape = lambda s: [[round(float(x[at(s) + k]), 1) for x in (O, H, L, C)] for k in range(0, 71)]
    results = [[[[round(float(v)) for v in count(E, move, n, s)[side]] for s in STOPS] for side in (0, 1)] for n in WAITS]
    older = [[[[say(count(F, move, n, s)[side])[k] for k in ("won", "mean")] for s in STOPS] for side in (0, 1)] for n in WAITS]
    means = [[[say(count(E, move, n, s)[side])["mean"] for s in STOPS] for side in (0, 1)] for n in WAITS]
    TAPES.write_text(json.dumps({"waits": WAITS, "stops": STOPS, "tapes": [tape(TRUE), tape(FALSE)], "jumps": results, "means": means, "older": older, "n": [len(E), len(F)]}, separators=(",", ":")) + "\n")
    order()
    print({k: v for k, v in data.items() if k not in ("false_line", "spot", "count", "stops")})
    print({k: v for k, v in counted.items() if k != "list"})


if __name__ == "__main__":
    main()
