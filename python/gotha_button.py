"""Takes the pictures of the browser button, the page it saved, the one box, the page Sources, a part of a review, of a report and the network, for /gotha/ and /press/.

    CHROMIUM=<path> EXTENSION=<Gotha>/gotha/extension uv run --with playwright --with pillow python python/gotha_button.py http://localhost:8791

The page in the browser is python/gotha_demo_files/post.html: made up, and drawn like no real platform. The frame around it is drawn as well; what opens under
the button is the real extension, which gets made-up answers instead of a browser. Gotha has to hold that page as the first saved one. Writes src/assets/gotha-*.webp.
"""
import asyncio
import io
import os
import sys
from pathlib import Path

from PIL import Image
from playwright.async_api import async_playwright

SITE = sys.argv[1].rstrip("/")
AROUND = 18  # white around a part, so that its words do not touch the edge
ROOT = Path(__file__).resolve().parent.parent
POST, EXTENSION = ROOT / "python" / "gotha_demo_files" / "post.html", Path(os.environ["EXTENSION"])
ADDRESS = "https://x.com/emarquezexample/status/1998765432101234567"
TITLE = "Elena Márquez: “The storage round is closed”"
# What the button asks of a browser.
BROWSER = """window.chrome = { tabs: { query: async () => [{ id: 1, url: %r, title: %r }], create() {} }, runtime: { sendMessage: async () => {} }, action: { setBadgeText: async () => {} },
  storage: { local: { get: async () => ({ connection: { base: 'http://127.0.0.1:8000', key: 'made-up-key-of-nobody' } }), set() {}, remove() {} }, session: { get: async () => ({}), remove: async () => {}, onChanged: { addListener() {} } } } };
  window.fetch = async () => new Response('{"profile": ""}', { headers: { 'Content-Type': 'application/json' } });""" % (ADDRESS, TITLE)
FRAME = """<!doctype html><meta charset="utf-8"><style>
* { box-sizing: border-box; } body { margin: 0; width: 760px; height: 600px; background: #f4f7f8; font: 14px/1.4 system-ui, sans-serif; color: #241c2e; overflow: hidden; }
.bar { display: flex; align-items: center; gap: 8px; height: 52px; padding: 0 14px; background: #ece7f5; border-bottom: 1px solid #ddd5ea; }
.bar i { width: 11px; height: 11px; border-radius: 50%%; background: #c6bbd9; } .bar b { flex: 1; margin: 0 8px 0 14px; padding: 6px 14px; border-radius: 15px; background: #fff; font-weight: 400; color: #5d5269; white-space: nowrap; }
.bar span { display: grid; place-items: center; width: 34px; height: 34px; border-radius: 9px; background: #d9cff0; } .bar img { width: 21px; height: 21px; display: block; }
.page { display: block; width: 760px; height: 548px; } .up { position: absolute; top: 60px; right: 12px; width: %dpx; border: 1px solid #d8cfe2; border-radius: 12px; overflow: hidden; box-shadow: 0 24px 60px rgba(51,34,92,.28), 0 2px 8px rgba(51,34,92,.14); } .up img { display: block; width: 100%%; }
</style><div class="bar"><i></i><i></i><i></i><b>x.com/emarquezexample/status/1998765432101234567</b><span><img src="http://shot/icon"></span></div><img class="page" src="http://shot/page"><div class="up"><img src="http://shot/popup"></div>"""


async def new(browser, width, height):
    page = await browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=2, color_scheme="light")
    page.set_default_timeout(8000)
    return page


def keep(shot, name):
    Image.open(io.BytesIO(shot)).convert("RGB").save(ROOT / "src" / "assets" / f"gotha-{name}.webp", quality=92, method=6)


