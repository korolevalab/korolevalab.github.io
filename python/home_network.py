"""Draws the network around Elena Márquez for the panel of Gotha on the home page, wide and for a phone.

    uv run --with playwright --with pillow python python/home_network.py

Needs a Chromium for Playwright (`playwright install chromium`), or the path of one in CHROMIUM.
The people, the companies and the ties are those of the made-up case that python/gotha_tour.py takes from a running Gotha: change them in both.
Circles are people and squares are organisations, as in Gotha. The founder stands in the middle, and every line leads away from her without crossing another.
Writes src/assets/home/gotha.webp and gotha-phone.webp.
"""
import asyncio
import io
import math
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GROUND = "#18141e"  # the panel in src/styles/global.css
AMBER, AMBER_DIM, MIST, ROSE, GREY = "#fbc173", "#ad8655", "#9aa2ff", "#ec93b6", "#8c86a3"  # amber is the accent of the logo of Gotha
PERSON, COMPANY = "person", "company"
FOUNDER = "Elena Márquez"

# name: (kind, size, colour, weight of the label: 3 the founder, 2 the find, 1 tied to her, 0 further away)
RECORDS = {
    FOUNDER: (PERSON, 19, "#e4e6ff", 3),
    "Solar Altiplano": (COMPANY, 28, AMBER, 2), "Lumbre Capital": (COMPANY, 28, AMBER, 2),
    "Universidad del Cerro": (COMPANY, 17, "#6e6a9e", 1), "Andean Energy Council": (COMPANY, 17, "#6e6a9e", 1), "Márquez Foundation": (COMPANY, 17, "#6f72d6", 1),
    "Tomás Márquez": (PERSON, 10, ROSE, 1), "Iván Robledo": (PERSON, 10, MIST, 1),
    "Andrés Quiroga": (PERSON, 9, MIST, 0), "Nora Feldmann": (PERSON, 9, MIST, 0), "Paula Santacruz": (PERSON, 9, GREY, 0),
    "Harlan Ridge": (COMPANY, 15, AMBER_DIM, 0), "Costa Grid": (COMPANY, 15, AMBER_DIM, 0), "Pampa Storage": (COMPANY, 15, AMBER_DIM, 0),
}
# from, to, colour, width, strength at both ends, then: dashed, arrow, along the circle
TIES = [
    (FOUNDER, "Andean Energy Council", GREY, 2.2, .95, .55, 0, 1, 0), ("Paula Santacruz", "Andean Energy Council", GREY, 1.3, .7, .5, 0, 1, 0),
    (FOUNDER, "Márquez Foundation", MIST, 2.4, 1, .6, 0, 1, 0), ("Tomás Márquez", "Márquez Foundation", MIST, 1.3, .7, .6, 0, 1, 1),
    (FOUNDER, "Tomás Márquez", ROSE, 2.4, .95, .75, 0, 0, 0), (FOUNDER, "Universidad del Cerro", GREY, 2.2, .95, .55, 1, 1, 0),
    ("Andrés Quiroga", "Universidad del Cerro", GREY, 1.3, .7, .5, 1, 0, 0), ("Andrés Quiroga", "Solar Altiplano", MIST, 1.3, .75, .6, 0, 1, 0),
    ("Harlan Ridge", "Solar Altiplano", AMBER, 1.3, .45, .6, 0, 1, 0), ("Costa Grid", "Solar Altiplano", AMBER, 1.3, .45, .6, 0, 1, 0),
    ("Nora Feldmann", "Lumbre Capital", MIST, 2.2, .9, .7, 0, 1, 0), ("Lumbre Capital", "Pampa Storage", AMBER, 1.3, .6, .45, 0, 1, 0),
    ("Iván Robledo", "Pampa Storage", MIST, 2.2, .9, .6, 0, 1, 0), (FOUNDER, "Iván Robledo", MIST, 2.4, 1, .7, 0, 0, 0),
    (FOUNDER, "Solar Altiplano", AMBER, 3.2, 1, 1, 0, 1, 0), (FOUNDER, "Lumbre Capital", AMBER, 3.2, 1, 1, 0, 1, 0), ("Lumbre Capital", "Solar Altiplano", AMBER, 3.2, 1, 1, 0, 1, 1),
]


def ring(centre, radius, angle):
    return centre[0] + radius * math.cos(math.radians(angle)), centre[1] + radius * math.sin(math.radians(angle))


