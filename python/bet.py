"""Numbers and pictures of the post on the size of a bet: a coin that falls on heads 60 times in 100, 1,000 players who bet a fixed share of their money on it, what becomes of the best bet when the coin is worse than they think, ten losses in a row, and the same bet made with a fund and with a futures contract.

The tosses come from the generator `mulberry32`, which src/components/bet/Coin.astro has too, so that the page and this file toss the same coins. What can be worked out without chance is worked out (`exact`), and the 1,000 players are held against it.
The paper on the experiment is arXiv 1701.01427 (CC0), a paragraph of its page 3 is shown. The one price, a closing level of the S&P 500, was reported by the Associated Press.
Needs numpy, pymupdf and pillow. Run: python python/bet.py
KEEP may name a folder for the downloads, so that the next run doesn't fetch them again.
"""
import io
import json
import math
import os
import time
from hashlib import sha1
from pathlib import Path
from urllib.request import Request, urlopen

import numpy as np
import pymupdf
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
KEEP = os.environ.get("KEEP")
FOLDER, NUMBERS = ROOT / "src/assets/bet", ROOT / "src/generated/bet.json"
PAPER = "https://arxiv.org/pdf/1701.01427"
START, TOSSES, PLAYERS, SEED = 25, 100, 1000, 1
SHARES = (.05, .1, .2, .4)
INDEX = 7331.44  # the S&P 500 at the close of 30 December 2026, as the Associated Press reported it
ACCOUNT, RISK, STOP = 10_000, .01, .03


def get(url):
    kept = KEEP and Path(KEEP) / sha1(url.encode()).hexdigest()
    if kept and kept.exists():
        return kept.read_bytes()
    raw = urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; numbers-for-an-article)"}), timeout=60).read()
    if kept:
        kept.write_bytes(raw)
    time.sleep(2)
    return raw