async def button(browser):
    post = await new(browser, 760, 548)
    await post.goto(POST.as_uri())
    popup = await new(browser, 352, 300)
    await popup.add_init_script(BROWSER)

    async def of_the_extension(route):
        await route.fulfill(path=EXTENSION / route.request.url.partition("gotha.test/")[2])

    await popup.route("**/*", of_the_extension)
    await popup.goto("http://gotha.test/popup.html")
    await popup.locator("#save").wait_for()
    await popup.locator("#note").fill("The investor of the plant, in her own words")
    await popup.evaluate("document.activeElement.blur()")
    await popup.wait_for_timeout(200)
    size = await popup.evaluate("[document.body.offsetWidth, document.body.offsetHeight]")
    shots = {"page": await post.screenshot(), "popup": await popup.screenshot(clip={"x": 0, "y": 0, "width": size[0], "height": size[1]}), "icon": (EXTENSION / "icons" / "128.png").read_bytes()}
    frame = await new(browser, 760, 600)

    async def drawn(route):
        await route.fulfill(body=shots[route.request.url.rpartition("/")[2]], content_type="image/png")

    await frame.route("http://shot/*", drawn)
    await frame.set_content(FRAME % size[0], wait_until="networkidle")
    keep(await frame.screenshot(), "button")


async def part(page, name, first, last, width=None):
    """The part of a page from one element to another."""
    box = await page.evaluate("""([a, b]) => { const r = document.querySelector(a).getBoundingClientRect(), l = document.querySelector(b).getBoundingClientRect(); return [r.x, r.y + scrollY, Math.max(r.right, l.right), l.bottom + scrollY]; }""", [first, last])
    x, y, right, bottom = box
    cut = Image.open(io.BytesIO(await page.screenshot(full_page=True, clip={"x": x, "y": y, "width": width or right - x, "height": bottom - y}))).convert("RGB")
    whole = Image.new("RGB", (cut.width + 4 * AROUND, cut.height + 4 * AROUND), await page.evaluate("getComputedStyle(document.body).backgroundColor"))
    whole.paste(cut, (2 * AROUND, 2 * AROUND))
    data = io.BytesIO()
    whole.save(data, "PNG")
    keep(data.getvalue(), name)


async def saved(browser):
    page = await new(browser, 1000, 900)
    await page.goto(SITE + "/captures/1")
    await part(page, "saved", ".copy-facts", "[name=post_text]", 686)


async def box(browser):
    page = await new(browser, 1000, 740)
    await page.goto(SITE + "/")
    await page.locator(".ask textarea").fill("https://x.com/emarquezexample")
    await page.locator(".ask-says strong").first.wait_for()
    await page.wait_for_timeout(1500)
    await page.evaluate("document.activeElement.blur()")
    await part(page, "box", ".home-title", ".ask")


async def sources(browser):
    page = await new(browser, 1000, 740)
    await page.goto(SITE + "/sources")
    await page.locator("#companies-house summary").click()
    await page.wait_for_timeout(200)
    await part(page, "connect", "#wikidata", "#companies-house")


async def named(page, **found):
    """Gives elements found by their words a name for part()."""
    for name, words in found.items():
        await page.locator(words).first.evaluate("(e, name) => { e.id = name; }", name)


async def review(browser):
    page = await new(browser, 1000, 1400)
    await page.goto(SITE + "/review?record=7")
    await named(page, top="main h2:has-text('Iván Robledo')", end="div.fact:not(.small):has-text('Birth year')")
    await part(page, "review", "#top", "#end", 690)


async def report(browser):
    page = await new(browser, 1000, 1400)
    await page.goto(SITE + "/reports/8")
    await named(page, top="main :text-is('Matters to look into')", end="main p:has-text('Next step:')")
    await part(page, "report-part", "#top", "#end", 714)


async def network(browser):
    page = await new(browser, 1400, 1010)
    await page.goto(SITE + "/graph?center=1&depth=2")
    await page.wait_for_timeout(2500)
    await named(page, top="main form input[name=q]")
    await part(page, "network", "#top", "#graph", await page.evaluate("document.querySelector('#graph').getBoundingClientRect().width"))


async def main():
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(executable_path=os.environ.get("CHROMIUM"))
        await asyncio.gather(button(browser), saved(browser), box(browser), sources(browser), review(browser), report(browser), network(browser))
        await browser.close()


asyncio.run(main())
