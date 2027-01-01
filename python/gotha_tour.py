"""Takes the screens of the two tours on /gotha/ from a running Gotha with made-up records, wide and for a phone.

    CHROMIUM=<path> LETTER=<file> uv run --with playwright --with pillow python python/gotha_tour.py http://localhost:8791

The second tour opens two checks that were made, of a username (/lookups/43) and of two accounts (/lookups/44), and gives Gotha a letter: LETTER is its file. Names behind the address take only these steps. Writes src/assets/tour/*.webp and src/data/tour.json, the part of each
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
# The founder, the company and its investor: what the step about the network is about.
THREE = ["Elena Márquez", "Solar Altiplano", "Lumbre Capital"]
AROUND = """names => { const r = [...document.querySelectorAll('#graph .graph-node')].filter(g => names.includes(g.querySelector('text').textContent)).map(g => g.getBoundingClientRect());
  const x = Math.min(...r.map(q => q.left)), y = Math.min(...r.map(q => q.top)); return [x, y, Math.max(...r.map(q => q.right)) - x, Math.max(...r.map(q => q.bottom)) - y]; }"""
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


async def connect(page):
    """The network as high as a large window shows it."""
    phone = page.viewport_size["width"] == PHONE[0]
    await page.add_init_script("""new MutationObserver((_, own) => { if (!document.head) return; own.disconnect(); const s = document.createElement('style');
      s.textContent = '.graph-frame > .graph-canvas { height: %dpx !important; }'; document.head.append(s); }).observe(document, {childList: true, subtree: true})""" % (420 if phone else 560))
    await page.goto(SITE + "/graph?center=1&depth=2")
    await page.wait_for_timeout(2500)
    await page.locator("#graph").evaluate("(g, y) => scrollBy(0, g.getBoundingClientRect().top - y)", 10 if phone else 84)
    await page.wait_for_timeout(400)
    x, y, w, h = await page.evaluate(AROUND, THREE)
    return [x - 14, y - 14, w + 28, h + 28]


async def suspect(page):
    await page.goto(SITE + "/entities/2/security")
    return await page.evaluate_handle(BLOCK, "Domains that look like it")


async def prove(page):
    await page.goto(SITE + "/reports/8")
    return await page.evaluate_handle(BLOCK, "Sources")


async def around(page, first, last, top):
    """The part from one element to another, after the page was moved so that it begins at `top`."""
    await page.evaluate("([a, y]) => scrollBy(0, document.querySelector(a).getBoundingClientRect().top - y)", [first, top])
    await page.wait_for_timeout(300)
    x, y, w, b = await page.evaluate("""([a, b]) => { const r = document.querySelector(a).getBoundingClientRect(), l = [...document.querySelectorAll(b)].pop().getBoundingClientRect();
      return [Math.min(r.x, l.x), r.y, Math.max(r.width, l.width), l.bottom]; }""", [first, last])
    height = page.viewport_size["height"]
    return [x - 16, y - 12, w + 32, min(b, height + 20) - y + 18]


async def who(page):
    await page.goto(SITE + "/lookups/43")
    return await around(page, ".circle", ".circle", 24 if page.viewport_size["width"] == PHONE[0] else 160)


async def owner(page):
    await page.goto(SITE + "/lookups/44")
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
    page = await browser.new_page(viewport={"width": size[0], "height": size[1]}, device_scale_factor=2, color_scheme="light", bypass_csp=True)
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


async def main():
    OUT.mkdir(parents=True, exist_ok=True)
    steps = {"ask": ask, "dig": dig, "connect": connect, "suspect": suspect, "prove": prove, "who": who, "owner": owner, "past": past, "letter": letter}
    data, wanted = ROOT / "src" / "data" / "tour.json", sys.argv[2:] or list(steps)
    focus = json.loads(data.read_text())
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(executable_path=os.environ.get("CHROMIUM"))
        await asyncio.gather(*(take(browser, n, s, size, focus) for n, s in steps.items() if n in wanted for size in (WIDE, PHONE)))
        await browser.close()
    data.write_text(json.dumps({n: focus[n] for n in steps if n in focus}, indent=1) + "\n")
    print(focus, [(f.name, f.stat().st_size // 1000) for f in sorted(OUT.iterdir())])


asyncio.run(main())
