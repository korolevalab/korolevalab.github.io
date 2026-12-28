"""Takes the screens of the two tours on /gotha/ from a running Gotha with made-up records, wide and for a phone.

    CHROMIUM=<path> LETTER=<file> uv run --with playwright --with pillow python python/gotha_tour.py http://localhost:8791

The second tour asks about a username, two accounts and a letter: that Gotha has to run on a made-up web too, or it asks real sites about a made-up name.
LETTER is the file of the letter. Names behind the address take only these steps. Writes src/assets/tour/*.webp and src/data/tour.json, the part of each
screen that the step is about, in percent.
"""
import asyncio
import io
import json
import os
import sys
from pathlib import Path

from PIL import Image
from playwright.async_api import async_playwright

SITE = sys.argv[1].rstrip("/")
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "src" / "assets" / "tour"
WIDE, PHONE = (1280, 740), (390, 500)
NAME = "emarquezexample"
# Where the records of the network stand: the founder above, the company and its investor below her, the others around them.
PLACES = {"Elena Márquez": (330, 110), "Lumbre Capital": (170, 330), "Solar Altiplano": (470, 330), "Nora Feldmann": (75, 215), "Pampa Storage": (160, 475),
          "Iván Robledo": (315, 500), "Costa Grid": (430, 495), "Harlan Ridge": (560, 470), "Andrés Quiroga": (600, 365), "Universidad del Cerro": (590, 235),
          "Tomás Márquez": (600, 130), "Márquez Foundation": (500, 45), "Andean Energy Council": (185, 60), "Paula Santacruz": (70, 95), "Grace Harlan": (620, 520)}
# The same people closer together, for the narrow picture of a phone.
NEAR = {"Elena Márquez": (305, 125), "Lumbre Capital": (185, 330), "Solar Altiplano": (420, 330), "Nora Feldmann": (125, 240), "Pampa Storage": (150, 455),
        "Iván Robledo": (285, 510), "Costa Grid": (395, 500), "Harlan Ridge": (485, 460), "Andrés Quiroga": (480, 395), "Universidad del Cerro": (462, 235),
        "Tomás Márquez": (478, 150), "Márquez Foundation": (455, 60), "Andean Energy Council": (165, 60), "Paula Santacruz": (125, 150), "Grace Harlan": (485, 540)}
NODE = """n => { const r = [...document.querySelectorAll('#graph .graph-node')].find(g => g.querySelector('text').textContent === n).querySelector('.shape').getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; }"""
BLOCK = """title => { const h = [...document.querySelectorAll('main h2')].find(x => x.textContent.trim().startsWith(title)); return h.closest('section') || h.parentElement; }"""


async def typed(page, words):
    """The one box, after it has said what it takes the words for."""
    await page.goto(SITE + "/")
    await page.locator(".ask textarea").fill(words)
    await page.locator(".ask-says strong").first.wait_for()
    await page.wait_for_timeout(400)


async def ask(page):
    await typed(page, "Solar Altiplano SpA")
    return await page.evaluate_handle("document.querySelector('.ask')")


async def dig(page):
    await page.goto(SITE + "/reports/8")
    return await page.evaluate_handle(BLOCK, "Worth attention")


async def connect(page, places=PLACES):
    await page.goto(SITE + "/graph?center=1&depth=2")
    await page.wait_for_timeout(900)
    graph = page.locator("#graph")
    await page.mouse.move(*[(await graph.bounding_box())[k] + 300 for k in ("x", "y")])
    await page.mouse.wheel(0, -160)
    await page.wait_for_timeout(300)
    await graph.evaluate("(g, y) => scrollBy(0, g.getBoundingClientRect().top - y)", 110)
    await page.wait_for_timeout(200)
    box = await graph.bounding_box()
    shown = await page.evaluate("[...document.querySelectorAll('#graph .graph-node text')].map(t => t.textContent)")
    for name in shown:  # a record stays where it is dragged to
        x, y = places[name]
        await page.evaluate("n => { const g = [...document.querySelectorAll('#graph .graph-node')].find(g => g.querySelector('text').textContent === n); g.parentNode.append(g); }", name)
        await page.mouse.move(*await page.evaluate(NODE, name))
        await page.mouse.down()
        await page.mouse.move(box["x"] + x, box["y"] + y, steps=2)
        await page.mouse.up()
    await page.mouse.move(5, 5)
    await page.wait_for_timeout(500)
    return [box["x"] + 100, box["y"] + 80, 445, 295]


async def suspect(page):
    await page.goto(SITE + "/entities/2/security")
    return await page.evaluate_handle(BLOCK, "Domains that look like it")


async def prove(page):
    await page.goto(SITE + "/reports/8")
    return await page.evaluate_handle(BLOCK, "Sources")


async def checked(page, words, until):
    await typed(page, words)
    await page.locator(".ask button[type=submit]", has_text="Search").first.click()
    await page.wait_for_url("**/lookups/*")
    await page.locator("main h2", has_text=until).first.wait_for()


async def around(page, first, last, top):
    """The part from one element to another, after the page was moved so that it begins at `top`."""
    await page.evaluate("([a, y]) => scrollBy(0, document.querySelector(a).getBoundingClientRect().top - y)", [first, top])
    await page.wait_for_timeout(300)
    x, y, w, b = await page.evaluate("""([a, b]) => { const r = document.querySelector(a).getBoundingClientRect(), l = [...document.querySelectorAll(b)].pop().getBoundingClientRect();
      return [Math.min(r.x, l.x), r.y, Math.max(r.width, l.width), l.bottom]; }""", [first, last])
    height = page.viewport_size["height"]
    return [x - 16, y - 12, w + 32, min(b, height + 20) - y + 18]


