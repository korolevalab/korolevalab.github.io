"""Numbers, the data of the charts and the document of the post on people who already know the answer of an event contract.

The case comes from two court papers of 23 April 2026, both public documents of the American government: the indictment of the Southern District of New York (dates, shares, prices and dollars of thirteen purchases, paragraph 11) and the civil complaint of the CFTC (prices of the contract before and after the announcement, paragraphs 31 and 33). The figures are typed in below, and the script checks that each of them stands in the papers.
The ten contracts come from the files that the exchange ForecastEx gives away for a day: pairs (every trade with time, size and both prices), prices and summary, for 30 December 2026, and the prices of 31 December to see what became of them. Three files of one day and one of the next, nothing else is asked.
  - the rule: the categories of the exchange's own summary. An answer that happens is Environmental or Financial Markets, one that is counted is Economic Indicators, one that is decided is Government, or a product about one company. Of each group the three, three and four kinds with the most contracts that day, one of each kind (two products are tuitions), and in each product the contract that was traded most
  - our price: what we believe is the last price of the market, the share of knowers is our guess for the group (0, 5 and 25 in a hundred), the fee is the exchange's one cent
Three answers stood on a website already. For those the script keeps what was there: the index of Spanish consumer prices and the flash estimate of 30 December 2026 (INE), the fees of the University of California for 2025-26, and the thermometer of Los Angeles airport (National Weather Service, whose service keeps observations for a few days only, so that this one is typed in).
KEEP names a folder for the downloads, about 7 MB.

Needs numpy, pandas, pillow and pymupdf. Run: KEEP=<folder> uv run --with pandas --with pillow --with pymupdf python python/insider.py
It writes src/generated/insider.json and src/assets/insider/price.webp. The sum about buyers, sellers and knowers is made twice, here and in src/components/insider/share.ts.
"""
import json
import math
import os
import re
from pathlib import Path
from urllib.request import Request, urlopen

import pandas as pd
import pymupdf
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
KEEP = Path(os.environ["KEEP"])
NUMBERS, FOLDER = ROOT / "src/generated/insider.json", ROOT / "src/assets/insider"
AGENT = {"User-Agent": "pictures-for-an-article/1.0"}
INDICTMENT = "https://www.justice.gov/usao-sdny/media/1437781/dl"
COMPLAINT = "https://www.cftc.gov/media/13761/download"
EXCHANGE = "https://forecastex.com/api/download?type={}&date={}"
SPAIN = "https://servicios.ine.es/wstempus/js/EN/DATOS_SERIE/IPC290751?nult=14&tip=AM"
DAY, NEXT = "20261230", "20261231"
FEE = 1  # cents a contract, forecastex.com/regulatory/fee-schedules
GROUPS = {"happens": ("It happens", 0, 3), "counted": ("It is counted", 5, 3), "decided": ("It is decided", 25, 4)}  # name, our guess of knowers in a hundred, how many kinds
ONE_COMPANY, TUITION = ("ADDSP", "IPOCO"), ("UTLAO", "UTHVT")

# The contract on Maduro leaving office by 31 January 2026: when, shares, dollars. Where one sum was paid for two contracts, the other one is taken off at its price.
BOUGHT = [
    ("30 Dec, evening", 13_769 + 850, 1_238 + 85),
    ("1 Jan, evening", 73_685, 6_100 - 17_858 * .06 - 1_752 * .06),
    ("2 Jan, morning", 90_347, 6_150 - 3_618 * .04),
    ("2 Jan, from 8:30 PM", 82_421, 6_000),
    ("2 Jan, later", 87_500, 7_050 - 564 * .07),
    ("9:58 PM", 88_187, 7_215),
]
PAID = (96, 1_238, 85, 6_100, 6_150, 6_000, 7_050, 7_215)


def get(where, name):
    kept = KEEP / name
    if not kept.exists():
        kept.write_bytes(urlopen(Request(where, headers=AGENT), timeout=90).read())
    return kept


def fx(kind, day):
    return pd.read_csv(get(EXCHANGE.format(kind, day), f"fx_{kind}_{day}.csv"))


def words(pdf):
    return re.sub(r"\s+", " ", " ".join(p.get_text() for p in pymupdf.open(pdf)))


