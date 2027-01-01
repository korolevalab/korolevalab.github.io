"""Pictures and numbers of the post on finding a government payment in a language you don't read: one payment by a Brazilian town in the open card data, the contract behind it, the rain of 2024, and the food of a pelican in Greece.

Everything comes from open data: the Portal da Transparência (card of the civil defence, statements of January and February 2025), the register of public contracts PNCP, the ministry's manual of the card, NASA POWER, the Banco Central do Brasil, Sentinel-2 and the Greek register Diavgeia.
Needs numpy, pillow, pypdfium2 and rasterio. Run: python python/cartao.py
KEEP may name a folder for the downloads, so that the next run doesn't fetch them again. The Portal da Transparência stops programs that ask for many files and wants a person to solve a puzzle. Then fetch the two files by hand and put them into KEEP under the names that kept() gives.

The contract on PNCP has home addresses and tax numbers in it, so this script doesn't fetch it. Save the signed paper by hand as contract.pdf in KEEP. Without it the two pieces stay as they are. Only what has no private details is cut out, and the names of the mayor and of the company don't go into the numbers.
"""
import csv
import io
import json
import math
import os
import time
import zipfile
from datetime import date
from hashlib import sha1
from http.client import HTTPException
from pathlib import Path
from statistics import median
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import numpy as np
import pypdfium2
import rasterio
from PIL import Image, ImageOps
from rasterio.warp import transform
from rasterio.windows import from_bounds

ROOT = Path(__file__).resolve().parent.parent
KEEP = os.environ.get("KEEP")
FOLDER, NUMBERS = ROOT / "src/assets/cartao", ROOT / "src/generated/cartao.json"
TOWN, SPOT = "05193073000160", (-1.6205, -47.4835)
SCENE = "S2B_23MKU_20240718_0_L2A"
CARD = "https://portaldatransparencia.gov.br/download-de-dados/cpdc/"
MANUAL = "https://www.gov.br/mdr/pt-br/assuntos/protecao-e-defesa-civil/solicitacao-de-recursos-1/ManualdoCPDCAtualizacaomaiode2021.pdf"
TENDER = f"https://pncp.gov.br/api/pncp/v1/orgaos/{TOWN}/compras/2024/30"
CONTRACT = f"https://pncp.gov.br/api/pncp/v1/orgaos/{TOWN}/contratos/2025/65"
KITS = {"Food": range(1, 13), "Mattresses": [35], "Hygiene kits": range(13, 20), "Bedding kits": range(31, 35), "Cleaning kits": range(20, 31)}  # by the item's number in the tender
# Transfers of which the ministry named town, day and sum: the number in the card file, the place, the day of the ministry's note, its sum.
KNOWN = [("1AATUZ", "Feijó, Acre", "20 September 2024", 540070.00), ("1AATVK", "Tabatinga, Amazonas", "20 September 2024", 1257490.00), ("1AAULH", "Nhamundá, Amazonas", "31 October 2024", 791010.00), ("1AAUNC", "Terra Rica, Paraná", "31 October 2024", 87500.00)]


def kept(url):
    return Path(KEEP) / sha1(url.encode()).hexdigest()


def get(url):
    if KEEP and kept(url).exists():
        return kept(url).read_bytes()
    for attempt in range(4):
        try:
            raw = urlopen(Request(url, headers={"User-Agent": "pictures-for-an-article/1.0", "Accept": "*/*"}), timeout=60).read()
            if KEEP:
                kept(url).write_bytes(raw)
            return raw
        except HTTPError as error:
            if error.code in (400, 403, 404, 405) or attempt == 3:
                raise
            time.sleep(int(error.headers.get("Retry-After") or 8) + 2)
        except (OSError, HTTPException):
            if attempt == 3:
                raise
            time.sleep(4)


