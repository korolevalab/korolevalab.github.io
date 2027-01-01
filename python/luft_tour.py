"""Takes the pictures of the tour on /luft/, wide and for a phone: a trade before it, while it runs, what leverage would have done, and after it.

    CHROMIUM=<path> uv run --with playwright --with pillow python python/luft_tour.py http://localhost:8875 plan,lever,no,twins|run|after

The screens are those of a running Luft with live prices and practice money. "run" needs an open trade in Bitcoin, "after" closes it.
"no" is an order whose stop stands inside the noise, the picture beside "Someone has to say no".
Writes src/assets/tour/*.webp, src/assets/luft-trade.webp, luft-open.webp and luft-twins.webp.
"""
import io
import os
import sys
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "src" / "assets" / "tour"
WIDE, PHONE = {"width": 1440, "height": 832}, {"width": 390, "height": 500}
CSS = "*{scrollbar-width:none!important}::-webkit-scrollbar{display:none!important}@media(max-width:760px){dialog[open]>p:first-of-type,dialog[open] h2+p{display:none!important}}"
# On a phone: what stands at the top of the picture
TOP = {"plan": "#ticket", "run": "#open", "lever": "dialog[open]", "after": "#last"}


def shoot(page, name, phone):
    if phone and name != "lever":
        page.evaluate("s => { const e = document.querySelector(s); e.scrollIntoView({block: 'start'}); scrollBy(0, -14) }", TOP[name])
    page.wait_for_timeout(400)
    picture = Image.open(io.BytesIO(page.screenshot())).convert("RGB")
    picture.save(OUT / f"{name}{'-phone' if phone else ''}.webp", quality=92, method=6)


with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ["CHROMIUM"])

    def screen(phone):
        g = b.new_context(viewport=PHONE if phone else WIDE, device_scale_factor=2 if phone else 16 / 9, color_scheme="light", reduced_motion="reduce").new_page()
        g.set_default_timeout(8000)
        g.on("pageerror", lambda e: print("ERROR", e))
        g.goto(sys.argv[1])
        g.add_style_tag(content=CSS)
        g.wait_for_timeout(3500)
        return g

    for name in sys.argv[2].split(","):
        if name == "twins":
            g = b.new_context(viewport={"width": 1000, "height": 1000}, device_scale_factor=2, color_scheme="light", reduced_motion="reduce").new_page()
            g.goto(sys.argv[1].rstrip("/") + "/#twin")
            g.wait_for_timeout(2500)
            g.click("text=An invented trader")
            g.wait_for_timeout(8000)
            picture = Image.open(io.BytesIO(g.locator(".card", has_text="did at least as well").first.screenshot())).convert("RGB")
            picture.save(OUT.parent / "luft-twins.webp", quality=90, method=6)
            print("twins", picture.size)
            g.close()
            continue
        if name == "no":
            g = b.new_context(viewport={"width": 1180, "height": 925}, device_scale_factor=2, color_scheme="light").new_page()
            g.goto(sys.argv[1])
            g.wait_for_timeout(3500)
            g.locator('#panel .tabs button:has-text("Trade")').first.click()
            g.click('#holds [data-value="15"]')
            g.fill("#risk", "250")
            g.wait_for_timeout(800)
            stop = g.locator("#ticket .two input").first
            price = float(g.evaluate("document.querySelector('#pair').innerText.match(/[\\d,]+\\.\\d/)[0]").replace(",", ""))
            for away in range(80, 10, -10):            # closer and closer, until the rules refuse it
                stop.fill(f"{price - away:.1f}")
                g.keyboard.press("Tab")
                g.wait_for_timeout(1500)
                if "no" in g.inner_text("#send").split():
                    break
            g.evaluate("document.activeElement.blur()")
            picture = Image.open(io.BytesIO(g.screenshot())).convert("RGB")
            picture.save(OUT.parent / "luft-trade.webp", quality=90, method=6)
            x0, y0, x1, y1 = (g.evaluate("""() => { const a = document.querySelector('#grid').getBoundingClientRect(), b = document.querySelector('#panel').getBoundingClientRect();
              return [a.left + a.width * .3, Math.min(a.top, b.top), b.right, b.bottom].map((v) => v * 2); }"""))
            picture.crop((round(x0), round(y0), round(x1), round(y1))).save(OUT.parent / "luft-open.webp", quality=90, method=6)
            print("no", g.inner_text("#verdict")[:200].replace("\n", " | "), "|", g.inner_text("#send"))
            g.close()
            continue
        both = [(screen(phone), phone) for phone in (True, False)]
        if name == "after":  # closed once; every open window sums it up
            shut = both[1][0].locator('#dockbody button:text-is("Close")')
            while shut.count() > 1:                 # the others first, so that the card sums up the trade in Bitcoin
                shut.last.click()
                both[1][0].wait_for_timeout(2500)
            shut.first.click()
            both[1][0].wait_for_timeout(3500)
        for g, phone in both:
            if name in ("plan", "lever"):
                g.locator('#panel .tabs button:has-text("Trade")').first.click()       # Luft remembers the part of the panel that was open last
                g.click('#ticket [data-side="1"]')
                g.click(f'#holds [data-value="{60 if name == "plan" else 240}"]')
                g.wait_for_timeout(2500)
            if name == "lever":
                g.evaluate("[...document.querySelectorAll('a,button,span,summary')].filter(x => /no liquidation/.test(x.textContent)).at(-1).click()")
                g.wait_for_timeout(1500)
            shoot(g, name, phone)
            print(name, phone, g.evaluate("(document.querySelector('dialog[open]') || document.querySelector('#open')).innerText.slice(0, 100)").replace("\n", " | "))
            g.close()
    b.close()