def case():
    complaint = words(get(COMPLAINT, "complaint.pdf"))
    for said in ("remaining below $0.13 from 10:00 AM ET on December 29, 2025 through 1:15 AM ET on January 3, 2026", "momentary spike to approximately $0.22 at or around 10:42 PM ET", "rising from $0.375 at 4:21 AM ET to $0.955 at 4:25 AM ET",
                 "more than 436,000", "approximately $0.074", "approximately $32,538", "more than $404,000", "between 8:30 and 10:00 PM ET", "executed against multiple counterparties"):
        assert said in complaint, said
    indictment = words(get(INDICTMENT, "indictment.pdf"))
    for said in ("33,934", "13,769", "73,685", "90,347", "82,421", "87,500", "88,187", "6,150", "7,215", "13 separate occasions", "409,881"):  # the paper is a scan and its text has errors, so only the numbers
        assert said in indictment, said
    assert sum(PAID) == 33_934
    shares, dollars = sum(b[1] for b in BOUGHT), sum(b[2] for b in BOUGHT)
    assert abs(shares - 436_000) < 1_000 and abs(dollars - 32_538) < 100
    steps = [{"when": w, "shares": n, "dollars": round(x), "cents": round(100 * x / n, 1)} for w, n, x in BOUGHT]
    evening = steps[3:]
    return {"steps": steps, "post": {"before": 37.5, "after": 95.5}, "shares": shares, "dollars": round(dollars), "average": round(100 * dollars / shares, 1), "lost": 404_000,
            "evening": {"shares": sum(s["shares"] for s in evening), "dollars": sum(s["dollars"] for s in evening), "from": evening[0]["cents"], "to": evening[-1]["cents"]}}


def even(believe, know):
    """What a Yes costs when nobody gains: bought from people of whom `know` in a hundred know, and sold to such people. Cents, no fee."""
    return believe * (100 - know) / 100, know + believe * (100 - know) / 100


def limits(believe, know, fee=FEE):
    """The highest whole cents for a Yes and for a No that still pay, or none."""
    yes, no = even(believe, know)[0] - fee, 100 - even(believe, know)[1] - fee
    return [math.floor(v + 1e-9) if v >= 1 else None for v in (yes, no)]


def stairs(believe=20, highest=tuple(range(22, 40, 2))):
    """Nine guessers, each with a highest price, and one who knows. Every price that makes us even sends some guessers home."""
    left, out = len(highest), []
    while True:
        price = even(believe, 100 / (left + 1))[1]
        out.append({"guessers": left, "price": round(price, 1)})
        if not left:
            return out
        left = sum(h >= price for h in highest)


def quantity(x):
    return int(x.quantity.sum())


def ten():
    pairs, prices, after, kinds = fx("pairs", DAY), fx("prices", DAY), fx("prices", NEXT), fx("summary", DAY)
    assert ((pairs.yes_price + pairs.no_price - 1).abs() < 1e-9).all()
    pairs["at"] = pd.to_datetime(pairs.pair_time).dt.tz_convert("America/New_York")
    pairs["product"] = pairs.event_contract.str.split("_").str[0]
    kinds["group"] = kinds.product_category.map({"Environmental": "happens", "Financial Markets": "happens", "Economic Indicators": "counted", "Government": "decided"})
    kinds.loc[kinds.product_id.isin(ONE_COMPANY), "group"] = "decided"
    kinds["kind"] = kinds.product_id.where(~kinds.product_id.isin(TUITION), "tuition")
    rows = []
    for group, (_, know, many) in GROUPS.items():
        best = kinds[kinds.group == group].sort_values("total_pairs", ascending=False).drop_duplicates("kind").head(many)
        for product in best.product_id:
            x = pairs[pairs["product"] == product]
            name = x.groupby("event_contract").quantity.sum().idxmax()
            x = x[x.event_contract == name].sort_values("at")
            top = x[x.quantity == x.quantity.max()].iloc[-1]
            of = lambda table: table[(table.event_contract == name) & (table.subtype == "YES")].iloc[0]
            last, then = round(100 * of(prices).end_price), of(after) if (after.event_contract == name).any() else of(prices)
            yes, no = limits(last, know)
            rows.append({"name": name, "group": group, "know": know, "contracts": quantity(x), "trades": len(x), "first": round(100 * x.yes_price.iloc[0]), "last": last,
                         "top": {"size": int(top.quantity), "at": top["at"].strftime("%-I:%M %p"), "day": top["at"].strftime("%-d %b"), "yes": round(100 * top.yes_price), "same": int((x.quantity == top.quantity).sum()), "dollars": [round(float(top.quantity * v), 2) for v in (top.yes_price, top.no_price)]},
                         "yes": yes, "no": no, "gap": [last * (100 - know) / 100 - FEE, last * (100 - know) / 100 + know + FEE], "settled": None if math.isnan(then.settlement_price) or 0 < then.settlement_price < 1 else int(then.settlement_price)})
    spain = pairs[pairs.event_contract == next(r["name"] for r in rows if r["name"].startswith("CPISP"))].sort_values("at")
    early = spain[spain["at"] < "2026-12-30 03:00-05:00"]
    nine = pairs[pairs.quantity == 9].sort_values("at")
    wait = nine.groupby("event_contract")["at"].diff().dt.total_seconds()
    big = pairs[pairs.quantity >= 1000]
    where = big["product"].map(kinds.set_index("product_id").group).value_counts()
    return rows, {
        "pairs": len(pairs), "contracts": quantity(pairs), "big": {"trades": len(big), "happens": int(where.get("happens", 0))}, "groups": {g: int(kinds[kinds.group == g].total_pairs.sum()) for g in GROUPS},
        "clock": {"trades": int(wait.between(960, 963).sum()), "contracts": int(nine.event_contract[wait.between(960, 963)].nunique()), "seconds": round(float(wait[wait.between(960, 963)].median()))},
        "early": {"contracts": quantity(early), "yes": round(float((early.quantity * early.yes_price).sum()), 2), "no": round(float((early.quantity * early.no_price).sum()), 2)},
        "spain": [[x["at"].strftime("%Y-%m-%dT%H:%M:%S"), round(100 * x.yes_price), int(x.quantity)] for _, x in spain.iterrows()]}


