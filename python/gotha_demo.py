"""Copies a running Gotha with made-up records into public/gotha/demo as plain files.

    uv run --with httpx python python/gotha_demo.py http://localhost:8791

Start Gotha on a database that holds invented people and companies only: every page it links is copied.
Forms, edits, pages of its own work and pages that are empty without real records are left out. `gotha_demo_files`
holds the strip above the copy and the script that shows a finished example when somebody starts a search. The maps
need the network once: the world from the satellite is copied as far as TILES, closer up the same squares grow.
"""
import json
import re
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor
from html import unescape
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit

import httpx

SOURCE = sys.argv[1].rstrip("/")
HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "public" / "gotha" / "demo"
BASE = "/gotha/demo"
START = ["/reports/8", "/", "/people", "/organizations", "/graph", "/map", "/links", "/review", "/reports", "/lookups/19", "/investigations/20", "/research"]
LEFT_OUT = re.compile(r"/(new|edit|merge|history|wikidata|markdown|file)\b|^/(runs|copies|documents|sources|updates|relationships|pictures|captures|cases|check-mail|check-picture|shadow|export|find|notifications|profile|property|assets)\b|^/entities/\d+/(assets|pictures|posts|evidence)\b|status=|view=all")
TILES = 4  # 340 squares, 2.4 MB
web = httpx.Client(base_url=SOURCE, timeout=20)


def folder(address):
    """/people?country=AR becomes people/country-ar/."""
    url = urlsplit(unescape(address))
    query = "".join(f"{re.sub(r'[^a-z0-9]+', '-', f'{k} {v}'.lower()).strip('-')}/" for k, v in parse_qsl(url.query))
    return f"{url.path.strip('/')}/{query}".lstrip("/")


def links(page):
    return {unescape(x).split("#")[0] for x in re.findall(r'href="(/[^"]*)"', page) if not x.startswith("/static/")} - {""}


pages, assets, waiting = {}, set(), list(START)
while waiting:
    address = waiting.pop(0)
    if address in pages or LEFT_OUT.search(address) or address.count("=") > 1:  # one filter at a time
        continue
    answer = web.get(address)
    if answer.status_code != 200 or "text/html" not in answer.headers["content-type"]:
        continue
    pages[address] = answer.text
    assets |= set(re.findall(r'(?:src|href)="(/static/[^"?]+)', answer.text))
    waiting += sorted(links(answer.text))

if OUT.exists():
    shutil.rmtree(OUT)


def nearest(address):
    """The page itself or, if two filters met, the page with one of them."""
    path, _, query = address.partition("?")
    parts = [x for x in query.split("&") if x and not x.endswith("=")]
    return next((x for x in [address, *(f"{path}?{part}" for part in reversed(parts)), path] if x in pages), None)


def moved(match):
    name, address = match[1], unescape(match[2])
    if address.startswith("/static/"):
        return f'{name}="{BASE}{address}"'
    if address == "/sources":  # the program's own page is about keys; the site lists the sources
        return f'{name}="/gotha/sources/"'
    page, _, part = address.partition("#")
    if name == "href" and (LEFT_OUT.search(page) and page.partition("?")[0] not in pages or not nearest(page)):
        return "data-off"
    near = nearest(page)
    if part and f'id="{part}"' not in pages.get(near, ""):  # a finding stands on the page of its search
        near = next((x for x in pages if x.startswith(page.partition("?")[0]) and f'id="{part}"' in pages[x]), near)
    return f'{name}="{BASE}/{folder(near)}{"#" + part if part else ""}"' if name == "href" else f'{name}="{BASE}{address}"'


def satellite(match):
    """Of all maps the copy has the one from the satellite: its licence lets everybody pass it on (EOX, CC BY 4.0)."""
    return match[1] + json.dumps({"satellite": json.loads(match[2])["satellite"] | {"to": TILES}}) + match[3]


def keep(address, name=None):
    file = OUT / (name or address).strip("/")
    file.parent.mkdir(parents=True, exist_ok=True)
    content = web.get(address).raise_for_status().content
    if address.endswith("/real-map.js"):
        own = b"`/tiles/${key}`"
        assert content.count(own) == 1, "Gotha asks for its maps in another way now"
        content = content.replace(own, f'"{BASE}/tiles/" + key + ".jpg"'.encode())
    file.write_bytes(content)


for address, page in pages.items():
    page = re.sub(r'\b(href|src)="(/[^"]*)"', moved, page)
    page = re.sub(r'"(/entities/\d+)"', lambda m: f'"{BASE}{m[1]}/"', page)
    page = re.sub(r'(id="map-sources">)(.*?)(</script>)', satellite, page, flags=re.S)
    page = page.replace("<head>", f'<head>\n  <meta name="robots" content="noindex">\n  <script src="{BASE}/demo.js"></script>', 1).replace("</head>", f'  <link rel="stylesheet" href="{BASE}/demo.css">\n</head>', 1)
    file = OUT / folder(address) / "index.html"
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(page)

for address in [*assets, "/static/data/countries-50m.json", "/map/cities.json"]:
    keep(address)
squares = [f"/tiles/satellite/{z}/{x}/{y}" for z in range(1, TILES + 1) for x in range(2**z) for y in range(2**z)]
with ThreadPoolExecutor(4) as pool:
    list(pool.map(lambda square: keep(square, square + ".jpg"), squares))

records = sorted({int(x) for x in re.findall(r"/entities/(\d+)", " ".join(pages))})
names = {}
for number in records:
    if f"/entities/{number}" in pages:
        heading = re.search(r"<h1[^>]*>(.*?)</h1>", pages[f"/entities/{number}"], re.S)[1]
        heading = re.sub(r'<span class="badge.*?</span>', "", heading, flags=re.S)  # "Active" is no part of the name
        name = re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", "", heading))).strip()
        found = [x for x in web.get("/entities/suggest", params={"q": name}).json() if x["id"] == number]
        names[number] = found[0] if found else {"id": number, "name": name}
    answer = web.get(f"/map/{number}/connections.json")
    if answer.status_code == 200:
        file = OUT / "map" / str(number) / "connections.json"
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(re.sub(r'"(/entities/\d+)"', lambda m: f'"{BASE}{m[1]}/"', answer.text))
paths = {}
for a in names:
    for b in names:
        if a != b:
            answer = web.get("/graph/path.json", params={"from": a, "to": b})
            if answer.status_code == 200:
                paths[f"{a}-{b}"] = answer.json()
count = web.get("/links/count")
(OUT / "demo.json").write_text(json.dumps({
    "pages": {a: folder(a) for a in pages}, "records": list(names.values()), "paths": paths, "links": count.json() if count.status_code == 200 else {"count": 0}}, separators=(",", ":"), ensure_ascii=False))
for name in ("demo.css", "demo.js"):
    shutil.copy(HERE / "gotha_demo_files" / name, OUT / name)
size = sum(f.stat().st_size for f in OUT.rglob("*") if f.is_file())
print(len(pages), "pages,", len(names), "records,", len(paths), "paths,", round(size / 1e6, 1), "MB")
print(sorted(pages)[:200])
