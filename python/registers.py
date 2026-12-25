"""Numbers for the post on beneficial ownership registers by country: where the owners in Latvia's open register live.

    python3 python/registers.py

Latvia publishes the whole register as open data (CC0) and updates it every day. It is counted on the server of data.gov.lv, no names are fetched.
"""
import datetime as dt
import json
import urllib.parse
import urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "src" / "generated" / "registers.json"
API = "https://data.gov.lv/dati/lv/api/3/action/datastore_search_sql?"
OWNERS, COMPANIES = '"20a9b26d-d056-4dbb-ae18-9ff23c87bdee"', '"25e80bf3-f107-4ab4-89ef-251b5b9374e9"'
# Members of the EU whose own register shows owners without asking for a reason, on 25 December 2026. Croatia wants an electronic ID.
OPEN = {"LV", "EE", "PL", "BG", "HR"}
EU = set("AT BE BG CY CZ DE DK EE ES FI FR GR HR HU IE IT LT LU LV MT NL PL PT RO SE SI SK".split())
NAMES = {"LT": "Lithuania", "DE": "Germany", "SE": "Sweden", "DK": "Denmark", "IT": "Italy", "FI": "Finland", "NL": "Netherlands", "CY": "Cyprus", "FR": "France", "ES": "Spain", "AT": "Austria", "RO": "Romania", "BE": "Belgium"}


def ask(sql):
    q = urllib.request.Request(API + urllib.parse.urlencode({"sql": sql}), headers={"User-Agent": "Mozilla/5.0"})
    return json.load(urllib.request.urlopen(q, timeout=40))["result"]["records"]


firms = "count(DISTINCT legal_entity_registration_number)"
every = ask(f"SELECT count(*) AS n, {firms} AS firms, max(registered_on) AS last FROM {OWNERS}")[0]
abroad = ask(f"SELECT count(*) AS n, {firms} AS firms FROM {OWNERS} WHERE residence NOT IN ('LV', '')")[0]
born = ask(f"SELECT count(*) AS n FROM {OWNERS} WHERE residence NOT IN ('LV', '') AND length(birth_date::text) > 0")[0]["n"]
places = {r["residence"]: r for r in ask(f"SELECT residence, count(*) AS n, {firms} AS firms FROM {OWNERS} GROUP BY residence")}
shut = ",".join(f"'{c}'" for c in sorted(EU - OPEN))
closed = ask(f"SELECT count(*) AS n, {firms} AS firms FROM {OWNERS} WHERE residence IN ({shut})")[0]
named = ask(f"SELECT count(*) AS n, count(o.r) AS owner FROM {COMPANIES} c LEFT JOIN (SELECT DISTINCT legal_entity_registration_number AS r FROM {OWNERS}) o "
            "ON o.r::text = c.regcode::text WHERE c.closed = ' ' AND c.type = 'SIA'")[0]
top = sorted((c for c in EU - OPEN if c in places), key=lambda c: -places[c]["n"])[:8]
assert closed["n"] == sum(places[c]["n"] for c in EU - OPEN if c in places)
data = {
    "date": dt.date.today().isoformat(), "last": every["last"][:10], "owners": every["n"], "firms": every["firms"], "abroad": abroad, "born": born, "closed": closed,
    "limited": {"active": named["n"], "with_owner": named["owner"]},
    "places": [[NAMES[c], places[c]["n"], places[c]["firms"]] for c in top],
}
OUT.write_text(json.dumps(data, indent=1) + "\n")
print(json.dumps(data))