def save(im, name, width, quality=80):
    FOLDER.mkdir(parents=True, exist_ok=True)
    im = im.convert("RGB")
    if im.width != width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.save(FOLDER / f"{name}.webp", quality=quality, method=6)
    print(name, im.size, (FOLDER / f"{name}.webp").stat().st_size // 1024, "KB")


def statement(month):
    z = zipfile.ZipFile(io.BytesIO(get(CARD + month)))
    return list(csv.DictReader(io.TextIOWrapper(z.open(z.namelist()[0]), "latin1"), delimiter=";"))


def real(text):
    return float(text.replace(".", "").replace(",", "."))


def payments():
    """All payments in the two statements, where ours stands among them, and the heaps of the chart."""
    files = {m: statement(m) for m in ("202501", "202502")}
    ours = [(m, r) for m, rows in files.items() for r in rows if r["CÓDIGO CONVENENTE"] == TOWN]
    assert len(ours) == 1
    month, row = ours[0]
    value, everything = real(row["VALOR TRANSAÇÃO"]), [real(r["VALOR TRANSAÇÃO"]) for rows in files.values() for r in rows]
    step = 8  # heaps for each power of ten
    heap = lambda v: math.floor(math.log10(v) * step)
    paid = [v for v in everything if v >= 100]
    first, last = heap(100), heap(max(paid))
    heaps = [0] * (last - first + 1)
    for v in paid:
        heaps[heap(v) - first] += 1
    transfers = {n: [round(sum(real(r["VALOR TRANSAÇÃO"]) for rows in files.values() for r in rows if r["NÚMERO CONVÊNIO"] == n), 2), place, day, total] for n, place, day, total in KNOWN}
    assert all(a == d for a, _, _, d in transfers.values())
    dollar = json.loads(get("https://olinda.bcb.gov.br/olinda/servico/PTAX/versao/v1/odata/CotacaoDolarDia(dataCotacao=@dataCotacao)?" + urlencode({"@dataCotacao": "'01-17-2025'", "$format": "json"})))["value"][0]["cotacaoVenda"]
    months = {m: {k: sum(r["DATA TRANSAÇÃO"][3:] == k for r in rows) for k in ("11/2024", "12/2024", "01/2025")} for m, rows in files.items()}
    return {"statement": month, "day": row["DATA TRANSAÇÃO"], "value": value, "dollars": round(value / dollar), "kind": row["TRANSAÇÃO"], "transfer": row["NÚMERO CONVÊNIO"], "unit": row["NOME UNIDADE GESTORA"],
            "rows": {m: len(rows) for m, rows in files.items()}, "months": months, "all": len(everything), "rank": sum(v > value for v in everything) + 1, "median": round(median(everything)), "largest": max(everything),
            "left_out": len(everything) - len(paid), "step": step, "first": first, "heaps": heaps, "ours": heap(value) - first, "transfers": transfers}


def contract():
    """What the town ordered, in groups, and what the tender had expected."""
    tender, signed = json.loads(get(TENDER.replace("api/pncp", "api/consulta"))), json.loads(get(CONTRACT))
    items = {i["numeroItem"]: i for i in json.loads(get(TENDER + "/itens?pagina=1&tamanhoPagina=100"))}
    agreed = {n: json.loads(get(f"{TENDER}/itens/{n}/resultados"))[0] for n in items}
    groups = {name: round(sum(agreed[n]["valorTotalHomologado"] for n in numbers), 2) for name, numbers in KITS.items()}
    assert round(sum(groups.values()), 2) == signed["valorGlobal"]
    count = lambda n: int(items[n]["quantidade"])
    return {"published": tender["dataPublicacaoPncp"][:10], "expected": tender["valorTotalEstimado"], "agreed": signed["valorGlobal"], "signed": signed["dataAssinatura"], "listed": signed["dataPublicacaoPncp"][:10], "groups": groups,
            "count": {"Mattresses": count(35), "Hygiene kits": count(13), "Bedding kits": count(31), "Cleaning kits": count(21)}, "food": {"sugar": count(1), "rice": count(4), "beans": count(6), "sardines": count(12)},
            "basket": math.gcd(*(count(n) for n in KITS["Food"])), "sugar": [items[1]["valorUnitarioEstimado"], agreed[1]["valorUnitarioHomologado"]]}


def rain():
    """Rain in the town, by month, in millimetres: 2024 and the mean of 1991 to 2020."""
    d = json.loads(get("https://power.larc.nasa.gov/api/temporal/monthly/point?parameters=PRECTOTCORR_SUM,PRECTOTCORR&community=AG&longitude=-47.4834&latitude=-1.6266&start=1991&end=2025&format=JSON"))["properties"]["parameter"]["PRECTOTCORR_SUM"]
    mean = [sum(d[f"{y}{m:02}"] for y in range(1991, 2021)) / 30 for m in range(1, 13)]
    return {"year": [round(d[f"2024{m:02}"]) for m in range(1, 13)], "mean": [round(v) for v in mean]}


def pelican():
    """Every paper of 2023 in which the town of Mykonos mentions its pelican. The register answers for half a year at a time."""
    papers = {}
    for a, b in (("2023-01-01", "2023-06-29"), ("2023-06-30", "2023-12-26"), ("2023-12-27", "2023-12-31")):
        ask = f'subject:"πελεκάνου" AND organizationUid:"6200" AND issueDate:[DT({a}T00:00:00) TO DT({b}T23:59:59)]'
        for p in json.loads(get("https://diavgeia.gov.gr/luminapi/opendata/search/advanced.json?" + urlencode({"q": ask, "size": 100})))["decisions"]:
            papers[p["ada"]] = p
    paid = {p["ada"]: round(sum(s["expenseAmount"]["amount"] for s in p["extraFieldValues"]["sponsor"]), 2) for p in papers.values() if p["decisionTypeId"] == "Β.2.2"}
    return {"papers": len(papers), "payments": sorted(paid.values(), reverse=True), "sum": round(sum(paid.values()), 2), "award": [p["extraFieldValues"]["awardAmount"]["amount"] for p in papers.values() if p["decisionTypeId"] == "Δ.1"],
            "committed": [p["extraFieldValues"]["amountWithVAT"]["amount"] for p in sorted(papers.values(), key=lambda p: p["issueDate"]) if p["decisionTypeId"] == "Β.1.3"]}


def town(width=1600, across=11000, down=6600):
    tile, day = SCENE.split("_")[1:3]
    with rasterio.open(f"https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/{tile[:2]}/{tile[2]}/{tile[3:]}/{day[:4]}/{int(day[4:6])}/{SCENE}/TCI.tif") as f:
        (x,), (y,) = transform("EPSG:4326", f.crs, [SPOT[1]], [SPOT[0]])
        a = np.moveaxis(f.read(window=from_bounds(x - across / 2, y - down / 2, x + across / 2, y + down / 2, f.transform)), 0, 2)
    a = 255 * np.clip(a / 215, 0, 1) ** 0.72
    save(Image.fromarray(a.astype("uint8")), "town", width, 74)


def piece(raw, page, box, name, margin=0, width=1600):
    """A piece of a PDF, box in points from the upper left corner."""
    left, top, right, bottom = box
    scale = width / (right - left)
    im = pypdfium2.PdfDocument(raw)[page - 1].render(scale=scale).to_pil()
    im = im.crop([round(v * scale) for v in box])
    save(ImageOps.expand(im, margin, "white") if margin else im, name, width, 82)


if __name__ == "__main__":
    numbers = {"made": date.today().isoformat(), "payment": payments(), "contract": contract(), "rain": rain(), "pelican": pelican()}
    numbers["payment"]["missing"] = round(numbers["contract"]["agreed"] - numbers["payment"]["value"], 2)
    NUMBERS.write_text(json.dumps(numbers, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(numbers, ensure_ascii=False, indent=1))
    town()
    piece(get(MANUAL), 14, (30, 268, 585, 372), "manual")
    if KEEP and (Path(KEEP) / "contract.pdf").exists():
        paper = (Path(KEEP) / "contract.pdf").read_bytes()
        piece(paper, 1, (30, 445, 566, 571), "purpose", 26)
        piece(paper, 2, (30, 634.3, 515, 694.6), "items", 26)
