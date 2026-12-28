"""Takes the pictures of the tour on /luft/, wide and for a phone: a trade before it, while it runs, what leverage would have done, and after it.

    CHROMIUM=<path> uv run --with playwright --with pillow python python/luft_tour.py http://localhost:8875 plan,lever,no|run|after

The screens are those of a running Luft with live prices and practice money. "run" needs an open trade in Bitcoin, "after" closes it.
"no" is an order that asks for more than the rules allow, the picture beside "Someone has to say no".
Writes src/assets/tour/*.webp and src/assets/luft-trade.webp.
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
        g = b.new_context(viewport=PHONE if phone else WIDE, device_scale_factor=2 if phone else 16 / 9, color_scheme="dark", reduced_motion="reduce").new_page()
        g.set_default_timeout(8000)
        g.on("pageerror", lambda e: print("ERROR", e))
        g.goto(sys.argv[1])
        g.add_style_tag(content=CSS)
        g.wait_for_timeout(3500)
        return g

    for name in sys.argv[2].split(","):
        if name == "no":
            g = b.new_context(viewport={"width": 1180, "height": 925}, device_scale_factor=2, color_scheme="dark").new_page()
            g.goto(sys.argv[1])
            g.wait_for_timeout(3500)
            g.click('#holds [data-value="15"]')
            g.click('#ticket [data-noise="d25"]')
            g.fill("#risk", "600")
            g.keyboard.press("Tab")
            g.wait_for_timeout(2500)
            g.evaluate("document.activeElement.blur()")
            Image.open(io.BytesIO(g.screenshot())).convert("RGB").save(OUT.parent / "luft-trade.webp", quality=90, method=6)
            g.close()
            continue
        both = [(screen(phone), phone) for phone in (True, False)]
        if name == "after":  # closed once; every open window sums it up
            both[1][0].click('#dockbody button:text-is("Close") >> nth=0')
            both[1][0].wait_for_timeout(3500)
        for g, phone in both:
            if name in ("plan", "lever"):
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
