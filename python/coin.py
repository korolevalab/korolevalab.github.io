"""Numbers and pictures of the post on tracing a Bitcoin payment: what came in at the address of the Twitter hack of 15 July 2020, block by block, where it went, and the paragraphs of the court papers that print the address and the sums.

Everything comes from open sources: the Bitcoin blockchain through the public interfaces of mempool.space and blockstream.info, which have to agree, and papers of the US Department of Justice (public domain).
Needs pymupdf and pillow. Run: python python/coin.py
KEEP may name a folder for the downloads, so that the next run doesn't fetch them again. Without it the first run asks about 130 small questions and waits a second after each.
"""
import io
import json
import os
import statistics
import time
from collections import Counter
from datetime import datetime, timezone
from hashlib import sha1
from http.client import HTTPException
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import pymupdf
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
KEEP = os.environ.get("KEEP")
FOLDER, NUMBERS = ROOT / "src/assets/coin", ROOT / "src/generated/coin.json"
ONE, TWO = "https://mempool.space/api/", "https://blockstream.info/api/"
COMPLAINT, RANSOM = "https://www.justice.gov/usao-ndca/press-release/file/1300126/dl", "https://www.justice.gov/opa/press-release/file/1402056/dl"
ADDRESS, CHAT = "bc1qxy2kgdygjrsqtzq2n0yrf2493p83kkfjhx0wlh", "1Ai52Uw6usjhpcDrwSmkUvjuqLpcznUuyF"  # both are printed in the complaint
LAST = "e24e11c0ddbbd74947b01f784a688a7dd5fefe257a38736004bafe38c1e2a97f"  # the last payment out on 16 July 2020
RATE = 9133.56  # dollars for a bitcoin, the rate of the complaint


def get(url, wait=1.0):
    kept = KEEP and Path(KEEP) / sha1(url.encode()).hexdigest()
    if kept and kept.exists():
        return kept.read_bytes()
    for attempt in range(6):
        try:
            raw = urlopen(Request(url, headers={"User-Agent": "pictures-for-an-article/1.0"}), timeout=60).read()
            if kept:
                kept.write_bytes(raw)
            time.sleep(wait)
            return raw
        except HTTPError as error:
            if error.code in (400, 403, 404) or attempt == 5:
                raise
            time.sleep(int(error.headers.get("Retry-After") or 20) + 2)
        except (OSError, HTTPException):
            if attempt == 5:
                raise
            time.sleep(5)


def ask(path, base=ONE):
    return json.loads(get(base + path))


def history(base):
    """All payments of the address up to the last one of 16 July 2020, oldest block first. Both services give 25 at a time and go back in time."""
    found = [ask(f"tx/{LAST}", base)]
    while True:
        page = ask(f"address/{ADDRESS}/txs/chain/{found[-1]['txid']}", base)
        found += page
        if len(page) < 25:
            return sorted(found, key=lambda t: t["status"]["block_height"])


def owner(side):
    return side.get("scriptpubkey_address")


def paid(t):
    """The amounts of this payment that go to the address."""
    return [v["value"] for v in t["vout"] if owner(v) == ADDRESS]


def spent(t):
    return sum(v["prevout"]["value"] for v in t["vin"] if owner(v["prevout"]) == ADDRESS)


def btc(units):
    return round(units / 1e8, 8)