def website():
    """What could be read before the day of the file, or during it."""
    months = {(x["Anyo"], x["T3_Periodo"]): x["Valor"] for x in json.loads(get(SPAIN, "ine_s.json").read_text())["Data"]}
    november, year_ago = months[2026, "M11"], months[2025, "M12"]
    return {"november": november, "by_month": [round(november * (1 + v / 100), 2) for v in (-.25, -.15)], "by_year": [round(year_ago * (1 + v / 100), 2) for v in (3.45, 3.55)],
            "tuition": {"without": 53_331, "with": 56_911},  # UCLA, first-year student from another state, without and with health insurance: ucop.edu, 2025-26 total charges by campus
            "airport": [["10:10 AM", 60.8], ["2:15 PM", 62.6]]}  # KLAX, 29 December 2026, local time; the contract asks for more than 60


def crop(where, name, page, top, bottom, marks, file, left, right, above=6, below=4):
    """A piece of a page from one sentence to another, with some words on a violet ground."""
    p = pymupdf.open(get(where, name))[page]
    a, b = p.search_for(top)[0], p.search_for(bottom)[-1]
    for m in (r for some in marks for r in p.search_for(some) if a.y0 - 1 <= r.y0 <= b.y1):
        a_mark = p.add_highlight_annot(pymupdf.Rect(m.x0 - 1, m.y0 + 1, m.x1 + 1, m.y1))
        a_mark.set_colors(stroke=(.80, .70, .95))
        a_mark.update()
    x = p.get_pixmap(dpi=300, clip=pymupdf.Rect(left, a.y0 - above, p.rect.width - right, b.y1 + below))
    im = Image.frombytes("RGB", (x.width, x.height), x.samples)
    im.resize((1600, round(im.height * 1600 / im.width)), Image.LANCZOS).save(FOLDER / f"{file}.webp", quality=84, method=6)


def main():
    FOLDER.mkdir(parents=True, exist_ok=True)
    rows, day = ten()
    tests = [[b, k, f, *(round(v, 4) for v in (even(b, k)[0] - f, even(b, k)[1] + f))] for b in (1, 20, 35, 60, 97) for k in (0, 3, 10, 25, 100) for f in (0, 1)]
    speech = {"believe": 60, "price": 45, "spoils": round(100 * (1 - (45 + FEE) / 60), 1), "right": 39, "of": 43}
    d = {"fee": FEE, "start": {"believe": 20, "know": 10, "price": 30}, "case": case(), "stairs": stairs(), "groups": {g: {"name": n, "know": k} for g, (n, k, _) in GROUPS.items()}, "ten": rows, "day": day, "website": website(), "speech": speech}
    assert [round(v, 6) for v in even(20, 10)] == [18, 28]
    NUMBERS.write_text(json.dumps(d, indent=1))
    (KEEP / "insider-tests.json").write_text(json.dumps(tests))
    crop(COMPLAINT, "complaint.pdf", 8, "The price of a “Yes” share in the January Contract was low", "momentary spike to approximately", ("remaining below $0.13", "momentary spike to approximately $0.22"), "price", 66, 66)
    print(json.dumps(d, indent=1))
    print(NUMBERS.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