def wide():
    """The left side stays quiet, since the text of the panel stands there."""
    c, near, far = (430, 331), 175, 300
    spots = {FOUNDER: (c, (-40, 24, "end"))}
    for name, r, angle, label in [
        ("Solar Altiplano", near, -28, (24, 37, "start")), ("Lumbre Capital", near, 28, (24, -22, "start")), ("Universidad del Cerro", near, -82, (-18, 2, "end")),
        ("Márquez Foundation", near, -132, (-19, 2, "end")), ("Tomás Márquez", near, -166, (-20, 6, "end")), ("Andean Energy Council", near, 132, (-19, -2, "end")),
        ("Iván Robledo", near, 84, (-19, 8, "end")), ("Andrés Quiroga", far, -58, (18, 6, "start")), ("Harlan Ridge", far, -40, (18, 6, "start")),
        ("Costa Grid", far, -21, (18, 6, "start")), ("Nora Feldmann", far, 19, (18, 6, "start")), ("Pampa Storage", far, 55, (18, 7, "start")), ("Paula Santacruz", far, 140, (-18, 7, "end")),
    ]:
        spots[name] = (ring(c, r, angle), label)
    return {"size": (920, 662), "scale": 2, "centre": c, "near": near, "rings": (near, far, 430), "spots": spots, "type": {3: 23, 2: 20, 1: 18, 0: 18}}


def phone():
    """Eleven of the fourteen records: the three grey ones would leave no room for the names."""
    c, near = (234, 212), 140
    spots = {
        FOUNDER: (c, (-34, -32, "end")),
        "Solar Altiplano": (ring(c, near, 55), (25, -4, "start")), "Lumbre Capital": (ring(c, near, 125), (16, 56, "start")),
        "Márquez Foundation": (ring(c, near, -64), (0, -20, "middle")), "Tomás Márquez": (ring(c, near, -20), (-14, 31, "start")), "Iván Robledo": (ring(c, near, 172), (0, -19, "middle")),
        "Andrés Quiroga": ((430, 412), (28, 29, "end")), "Harlan Ridge": ((354, 486), (0, 29, "middle")), "Costa Grid": ((264, 462), (0, 29, "middle")),
        "Nora Feldmann": ((152, 462), (0, 29, "middle")), "Pampa Storage": ((66, 408), (0, 29, "middle")),
    }
    return {"size": (468, 540), "scale": 2, "centre": c, "near": near, "rings": (near, 262), "spots": spots, "type": {3: 19, 2: 17, 1: 15.5, 0: 15.5}}


def n(value):
    return f"{value:.1f}".rstrip("0").rstrip(".")


