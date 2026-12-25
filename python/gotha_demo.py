"""Copies a running Gotha with made-up records into public/gotha/demo as plain files.

    uv run --with httpx python python/gotha_demo.py http://localhost:8791

Start Gotha on a database that holds invented people and companies only: every page it links is copied.
Forms, edits and pages of its own work are left out; `demo.js` says so when somebody tries them.
"""
import json
import re
import shutil
import sys
from html import unescape
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit

import httpx

SOURCE = sys.argv[1].rstrip("/")
OUT = Path(__file__).resolve().parent.parent / "public" / "gotha" / "demo"
BASE = "/gotha/demo"
START = ["/reports/8", "/", "/people", "/organizations", "/graph", "/map", "/links", "/review", "/reports", "/lookups/19", "/investigations/20", "/research"]
LEFT_OUT = re.compile(r"/(new|edit|merge|history|wikidata|markdown|file)\b|^/(runs|copies|documents|sources|updates|relationships|pictures)\b|status=|view=all")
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


def moved(match):
    name, address = match[1], unescape(match[2])
    if address.startswith("/static/"):
        return f'{name}="{BASE}{address}"'
    page, _, part = address.partition("#")
    if name in ("href", "src") and page in pages:
        return f'{name}="{BASE}/{folder(page)}{"#" + part if part else ""}"'
    return f'{name}="#" data-off' if name == "href" else f'{name}="{BASE}{address}"'


for address, page in pages.items():
    page = re.sub(r'\b(href|src)="(/[^"]*)"', moved, page)
    page = re.sub(r'"(/entities/\d+)"', lambda m: f'"{BASE}{m[1]}/"', page)
    page = page.replace("<head>", f'<head>\n  <meta name="robots" content="noindex">\n  <script src="{BASE}/demo.js"></script>\n  <link rel="stylesheet" href="{BASE}/demo.css">', 1)
    file = OUT / folder(address) / "index.html"
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(page)

assets.add("/static/data/countries-50m.json")
for address in assets:
    file = OUT / address.strip("/")
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_bytes(web.get(address).raise_for_status().content)

records = sorted({int(x) for x in re.findall(r"/entities/(\d+)", " ".join(pages))})
names = {}
for number in records:
    if f"/entities/{number}" in pages:
        heading = re.search(r"<h1[^>]*>(.*?)</h1>", pages[f"/entities/{number}"], re.S)[1]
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
(OUT / "demo.css").write_text("""\
.demo-bar { position: fixed; z-index: 50; left: 50%; bottom: 18px; transform: translateX(-50%); display: flex; align-items: center; gap: 14px; width: max-content; max-width: calc(100vw - 24px); padding: 10px 10px 10px 18px; border-radius: 12px; background: #fff; color: #17131f; font: 600 14px/1.35 inherit; box-shadow: 0 10px 40px rgba(0, 0, 0, .5); }
.demo-bar a { flex: none; padding: 8px 14px; border-radius: 8px; background: #5b2da3; color: #fff; text-decoration: none; }
main { padding-bottom: 90px !important; }
@media print { .demo-bar { display: none; } }
""")
(OUT / "demo.js").write_text("""\
// The pages of this demo are a copy of the program. This file answers for the parts that need the program itself.
(() => {
  const base = "%s";
  const data = fetch(`${base}/demo.json`).then(answer => answer.json());
  const ask = window.fetch.bind(window);
  const json = value => new Response(JSON.stringify(value), {headers: {"Content-Type": "application/json"}});
  window.fetch = async (address, options) => {
    const url = new URL(address, location.href);
    if (url.origin !== location.origin || url.pathname.startsWith(`${base}/`)) return ask(address, options);
    const known = await data;
    if (url.pathname === "/entities/suggest") {
      const words = (url.searchParams.get("q") || "").toLowerCase();
      return json(known.records.filter(record => record.name.toLowerCase().includes(words)));
    }
    if (url.pathname === "/graph/path.json") {
      const number = name => { const words = url.searchParams.get(name) || ""; return (words.match(/#?(\\d+)\\]?$/) || known.records.map(x => [x.name, x.id]).find(x => x[0].toLowerCase() === words.toLowerCase()) || [])[1]; };
      const found = known.paths[`${number("from")}-${number("to")}`];
      return found ? json(found) : new Response("{}", {status: 404});
    }
    if (url.pathname === "/links/count") return json(known.links);
    return ask(base + url.pathname, options);
  };
  let bar, text, timer;
  const usual = "A demo with invented people and companies";
  function say(words) {
    text.textContent = words;
    clearTimeout(timer);
    timer = setTimeout(() => { text.textContent = usual; }, 4000);
  }
  document.addEventListener("submit", event => {
    if (event.target.method === "dialog" || (event.target.elements.from && event.target.elements.to)) return;
    event.preventDefault();
    event.stopImmediatePropagation();
    say("The program does this. The demo saves and searches nothing.");
  }, true);
  document.addEventListener("click", async event => {
    const link = event.target.closest("a[href]");
    if (!link) return;
    const address = link.getAttribute("href");
    if (link.hasAttribute("data-off")) { event.preventDefault(); say("This page is not part of the demo."); return; }
    if (!address.startsWith("/") || address.startsWith(`${base}/`) || link.closest(".demo-bar")) {
      if (/^https?:/.test(address)) { event.preventDefault(); say("Links to invented pages lead nowhere."); }
      return;
    }
    event.preventDefault();
    const page = (await data).pages[address];
    if (page === undefined) say("This page is not part of the demo.");
    else location.href = `${base}/${page}`;
  }, true);
  document.addEventListener("DOMContentLoaded", () => {
    bar = document.createElement("div");
    bar.className = "demo-bar";
    text = document.createElement("span");
    text.setAttribute("role", "status");
    text.textContent = usual;
    const back = document.createElement("a");
    back.href = "/gotha/";
    back.textContent = "About Gotha";
    bar.append(text, back);
    document.body.append(bar);
  });
})();
""" % BASE)
size = sum(f.stat().st_size for f in OUT.rglob("*") if f.is_file())
print(len(pages), "pages,", len(names), "records,", len(paths), "paths,", round(size / 1e6, 1), "MB")
print(sorted(pages)[:200])
