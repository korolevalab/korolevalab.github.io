"""Takes the chart of the E-mini S&P 500 with its cone for the panel of Luft on the home page, wide and for a phone.

    CHROMIUM=<path> uv run --with playwright --with pillow python python/home_cone.py http://localhost:8896

Needs a running Luft whose clock stands at 9:35 in New York on 23 December 2026 and that holds no later price: the text of the picture names that morning.
Writes src/assets/home/luft.webp and luft-phone.webp.
"""
import io
import os
import sys
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

OUT = Path(__file__).resolve().parents[1] / "src" / "assets" / "home"
WIDE, PHONE = (618, 420), (370, 420)       # the right end of the chart, where the cone stands

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ["CHROMIUM"])
    page = b.new_context(viewport={"width": 1280, "height": 760}, device_scale_factor=3, color_scheme="light", timezone_id="America/New_York").new_page()
    page.set_default_timeout(8000)
    page.on("pageerror", lambda e: print("ERROR", e))
    page.clock.set_system_time("2026-12-23T14:36:30Z")
    page.goto(sys.argv[1].rstrip("/") + "/#chart")
    page.wait_for_timeout(2500)
    later = page.get_by_text("Not now", exact=True)
    if later.count() and later.is_visible():        # a new Luft asks for a name first
        later.click()
        page.wait_for_timeout(2000)
    volume = page.locator("#grid .lbtns button")            # the volume under the chart goes, and Luft remembers that
    if volume.count():
        volume.last.click()
    for field, price in (("#stopat", "7372"), ("#targetat", "7402")):       # ten points and twenty from 7,382
        page.fill(field, price)
        page.press(field, "Enter")
    page.add_style_tag(content=".legends{display:none!important}")
    page.mouse.move(4, 4)
    page.wait_for_timeout(2500)
    if len(sys.argv) > 2:
        page.screenshot(path=sys.argv[2])       # the whole screen, to see where the two cuts lie
    box = page.locator("#grid canvas").first.bounding_box()
    for name, (w, h) in (("luft", WIDE), ("luft-phone", PHONE)):
        shot = Image.open(io.BytesIO(page.screenshot(clip={"x": box["x"] + box["width"] - w, "y": box["y"] + 12, "width": w, "height": h}))).convert("RGB")
        shot.save(OUT / f"{name}.webp", quality=92, method=6)
        print(name, shot.size, shot.getpixel((30, 30)))
    b.close()
