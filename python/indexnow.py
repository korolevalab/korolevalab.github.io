"""Tells Bing, Yandex and the other search engines of IndexNow which pages are new. Google does not take part.

    python3 python/indexnow.py                      every page of the live sitemaps
    python3 python/indexnow.py /blog/new-post/ ...  only these pages

Run it after a publication, when the pages are live. An address may be written as in the texts of this repository: it is
opened once, and the one it leads to is announced. The key is public by design: it lies as a text file in public/
and shows the search engines that the notice comes from the owner of the site.
"""
import json
import re
import sys
import urllib.request
from pathlib import Path
from urllib.parse import urljoin, urlsplit

ROOT = Path(__file__).resolve().parent.parent
HOME = "korolevalab.com"
PROGRAMS = re.findall(r"'(\w+)'", re.search(r"PROGRAMS = \[(.*?)\]", (ROOT / "worker/hosts.js").read_text())[1])
HOSTS = [HOME, *(f"{program}.{HOME}" for program in PROGRAMS)]  # every site is announced by itself
KEY = next(p.stem for p in (ROOT / "public").glob("*.txt") if re.fullmatch(r"[0-9a-f]{32}", p.stem))


def fetch(url, data=None):
    headers = {"User-Agent": "Mozilla/5.0", "Content-Type": "application/json; charset=utf-8"}
    with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=headers), timeout=30) as answer:
        return answer.url, answer.status, answer.read().decode()


asked = [fetch(urljoin(f"https://{HOME}/", address))[0] for address in sys.argv[1:]]
if strange := [url for url in asked if urlsplit(url).netloc not in HOSTS]:
    sys.exit(f"Not a page of this site: {', '.join(strange)}")
for host in HOSTS:
    site = f"https://{host}"
    urls = [url for url in asked if urlsplit(url).netloc == host] if asked else re.findall(r"<loc>(.*?)</loc>", fetch(f"{site}/sitemap.xml")[2])
    if not urls:
        continue
    if fetch(f"{site}/{KEY}.txt")[2].strip() != KEY:
        sys.exit(f"The key is not live yet at {host}.")
    body = json.dumps({"host": host, "key": KEY, "keyLocation": f"{site}/{KEY}.txt", "urlList": urls}).encode()
    print(host, len(urls), "pages, answer", *fetch("https://api.indexnow.org/indexnow", body)[1:])