def clock(t):
    return datetime.fromtimestamp(t["status"]["block_time"], timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def drawn(t, ours=()):
    """One payment as the page draws it: what goes in, what comes out, the fee, the block."""
    return {"id": t["txid"], "block": t["status"]["block_height"], "time": clock(t), "fee": btc(t["fee"]), "ins": [btc(v["prevout"]["value"]) for v in t["vin"]], "outs": [btc(v["value"]) for v in t["vout"]],
            "from": len({owner(v["prevout"]) for v in t["vin"]})}


def follow(t, n):
    """The payment in which output n was spent."""
    return ask("tx/" + ask(f"tx/{t['txid']}/outspend/{n}")["txid"])


def largest(t):
    return max(range(len(t["vout"])), key=lambda i: t["vout"][i]["value"])


def trail(t, n):
    """Always the larger part, until a payment has more than eight outputs."""
    steps = []
    while len(steps) < 40:
        t = follow(t, n)
        if len(t["vout"]) > 8:
            return steps, t
        n = largest(t)
        steps.append({"block": t["status"]["block_height"], "time": clock(t), "outs": sorted((btc(v["value"]) for v in t["vout"]), reverse=True)})


def cut(pdf, page, top, bottom, name, hide=(), dpi=220, left=60, right=552):
    """A strip of a page, between two heights in points. Words in `hide` are covered with a grey bar."""
    p = pdf[page - 1]
    covered = [r for word in hide for r in p.search_for(word)]
    for r in covered:
        p.draw_rect(pymupdf.Rect(r.x0 - 1, r.y0 + 1, r.x1 + 1, r.y1 - 1), color=None, fill=(.79, .77, .82))
    x = p.get_pixmap(dpi=dpi, clip=pymupdf.Rect(left, top, right, bottom))
    im = Image.frombytes("RGB", (x.width, x.height), x.samples)
    im.resize((1600, round(im.height * 1600 / im.width)), Image.LANCZOS).save(FOLDER / f"{name}.webp", quality=82, method=6)
    return len(covered)


def main():
    FOLDER.mkdir(parents=True, exist_ok=True)
    days, other = history(ONE), history(TWO)
    short = lambda all: {t["txid"]: (paid(t), spent(t), t["status"]["block_height"], t["status"]["block_time"]) for t in all}
    assert short(days) == short(other), "the two explorers disagree"
    came, went = [t for t in days if paid(t)], [t for t in days if spent(t)]
    parts = [v for t in came for v in paid(t)]
    fees, left = sum(t["fee"] for t in went), sum(parts) - sum(spent(t) for t in went)
    chat = [v["value"] for t in went for v in t["vout"] if owner(v) == CHAT]
    blocks = {}
    for t in days:
        b = blocks.setdefault(t["status"]["block_height"], [clock(t), 0, 0, 0])
        b[1], b[2], b[3] = b[1] + bool(paid(t)), b[2] + sum(paid(t)), b[3] + spent(t)
    by = lambda start: next(t for t in days if t["txid"].startswith(start))

    first = went[0]
    change = min(range(len(first["vout"])), key=lambda i: first["vout"][i]["value"])
    test = came[0]
    before = ask("tx/" + test["vin"][0]["txid"])  # where the money of the very first payment came from
    top = max(came, key=lambda t: max(paid(t)))
    many = max(came, key=lambda t: len(paid(t)))

    three = by("45ee84e6")  # its larger output is exactly 3 bitcoin
    steps, mixer = trail(three, largest(three))
    out = ask("address/" + CHAT + "/txs/chain")
    _, joint = trail(next(t for t in out if t["txid"].startswith("a8093247")), 0)
    deposit = follow(next(t for t in out if t["txid"].startswith("0f2918f8")), 1)
    sweep = follow(deposit, 1)
    size = lambda t: Counter(v["value"] for v in t["vout"]).most_common(1)[0]

    ours = max(v["prevout"]["value"] for v in joint["vin"])
    numbers = {
        "count": {"all": len(days), "came": len(came), "parts": len(parts), "twice": sum(len(paid(t)) > 1 for t in came), "went": len(went), "in": btc(sum(parts)), "out": btc(sum(spent(t) for t in went)), "fees": btc(fees),
                  "left": btc(left), "left_dollars": round(left / 1e8 * RATE, 2), "median": btc(statistics.median(parts)), "median_dollars": round(statistics.median(parts) / 1e8 * RATE, 2), "senders": len({owner(v["prevout"]) for t in came for v in t["vin"]}),
                  "from": clock(days[0]), "to": clock(days[-1])},
        "largest": {"btc": btc(max(paid(top))), "share": round(100 * max(paid(top)) / sum(parts), 1), "block": top["status"]["block_height"], "time": clock(top)},
        "many": {"block": many["status"]["block_height"], "times": len(paid(many)), "outs": len(many["vout"])},
        "test": {"id": test["txid"], "btc": btc(paid(test)[0]), "block": test["status"]["block_height"], "time": clock(test), "before": clock(before), "before_block": before["status"]["block_height"], "same_coin": btc(test["vin"][0]["prevout"]["value"]), "chat": any(owner(v["prevout"]) == CHAT for v in before["vin"])},
        "blocks": [[h, t, n, btc(i), btc(o)] for h, (t, n, i, o) in sorted(blocks.items())],
        "payouts": [{"id": t["txid"], "block": t["status"]["block_height"], "time": clock(t), "ins": len(t["vin"]), "others": sum(owner(v["prevout"]) != ADDRESS for v in t["vin"]), "outs": [btc(v["value"]) for v in t["vout"]], "chat": any(owner(v) == CHAT for v in t["vout"])} for t in went],
        "chat": {"times": len(chat), "btc": btc(sum(chat)), "share": round(100 * sum(chat) / sum(parts), 1)},
        "small": drawn(by("0f084b75")), "first": drawn(first), "second": drawn(follow(first, change)), "change": btc(first["vout"][change]["value"]),
        "trail": steps, "mixer": {**drawn(mixer), "equal": size(mixer)[1], "size": btc(size(mixer)[0])},
        "joint": {**drawn(joint), "equal": size(joint)[1], "size": btc(size(joint)[0]), "ours": btc(ours), "next": btc(sorted(v["prevout"]["value"] for v in joint["vin"])[-2]), "back": btc(max(v["value"] for v in joint["vout"]))},
        "sweep": drawn(sweep),
    }
    assert len(set(chat)) > 1 and numbers["test"]["chat"] and by("45ee84e6") in went

    papers = pymupdf.open(stream=get(COMPLAINT), filetype="pdf")
    nicknames = ["Kirk#5270", "Rolex#0373"]
    cut(papers, 8, 533, 704, "address")
    cut(papers, 12, 200, 390, "count")
    numbers["hidden"] = cut(papers, 13, 148, 340, "chat", nicknames)
    ransom = pymupdf.open(stream=get(RANSOM), filetype="pdf")
    cut(ransom, 7, 189, 626, "ransom", dpi=200, left=70, right=560)
    NUMBERS.write_text(json.dumps(numbers, separators=(",", ":")) + "\n")
    print(json.dumps({k: v for k, v in numbers.items() if k not in ("blocks", "joint", "mixer", "sweep", "first", "second")}, indent=1))
    for k in ("joint", "mixer", "sweep", "first", "second"):
        print(k, {a: (b if not isinstance(b, list) else len(b)) for a, b in numbers[k].items()})


if __name__ == "__main__":
    main()