def draw(plan, ids="n"):
    """The picture as SVG. `ids` keeps the gradients of two pictures on one page apart."""
    (width, height), (cx, cy), near, spots = plan["size"], plan["centre"], plan["near"], plan["spots"]
    at = {name: spot for name, (spot, _) in spots.items()}
    defs = [
        f'<radialGradient id="{ids}-light" gradientUnits="userSpaceOnUse" cx="{cx}" cy="{cy}" r="{near * 1.9:.0f}"><stop offset="0" stop-color="#3f38bd" stop-opacity="0.5"></stop><stop offset="0.45" stop-color="#2f2995" stop-opacity="0.18"></stop><stop offset="1" stop-color="#2f2995" stop-opacity="0"></stop></radialGradient>',
        f'<radialGradient id="{ids}-find" gradientUnits="userSpaceOnUse" cx="{cx}" cy="{cy}" r="{near}"><stop offset="0" stop-color="{AMBER}" stop-opacity="0.02"></stop><stop offset="1" stop-color="{AMBER}" stop-opacity="0.24"></stop></radialGradient>']
    out = [f'<rect width="{width}" height="{height}" fill="{GROUND}"></rect>', f'<circle cx="{cx}" cy="{cy}" r="{near * 1.9:.0f}" fill="url(#{ids}-light)"></circle>']
    out += [f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#3a3458" stroke-width="1" opacity="{o}"></circle>' for r, o in zip(plan["rings"], (.9, .6, .35))]

    def angle(name):
        return math.degrees(math.atan2(at[name][1] - cy, at[name][0] - cx))

    def gap(name):
        kind, size, *_ = RECORDS[name]
        return 37 if name == FOUNDER else size + 9 if kind == PERSON else size / 2 + 10

    dashes = ' stroke-dasharray="7 6"'
    (ax, ay), (bx, by) = (at[x] for x in ("Lumbre Capital", "Solar Altiplano"))
    out.append(f'<path d="M{cx} {cy}L{n(ax)} {n(ay)}A{near} {near} 0 0 0 {n(bx)} {n(by)}Z" fill="url(#{ids}-find)"></path>')
    for i, (a, b, colour, w, start, end, dashed, arrow, along) in enumerate(t for t in TIES if t[0] in at and t[1] in at):
        (x1, y1), (x2, y2), leave, stop = at[a], at[b], gap(a), gap(b) + (3 if arrow else 0)
        if along:
            turn = (angle(b) - angle(a) + 180) % 360 - 180
            way, last = math.copysign(1, turn), angle(a) + turn - math.copysign(math.degrees(stop / near), turn)
            p, q = ring((cx, cy), near, angle(a) + way * math.degrees(leave / near)), ring((cx, cy), near, last)
            line, ux, uy = f"M{n(p[0])} {n(p[1])}A{near} {near} 0 0 {int(way > 0)} {n(q[0])} {n(q[1])}", math.cos(math.radians(last + way * 90)), math.sin(math.radians(last + way * 90))
        else:
            length = math.hypot(x2 - x1, y2 - y1)
            ux, uy = (x2 - x1) / length, (y2 - y1) / length
            p, q = (x1 + ux * leave, y1 + uy * leave), (x2 - ux * stop, y2 - uy * stop)
            line = f"M{n(p[0])} {n(p[1])}L{n(q[0])} {n(q[1])}"
        defs.append(f'<linearGradient id="{ids}-{i}" gradientUnits="userSpaceOnUse" x1="{n(p[0])}" y1="{n(p[1])}" x2="{n(q[0])}" y2="{n(q[1])}"><stop offset="0" stop-color="{colour}" stop-opacity="{start}"></stop><stop offset="1" stop-color="{colour}" stop-opacity="{end}"></stop></linearGradient>')
        if w > 3:
            out += [f'<path d="{line}" fill="none" stroke="{colour}" stroke-width="{glow}" opacity="{o}"></path>' for glow, o in ((14, .07), (8, .12))]
        out.append(f'<path d="{line}" fill="none" stroke="url(#{ids}-{i})" stroke-width="{w}"{dashes if dashed else ""}></path>')
        if arrow:
            s = 4.2 + w * 1.05
            tip, back = (q[0] + ux * s * .9, q[1] + uy * s * .9), (q[0] - ux * s * .55, q[1] - uy * s * .55)
            out.append(f'<path d="M{n(tip[0])} {n(tip[1])}L{n(back[0] - uy * s * .62)} {n(back[1] + ux * s * .62)}L{n(back[0] + uy * s * .62)} {n(back[1] - ux * s * .62)}Z" fill="{colour}" opacity="{1 if w > 3 else .9}"></path>')
    for name, ((x, y), (dx, dy, anchor)) in spots.items():
        kind, size, colour, level = RECORDS[name]
        if level == 3:
            out += [f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#8389fe" opacity="{o}"></circle>' for r, o in ((34, .16), (26, .3))]
        if level == 2:
            out.append(f'<rect x="{n(x - size / 2 - 6)}" y="{n(y - size / 2 - 6)}" width="{size + 12}" height="{size + 12}" fill="{colour}" opacity="0.18"></rect>')
        out.append(f'<circle cx="{n(x)}" cy="{n(y)}" r="{size}" fill="{colour}"></circle>' if kind == PERSON else f'<rect x="{n(x - size / 2)}" y="{n(y - size / 2)}" width="{size}" height="{size}" fill="{colour}"></rect>')
        weight, ink = {3: (700, "#ffffff"), 2: (600, "#fbeadb"), 1: (500, "#d6d0e4"), 0: (500, "#a9a2bd")}[level]
        out.append(f'<text x="{n(x + dx)}" y="{n(y + dy)}" text-anchor="{anchor}" font-family="Manrope, sans-serif" font-size="{plan["type"][level]}" font-weight="{weight}" letter-spacing="-0.2" fill="{ink}">{name}</text>')
    return f'<defs>{"".join(defs)}</defs>{"".join(out)}'


async def main():
    from PIL import Image
    from playwright.async_api import async_playwright
    font = (ROOT / "public" / "fonts" / "manrope-latin.woff2").as_uri()
    sheet = ROOT / "src" / "assets" / "home" / "_.html"
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(executable_path=os.environ.get("CHROMIUM"))
        for name, plan in (("gotha", wide()), ("gotha-phone", phone())):
            w, h = plan["size"]
            page = await browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=plan["scale"])
            sheet.write_text(f'<style>@font-face{{font-family:Manrope;src:url({font});font-weight:400 700}}body{{margin:0}}svg{{display:block}}</style><svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{draw(plan)}</svg>')
            await page.goto(sheet.as_uri())
            await page.evaluate("document.fonts.ready")
            shot = Image.open(io.BytesIO(await page.screenshot())).convert("RGB")
            shot.save(sheet.parent / f"{name}.webp", quality=92, method=6)
            print("wrote", name, shot.size)
            await page.close()
        sheet.unlink()
        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