async def who(page):
    await checked(page, NAME, "Nobody has it on")
    return await around(page, ".circle", ".circle", 24 if page.viewport_size["width"] == PHONE[0] else 160)


async def owner(page):
    await checked(page, f"https://github.com/{NAME} https://x.com/{NAME}", "Cannot be copied")
    await page.evaluate("[...document.querySelectorAll('main h2')].find(h => h.textContent.trim() === 'Cannot be copied').parentElement.id = 'proof'")
    return await around(page, "#proof", "#proof", 24 if page.viewport_size["width"] == PHONE[0] else 250)


async def past(page):
    await page.goto(SITE + "/entities/1/posts")
    await page.evaluate("""() => { const rows = [...document.querySelectorAll('main .row')].filter(r => /Analyst at Harlan Ridge/.test(r.textContent)); rows[0].id = 'then'; }""")
    return await around(page, "#then", "#then", 24 if page.viewport_size["width"] == PHONE[0] else 440)


async def letter(page):
    await page.goto(SITE + "/check-mail")
    await page.locator("input[name=letter]").set_input_files(os.environ["LETTER"])
    await page.locator(".picture-form button").click()
    await page.locator(".mail-verdict").wait_for()
    return await around(page, ".mail-verdict", ".mail-verdict + .home-block", 24 if page.viewport_size["width"] == PHONE[0] else 190)


def keep(shot, name):
    Image.open(io.BytesIO(shot)).convert("RGB").save(OUT / f"{name}.webp", quality=92, method=6)


async def take(browser, name, step, size, focus):
    page = await browser.new_page(viewport={"width": size[0], "height": size[1]}, device_scale_factor=2, color_scheme="dark")
    page.set_default_timeout(8000)
    part, phone = await step(page), size is PHONE
    if not isinstance(part, list):
        if name != "ask":
            await part.evaluate("(e, y) => scrollBy(0, e.getBoundingClientRect().top - y)", 24 if phone else 210)
            await page.wait_for_timeout(300)
        x, y, w, h = await part.evaluate("e => { const r = e.getBoundingClientRect(); return [r.x, r.y, r.width, r.height]; }")
        part = [x - 8, y - 8, w + 16, h + 16] if name == "ask" else [x - 16, y - 14, w + 32, min(h, size[1] - y - 24) + 28]
    await page.evaluate("document.activeElement?.blur(); getSelection().removeAllRanges()")
    keep(await page.screenshot(), name + ("-phone" if phone else ""))
    if not phone:
        focus[name] = [round(100 * v / size[i % 2], 2) for i, v in enumerate(part)]
    await page.close()


async def narrow(browser):
    """A phone gets the network itself, without the lists around it."""
    page = await browser.new_page(viewport={"width": WIDE[0], "height": WIDE[1]}, device_scale_factor=2, color_scheme="dark")
    x, y, *_ = await connect(page, NEAR)
    await page.evaluate("getSelection().removeAllRanges()")
    keep(await page.screenshot(clip={"x": x - 30, "y": y - 70, "width": 468, "height": 600}), "connect-phone")
    await page.close()


async def home(browser):
    """The network alone, for the panel on the home page: its left side is quiet, since the text stands there."""
    places = {"Elena Márquez": (335, 150), "Lumbre Capital": (185, 275), "Solar Altiplano": (450, 290), "Nora Feldmann": (85, 170), "Pampa Storage": (125, 390),
              "Iván Robledo": (290, 395), "Costa Grid": (415, 405), "Harlan Ridge": (540, 400), "Andrés Quiroga": (555, 315), "Universidad del Cerro": (545, 215),
              "Tomás Márquez": (555, 125), "Márquez Foundation": (480, 45), "Andean Energy Council": (225, 50), "Paula Santacruz": (95, 75), "Grace Harlan": (600, 440)}
    page = await browser.new_page(viewport={"width": WIDE[0], "height": WIDE[1]}, device_scale_factor=3, color_scheme="dark")
    x, y, *_ = await connect(page, places)
    await page.evaluate("getSelection().removeAllRanges()")
    shot = await page.screenshot(clip={"x": x - 100 + 8, "y": y - 80 + 8, "width": 620, "height": 446})
    Image.open(io.BytesIO(shot)).convert("RGB").save(ROOT / "src" / "assets" / "home" / "gotha.webp", quality=92, method=6)
    await page.close()


async def main():
    OUT.mkdir(parents=True, exist_ok=True)
    steps = {"ask": ask, "dig": dig, "connect": connect, "suspect": suspect, "prove": prove, "who": who, "owner": owner, "past": past, "letter": letter}
    data, wanted = ROOT / "src" / "data" / "tour.json", sys.argv[2:] or list(steps)
    focus = json.loads(data.read_text())
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(executable_path=os.environ.get("CHROMIUM"))
        network = [narrow(browser), home(browser)] if "connect" in wanted else []
        await asyncio.gather(*(take(browser, n, s, size, focus) for n, s in steps.items() if n in wanted for size in (WIDE, PHONE) if (n, size) != ("connect", PHONE)), *network)
        await browser.close()
    data.write_text(json.dumps({n: focus[n] for n in steps if n in focus}, indent=1) + "\n")
    print(focus, [(f.name, f.stat().st_size // 1000) for f in sorted(OUT.iterdir())])


asyncio.run(main())
