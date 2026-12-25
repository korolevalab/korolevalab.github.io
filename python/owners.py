"""Numbers for the post on finding the owner of a company: what the open data of Ireland, Texas and British Columbia hold, and what they return for one group.

    python3 python/owners.py

Asks the open data of the three registries a few questions, about 20 seconds. The British lines of the post were read by hand on the page of the company at Companies House.
No address and no name of a person is kept.
"""
import json
import re
import time
import urllib.parse
import urllib.request
from datetime import UTC, date, datetime
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "src" / "generated" / "owners.json"
TEXAS = "https://data.texas.gov/resource/9cir-efmm.json?"
IRELAND = "https://opendata.cro.ie/api/3/action/datastore_search?resource_id=3fef41bc-b8f4-4b10-8434-ce51c29b1bba&"
CANADA = "https://orgbook.gov.bc.ca/api/v4/search/topic?"
# Words that would mark a column about the people behind a company.
PEOPLE = re.compile(r"owner|director|officer|member|shareholder|manager|partner|person", re.IGNORECASE)


def get(url, **query):
    request = urllib.request.Request(url + urllib.parse.urlencode(query), headers={"Accept": "application/json", "User-Agent": "Mozilla/5.0"})
    return json.load(urllib.request.urlopen(request, timeout=40))


def ireland(**query):
    time.sleep(10)  # the pause its robots.txt asks for
    return get(IRELAND, **query)["result"]


kinds = {r["taxpayer_organizational_type"]: int(r["n"]) for r in get(TEXAS, **{"$select": "taxpayer_organizational_type,count(*) as n", "$group": "taxpayer_organizational_type", "$limit": 99}) if "taxpayer_organizational_type" in r}
table = get("https://data.texas.gov/api/views/9cir-efmm.json")
texas = get(TEXAS, taxpayer_number="19428385678")[0]
every = ireland(limit=0)
normal = ireland(limit=0, filters='{"company_status":"Normal "}')
irish = ireland(limit=1, filters='{"company_num":483375}')["records"][0]
columns = {"texas": [c["fieldName"] for c in table["columns"]], "ireland": [f["id"] for f in every["fields"] if f["id"] != "_id"]}
canadian = []
for topic in get(CANADA, q="Electronic Arts (Canada)", inactive="any", latest="true")["results"]:
    if any(n["type"] == "entity_name" and n["text"] == "ELECTRONIC ARTS (CANADA), INC." for n in topic["names"]):
        facts = {a["type"]: a["value"] for a in topic["attributes"]}
        canadian.append({"number": topic["source_id"], "since": facts["registration_date"][:10], "active": facts["entity_status"] == "ACT", "same": any(n["type"] == "business_number" for n in topic["names"]), "fields": sorted(facts)})
assert not [c for names in [*columns.values(), *(c["fields"] for c in canadian)] for c in names if PEOPLE.search(c)], "a registry now has a column about people"
data = {
    "date": date.today().isoformat(),
    "texas": {"taxpayers": sum(kinds.values()), "llc": kinds["CL"] + kinds["CI"], "columns": len(columns["texas"]), "updated": datetime.fromtimestamp(table["rowsUpdatedAt"], UTC).date().isoformat(), "since": texas["sos_charter_date"][:10], "active": texas["sos_status_code"] == "A", "foreign": texas["taxpayer_organizational_type"] == "CF"},
    "ireland": {"companies": every["total"], "normal": normal["total"], "columns": len(columns["ireland"]), "since": irish["company_reg_date"][:10], "returned": irish["last_ar_date"][:10], "status": irish["company_status"].strip()},
    "canada": sorted(({k: v for k, v in c.items() if k != "fields"} for c in canadian), key=lambda c: c["since"]),
}
OUT.write_text(json.dumps(data, indent=1) + "\n")
print(json.dumps(data))
