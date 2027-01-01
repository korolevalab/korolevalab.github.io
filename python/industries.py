"""Pictures of the pages under /gotha/industries/: small ones for the cards, pieces of photos, two papers with violet marks, and the map of the demo.

    uv run --with pillow python python/industries.py
    uv run --with pillow --with playwright python python/industries.py --map http://gotha.localhost:4471    the map, from a local copy of the site (README, Addresses)

Everything is cut from pictures that the lessons already hold in src/assets; where they come from stands in the README beside each folder and on the page beside the picture.
"""
import argparse
import io
import os
from pathlib import Path

from PIL import Image

ASSETS = Path(__file__).resolve().parents[1] / "src" / "assets"
OUT = ASSETS / "industries"
LILAC = (222, 205, 244)  # the marks of the other lessons

# name: the picture it comes from, and the left, top, right and bottom edge in parts of it
CUTS = {
    "card-government": ("cartao/town", (0.20, 0.0, 0.89, 0.719)),
    "card-defence": ("pad/large", (0.145, 0.12, 0.885, 0.953)),
    "card-police": ("hull/rotterdam", (0.13, 0.27, 0.65, 0.945)),
    "card-cyber": ("domain/caption", (0.0, 0.0, 1.0, 0.836)),
    "card-banking": ("half/refinery", (0.20, 0.0, 0.90, 0.745)),
    "card-insurance": ("suez/ship", (0.32, 0.33, 0.68, 0.68)),
    "chip": ("abroad/board", (0.0, 0.0, 0.475, 1.0)),
    "nijmegen": ("abroad/nijmegen", (0.20, 0.0, 0.95, 1.0)),
    "hongkong": ("abroad/hongkong", (0.06, 0.0, 0.81, 1.0)),
    "door": ("shelton/street", (0.612, 0.0, 1.0, 1.0)),
    "pad": ("pad/large", (0.0, 0.0, 1.0, 1.0)),
}
MARKED = {"certificates": "domain/list", "opinion": "keep/opinion"}


def read(name):
    return Image.open(ASSETS / f"{name}.webp").convert("RGB")


def save(image, name, quality=86):
    OUT.mkdir(exist_ok=True)
    image.save(OUT / f"{name}.webp", quality=quality, method=6)
    print(name, image.size)


def cut(source, box):
    image = read(source)
    left, top, right, bottom = (round(part * side) for part, side in zip(box, image.size * 2))
    return image.crop((left, top, right, bottom))


def violet(image):
    """Yellow marker becomes lilac. Ink stays ink: every pixel is divided by the yellow under it and multiplied by the lilac."""
    pixels = image.load()
    yellow = max(image.getcolors(image.width * image.height), key=lambda c: c[0] if c[1][0] - c[1][2] > 90 else 0)[1]
    for y in range(image.height):
        for x in range(image.width):
            r, g, b = pixels[x, y]
            if r - b > 24 and g - b > 8:  # paper and ink are grey, links are blue or green
                part = min(1, (r - b) / max(1, (yellow[0] - yellow[2]) * r / yellow[0]))  # how much of the marker lies here, at the soft edges
                under = [255 + (c - 255) * part for c in yellow]
                over = [255 + (c - 255) * part for c in LILAC]
                pixels[x, y] = tuple(min(255, round(v / u * o)) for v, u, o in zip((r, g, b), under, over))
    return image


def map_of_demo(base):
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get("CHROMIUM"))
        for name, size in (("map", (1280, 764)), ("map-phone", (390, 620))):
            page = browser.new_page(viewport={"width": size[0], "height": size[1]}, device_scale_factor=2, color_scheme="light", reduced_motion="reduce", locale="en-US")
            page.goto(f"{base}/demo/map/show-organizations/")
            page.wait_for_timeout(2500)
            image = Image.open(io.BytesIO(page.screenshot())).convert("RGB")
            bar = round(page.evaluate("Math.max(0, ...[...document.querySelectorAll('body *')].filter((x) => x.textContent.includes('Request access') && x.getBoundingClientRect().height < 80).map((x) => x.getBoundingClientRect().bottom))") * 2)
            save(image.crop((0, bar, image.width, image.height)), name)
        browser.close()


if __name__ == "__main__":
    ask = argparse.ArgumentParser()
    ask.add_argument("--map")
    where = ask.parse_args().map
    if where:
        map_of_demo(where)
    else:
        for name, (source, box) in CUTS.items():
            image = cut(source, box)
            if name == "pad":
                image = image.resize((1600, 888), Image.LANCZOS)
            if name == "card-cyber":  # a page needs air above its first line
                page = Image.new("RGB", (round(image.width * 1.06), round(image.width * 1.06 / 1.6)), "white")
                page.paste(image, ((page.width - image.width) // 2, page.height - image.height))
                image = page
            if name.startswith("card-"):
                image = image.resize((800, 500), Image.LANCZOS)
            save(image, name)
        for name, source in MARKED.items():
            save(violet(read(source)), name, 90)