def mulberry32(seed):
    """A small generator of numbers from 0 to 1. The same seed gives the same numbers in the browser."""
    a = seed & 0xFFFFFFFF
    while True:
        a = (a + 0x6D2B79F5) & 0xFFFFFFFF
        t = ((a ^ (a >> 15)) * (1 | a)) & 0xFFFFFFFF
        t = ((t + (((t ^ (t >> 7)) * (61 | t)) & 0xFFFFFFFF)) & 0xFFFFFFFF) ^ t
        yield ((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296


def tossed(seed, n, chance=.6):
    source = mulberry32(seed)
    return np.array([next(source) < chance for _ in range(n)])


def growth(chance, share):
    """What the logarithm of the account gains in one toss, on average."""
    return chance * math.log1p(share) + (1 - chance) * math.log1p(-share)


def paths(heads, share):
    """The accounts after every toss, the start included. One row for a player."""
    steps = np.cumsum(np.where(heads, math.log1p(share), math.log1p(-share)), axis=1)
    return START * np.exp(np.hstack([np.zeros((len(heads), 1)), steps]))


def deepest(money):
    """The deepest fall of every account from the best point it had reached before."""
    return (1 - money / np.maximum.accumulate(money, axis=1)).max(axis=1)


def summary(money):
    end, fall = money[:, -1], deepest(money)
    return {"middle": float(np.median(end)), "low": float(np.percentile(end, 10)), "high": float(np.percentile(end, 90)), "half": [float(np.percentile(end, q)) for q in (25, 75)], "mean": float(end.mean()), "below": float(100 * (end < START - 1e-9).mean()),
            "fall": float(100 * np.median(fall)), "fall_worst": float(100 * np.percentile(fall, 90)), "halved": float(100 * (fall >= .5).mean()), "top10": float(100 * np.sort(end)[-10:].sum() / end.sum())}


def chances(n, p):
    return [math.comb(n, k) * p**k * (1 - p) ** (n - k) for k in range(n + 1)]


def level(values, weights, q):
    """The value below which the share q of the weights lies."""
    run = 0
    for v, w in sorted(zip(values, weights)):
        run += w
        if run >= q - 1e-12:
            return v


def exact(chance, share, n=TOSSES):
    p = chances(n, chance)
    end = [START * (1 + share) ** k * (1 - share) ** (n - k) for k in range(n + 1)]
    return {"middle": level(end, p, .5), "low": level(end, p, .1), "high": level(end, p, .9), "mean": START * (1 + (2 * chance - 1) * share) ** n, "below": 100 * sum(w for v, w in zip(end, p) if v < START - 1e-9)}


def reached(share, n, cap=250, players=100_000):
    """How many of 100 players with a fixed share get to the ceiling of the experiment."""
    total = np.zeros(players); done = np.zeros(players, bool); r = np.random.default_rng(SEED)
    for _ in range(n):
        total += np.where(r.random(players) < .6, math.log1p(share), math.log1p(-share)); done |= total >= math.log(cap / START)
    return 100 * float(done.mean())


def measured(chance, part, n=TOSSES):
    """Somebody tosses the coin n times to learn its odds, and then bets `part` of what the formula says for the share of heads they counted."""
    p = chances(n, chance); end, weight = [], []
    for seen in range(n + 1):
        share = max(0, 2 * seen / n - 1) * part
        for k in range(n + 1):
            end.append(START * (1 + share) ** k * (1 - share) ** (n - k)); weight.append(p[seen] * p[k])
    return {"middle": level(end, weight, .5), "below": 100 * sum(w for v, w in zip(end, weight) if v < START - 1e-9)}


def streak(n, loss, length=10):
    """The chance of at least one run of `length` losses in n trades."""
    state, done = [1.0] + [0.0] * (length - 1), 0.0
    for _ in range(n):
        done += state[-1] * loss
        state = [sum(state) * (1 - loss)] + [s * loss for s in state[:-1]]
    return 100 * done


def trade():
    """One bet of 1 percent, made with a fund whose share costs a tenth of the S&P 500 and with the smallest futures contract on the index, which pays $5 a point. The stop is 3 percent below in both."""
    price, away = round(INDEX / 10, 2), round(INDEX / 10 * STOP, 2)
    bet = ACCOUNT * RISK; shares = int(bet / away); points = INDEX * STOP
    return {"index": INDEX, "price": price, "away": away, "stop": round(price - away, 2), "exact": bet / away, "shares": shares, "bet": shares * away, "cost": shares * price,
            "points": points, "future_bet": 5 * points, "future_share": 100 * 5 * points / ACCOUNT, "right": 50 + 50 * 5 * points / ACCOUNT, "worth": 5 * INDEX, "account": 5 * points / RISK,
            "tenth": ACCOUNT * (1 - .8 ** .1), "tenth_shares": int(ACCOUNT * (1 - .8 ** .1) / away)}


def cut(pdf, page, first, last, name, lines):
    """A strip of the paper, from the line that begins with `first` to the one that holds `last`."""
    p = pdf[page - 1]
    top, bottom = min(r.y0 for r in p.search_for(first)), max(r.y1 for r in p.search_for(last))
    for text in lines:
        for r in p.search_for(text):
            p.draw_rect(pymupdf.Rect(r.x0 - 1, r.y0 + 1, r.x1 + 1, r.y1 + 1), color=None, fill=(.90, .84, .97), overlay=False)
    x = p.get_pixmap(dpi=260, clip=pymupdf.Rect(62, top - 1, 550, bottom + 1.5))
    strip = Image.frombytes("RGB", (x.width, x.height), x.samples); im = Image.new("RGB", (x.width, x.height + 60), "white"); im.paste(strip, (0, 30))
    im.resize((1600, round(im.height * 1600 / im.width)), Image.LANCZOS).save(FOLDER / f"{name}.webp", quality=82, method=6)


def rounded(x):
    """Six figures are enough for the page."""
    if isinstance(x, dict):
        return {k: rounded(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [rounded(v) for v in x]
    return float(f"{x:.6g}") if isinstance(x, float) else x


def main():
    FOLDER.mkdir(parents=True, exist_ok=True)
    pdf = pymupdf.open(stream=io.BytesIO(get(PAPER)), filetype="pdf")
    cut(pdf, 3, "How subjects played the game", "amazingly some of them did", "all-in", ["18 subjects bet their entire bankroll on one"])

    heads = tossed(SEED, PLAYERS * TOSSES).reshape(PLAYERS, TOSSES)
    money = {f: paths(heads, f) for f in SHARES}
    many = np.random.default_rng(SEED).random((100_000, TOSSES)) < .6
    found = {
        "start": START, "tosses": TOSSES, "players": PLAYERS, "seed": SEED,
        "heads": {"all": int(heads.sum()), "middle": float(np.median(heads.sum(1)))},
        "group": {f"{f:g}": summary(money[f]) for f in SHARES},
        "exact": {f"{f:g}": {**exact(.6, f), **{k: v for k, v in summary(paths(many, f)).items() if "fall" in k or k == "halved"}} for f in SHARES},
        "average40": {"1000": float(money[.4][:, -1].mean()), "100000": float(START * np.exp(np.where(many, math.log1p(.4), math.log1p(-.4)).sum(1)).mean()), "all": START * 1.08**TOSSES},
        "some": ["".join("HT"[1 - int(h)] for h in row) for row in heads[:14]],
        "fan": {f"{f:g}": [[float(np.percentile(money[f][:, t], q)) for t in range(0, TOSSES + 1, 4)] for q in (10, 50, 90)] for f in SHARES},
        "pair": {f"{f:g}": [START * (1 + f) * (1 - f), START * (1 + f) ** 3 * (1 - f) ** 2] for f in SHARES},
        "curve": {f"{p:g}": [START * math.exp(TOSSES * growth(p, s / 100)) for s in range(0, 46)] for p in (.6, .55, .52)},
        "fifth": {f"{p:g}": exact(p, .2) for p in (.6, .55, .52)},
        "shows60": {f"{p:g}": 100 * sum(chances(100, p)[60:]) for p in (.6, .55, .52)},
        "half": 100 * growth(.6, .1) / growth(.6, .2),
        "measured": {f"{p:g}": {"known": exact(p, 2 * p - 1), "full": measured(p, 1), "half": measured(p, .5)} for p in (.6, .55, .52)},
        "ceiling": {str(n): {f"{f:g}": reached(f, n) for f in (.05, .1, .15, .2, .4)} for n in (119, 300)},
        "streak": {"left": {str(r): 100 * (1 - r / 100) ** 10 for r in (1, 2, 5, 10)}, "back": {str(r): 100 * ((1 - r / 100) ** -10 - 1) for r in (1, 2, 5, 10)}, "chance": {str(w): {str(n): streak(n, 1 - w / 100) for n in (100, 500)} for w in (60, 50, 40)}, "fifth": 100 * (1 - .8 ** .1)},
        "costs": {"best60": 100 * (.6 * .9 - .4 * 1.1) / (.9 * 1.1), "gain55": .55 * .9 - .45 * 1.1},  # a tenth of the distance to the stop goes in fees: a win brings 0.9, a loss takes 1.1
        "trade": trade(),
        "run": {f"{f:g}": float(money[f][0, -1]) for f in SHARES} | {"heads": int(heads[0].sum())},
    }
    NUMBERS.write_text(json.dumps(rounded(found), separators=(",", ":")) + "\n")
    print(json.dumps(rounded({k: v for k, v in found.items() if k not in ("some", "fan", "curve")}), indent=1))


if __name__ == "__main__":
    main()
