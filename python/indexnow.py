"""Tells Bing, Yandex and the other search engines of IndexNow which pages are new. Google does not take part.

    python3 python/indexnow.py                      every page of the live sitemap
    python3 python/indexnow.py /blog/new-post/ ...  only these pages

Run it after a publication, when the pages are live. The key is public by design: it lies as a text file in public/
and shows the search engines that the notice comes from the owner of the site.
"""
import json
import re
import sys
import urllib.request
from pathlib import Path

HOST = "korolevalab.com"
KEY = next(p.stem for p in (Path(__file__).resolve().parent.parent / "public").glob("*.txt") if re.fullmatch(r"[0-9a-f]{32}", p.stem))


def fetch(url, data=None):
    headers = {"User-Agent": "Mozilla/5.0", "Content-Type": "application/json; charset=utf-8"}
    with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=headers), timeout=30) as answer:
        return answer.status, answer.read().decode()


if fetch(f"https://{HOST}/{KEY}.txt")[1].strip() != KEY:
    sys.exit("The key is not live yet.")
urls = [f"https://{HOST}{path}" for path in sys.argv[1:]] or re.findall(r"<loc>(.*?)</loc>", fetch(f"https://{HOST}/sitemap.xml")[1])
body = json.dumps({"host": HOST, "key": KEY, "keyLocation": f"https://{HOST}/{KEY}.txt", "urlList": urls}).encode()
print(len(urls), "pages, answer", *fetch("https://api.indexnow.org/indexnow", body))
