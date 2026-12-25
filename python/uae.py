"""Numbers for the post on checking a company in the UAE: which registers the UAE companies in the global LEI index name, and how many are on sanctions lists.

    python3 python/uae.py <folder with the sanctions lists that Gotha has downloaded>

The LEI index is open data (CC0) and is asked about page by page, which takes about a minute.
"""
import json
import sys
import time
import urllib.parse
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "src" / "generated" / "uae.json"
API = "https://api.gleif.org/api/v1/"
# The name to print for the registers that most companies name. RA999999 and RA888888 mean that no register was given.
NAMES = {"RA000752": "National Economic Register", "RA000573": "Dubai mainland (DET)", "RA000715": "DMCC", "RA000660": "DIFC", "RA000569": "ADGM", "RA000578": "RAKEZ",
         "RA000568": "Abu Dhabi mainland (ADDED)", "RA001030": "Dubai Silicon Oasis", "RA000570": "Ajman Free Zone", "RA001049": "Meydan Free Zone"}
NONE = {"RA999999", "RA888888", None}


def get(path):
    for wait in (4, 8, 0):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(API + path, headers={"Accept": "application/vnd.api+json", "User-Agent": "Mozilla/5.0"}), timeout=40))
        except OSError:
            if not wait:
                raise
            time.sleep(wait)


def page(n):
    return get("lei-records?" + urllib.parse.urlencode({"filter[entity.legalAddress.country]": "AE", "page[size]": 200, "page[number]": n}))


first = page(1)
with ThreadPoolExecutor(3) as ex:
    pages = [first, *ex.map(page, range(2, first["meta"]["pagination"]["lastPage"] + 1))]
rows = [r for p in pages for r in p["data"] if r["attributes"]["registration"]["status"] in ("ISSUED", "LAPSED")]
named = Counter((r["attributes"]["entity"]["registeredAt"] or {}).get("id") for r in rows)
local = {a["id"] for p in range(1, 9) for a in get(f"registration-authorities?page[size]=200&page[number]={p}")["data"] if any(j.get("countryCode") == "AE" or j.get("country") == "United Arab Emirates" for j in a["attributes"]["jurisdictions"])}
lists = {}
for key in ("us", "uk", "eu", "us_trade"):
    d = json.loads((Path(sys.argv[1]) / f"{key}.json").read_text())
    lists[key] = {"date": d["fetched"][:10], "n": sum("AE" in e["countries"] and e["type"] != "person" for e in d["entries"])}
data = {
    "date": first["meta"]["goldenCopy"]["publishDate"][:10], "companies": len(rows), "lapsed": sum(r["attributes"]["registration"]["status"] == "LAPSED" for r in rows),
    "registers": len(local & set(named)), "none": sum(named[k] for k in NONE), "top": [[NAMES[k], named[k]] for k in sorted(NAMES, key=lambda k: -named[k])],
    "parent": sum("lei-record" in r["relationships"].get("direct-parent", {}).get("links", {}) for r in rows), "lists": lists,
}
assert [k for k, _ in named.most_common(12) if k not in NONE][:10] == sorted(NAMES, key=lambda k: -named[k]), "NAMES no longer holds the ten largest registers"
OUT.write_text(json.dumps(data, indent=1) + "\n")
print(json.dumps(data))
