"""Pictures of a running program with the parts that matter outlined and numbered, wide and for a phone.

Used by luft_guide.py and gotha_guide.py. A shot is a page, what to press on it, and the parts to mark: selectors of Playwright. The rest of the screen
turns a little paler. The numbers stand in the picture, their explanations in the text (src/components/Marked.astro).
"""
import base64
import io
import os
import sys
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "src" / "assets" / "guide"
FONT = base64.b64encode((ROOT / "public" / "fonts" / "manrope-latin.woff2").read_bytes()).decode()
STILL = "*{scrollbar-width:none!important;caret-color:transparent!important}::-webkit-scrollbar{display:none!important}"
LINE, BADGE, INK = "#5b2da3", "#5b2da3", "#ffffff"
COLUMN = 720  # how wide a picture stands in the text: lines and numbers are drawn so that they look the same in each


def box(page, mark):
    """The part of the screen that a mark covers: x, y, width, height. A list is one part from several elements, numbers are taken as they are."""
    if isinstance(mark, (tuple, list)) and all(isinstance(v, (int, float)) for v in mark):
        return list(mark)
    found = [page.locator(s).first.bounding_box() for s in (mark if isinstance(mark, list) else [mark]) if page.locator(s).count()]
    found = [b for b in found if b and b["width"] > 1 and b["height"] > 1]
    if not found:
        return None
    x, y = min(b["x"] for b in found), min(b["y"] for b in found)
    return [x, y, max(b["x"] + b["width"] for b in found) - x, max(b["y"] + b["height"] for b in found) - y]


def draw(browser, picture, boxes, clip, dim, scale, phone, gap=5, side=0):
    """Cuts the picture and puts the outlines and numbers on it. `boxes` holds (number, box, corner). A number that would cover something at the edge gets a margin."""
    cx, cy, w, h = clip
    k = 1 if phone else max(1, w / COLUMN)
    r, pad, radius = 13 * k, gap * k, 9 * k
    image = Image.open(io.BytesIO(picture)).convert("RGB").crop([round(v * scale) for v in (cx, cy, cx + w, cy + h)])
    if not boxes:
        return image
    placed = []
    for n, (x, y, bw, bh), corner in boxes:
        x0, y0 = max(2 * k, x - cx - pad - side * k), max(2 * k, y - cy - pad)
        x1, y1 = min(w - 2 * k, x - cx + bw + pad + side * k), min(h - 2 * k, y - cy + bh + pad)
        out = .8 * r if corner[0] == "m" else .15 * r          # beside a line of text the number moves out a little, so that it stays readable
        placed.append((n, x0, y0, x1, y1, {"l": x0 - out, "r": x1 + out, "m": (x0 + x1) / 2}[corner[1]], {"t": y0, "b": y1, "m": (y0 + y1) / 2}[corner[0]]))
    edge, named = r + 3 * k, [q for q in placed if q[0]]
    left, right = (max([0, *(edge - q[5] for q in named)]), max([0, *(q[5] + edge - w for q in named)])) if named else (0, 0)
    above, below = (max([0, *(edge - q[6] for q in named)]), max([0, *(q[6] + edge - h for q in named)])) if named else (0, 0)
    if phone:           # a phone has no room to give away: the numbers move in instead
        placed = [(*q[:5], min(max(q[5], edge), w - edge), min(max(q[6], edge), h - edge)) for q in placed]
        left = right = above = below = 0
    if left or right or above or below:
        left, right, above, below = (round(v) for v in (left, right, above, below))
        more = Image.new("RGB", (round((w + left + right) * scale), round((h + above + below) * scale)), image.getpixel((2, image.height // 2)))
        more.paste(image, (left * scale, above * scale))
        image, w, h = more, w + left + right, h + above + below
        placed = [(n, a + left, b + above, c + left, d + above, e + left, f + above) for n, a, b, c, d, e, f in placed]
    data = io.BytesIO()
    image.save(data, "PNG")
    holes, lines, badges = "", "", ""
    for n, x0, y0, x1, y1, bx, by in placed:
        q = min(radius, (x1 - x0) / 2, (y1 - y0) / 2)
        holes += f"M{x0 + q} {y0}H{x1 - q}Q{x1} {y0} {x1} {y0 + q}V{y1 - q}Q{x1} {y1} {x1 - q} {y1}H{x0 + q}Q{x0} {y1} {x0} {y1 - q}V{y0 + q}Q{x0} {y0} {x0 + q} {y0}Z"
        lines += f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" rx="{q}" fill="none" stroke="{LINE}" stroke-width="{2.2 * k}" filter="url(#g)"/>'
        if n:
            badges += (f'<circle cx="{bx}" cy="{by}" r="{r}" fill="{BADGE}" stroke="#ffffff" stroke-width="{2.5 * k}"/>'
                       f'<text x="{bx}" y="{by}" dy=".355em" text-anchor="middle" font-size="{15 * k}">{n}</text>')
    page = browser.new_context(viewport={"width": round(w), "height": round(h)}, device_scale_factor=scale).new_page()
    page.set_content(f"""<style>@font-face{{font-family:M;src:url(data:font/woff2;base64,{FONT});font-weight:200 800}}*{{margin:0}}text{{font-family:M;font-weight:800;fill:{INK}}}
      img,svg{{position:absolute;left:0;top:0;width:{w}px;height:{h}px;display:block}}</style><img src="data:image/png;base64,{base64.b64encode(data.getvalue()).decode()}">
      <svg viewBox="0 0 {w} {h}"><filter id="g" x="-30%" y="-30%" width="160%" height="160%" filterUnits="objectBoundingBox"><feDropShadow dx="0" dy="0" stdDeviation="{4 * k}" flood-color="#7b4bd6" flood-opacity=".32"/></filter>
      <path d="M0 0H{w}V{h}H0Z{holes}" fill="#ffffff" fill-opacity="{dim * 1.5:.2f}" fill-rule="evenodd"/>{lines}{badges}</svg>""")
    page.evaluate("document.fonts.ready")
    page.wait_for_timeout(120)
    out = Image.open(io.BytesIO(page.screenshot())).convert("RGB")
    page.context.close()
    return out


def run(site, shots, only=(), css="", ready=2500):
    """`shots` maps a name to a dictionary: path, do(page, phone), marks, clip (a part, or None for the window), cut (taken off at its lower edge), pad, gap (between a part and its outline), side (more of it left and right), dim, size, phone.

    A mark is a selector, a list of them, four numbers, or (selector, corner) with the corner of the number: tl, tr, bl, br, ml, mr, tm, bm.
    `phone` holds what differs on a phone; A mark that is None on a phone leaves its number out there. `phone: False` leaves the phone out, and the wide picture is used there."""
    OUT.mkdir(parents=True, exist_ok=True)
    corners = {a + b for a in "tbm" for b in "lrm"}
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ["CHROMIUM"])
        for name, shot in shots.items():
            if only and name not in only:
                continue
            for phone in (False, True):
                if phone and shot.get("phone") is False:
                    continue
                s = shot | (shot.get("phone") or {}) if phone else shot
                tall = phone and len(s.get("marks", ())) > 1 and s.get("tall", 1700)          # on a phone the parts stand below each other: the picture runs from the first to the last
                size = (390, tall or s.get("height", 780)) if phone else s.get("size", (1280, 800))
                scale = 2
                page = browser.new_context(viewport={"width": size[0], "height": size[1]}, device_scale_factor=scale, color_scheme="light", reduced_motion="reduce",
                                           has_touch=False, locale="en-US", bypass_csp=True).new_page()
                page.set_default_timeout(9000)
                page.on("pageerror", lambda e: print("ERROR", str(e)[:200]))
                try:
                    page.goto(site + s["path"])
                    page.add_style_tag(content=STILL + css)
                    page.wait_for_timeout(ready)
                    if s.get("do"):
                        s["do"](page, phone)
                    page.evaluate("document.activeElement && document.activeElement !== document.body && !document.activeElement.closest('dialog') && document.activeElement.blur()")
                    if s.get("top"):
                        page.evaluate("([s, d]) => { const e = document.querySelector(s); e.scrollIntoView({block: 'start'}); scrollBy(0, -d) }", [s["top"], s.get("above", 14)])
                    page.wait_for_timeout(350)
                    boxes = []
                    for n, mark in enumerate(s.get("marks", ()), 1):
                        corner = "tl"
                        if isinstance(mark, tuple) and mark and mark[-1] in corners:
                            mark, corner = mark[0], mark[-1]
                        b = box(page, mark) if mark else None
                        if b and b[1] < size[1] - 4 and b[1] + b[3] > 4 and b[0] < size[0]:
                            boxes.append((n if len(s["marks"]) > 1 else 0, b, corner))
                        elif mark:
                            print("  no mark", name, "phone" if phone else "wide", n, mark)
                    clip = box(page, s["clip"]) if s.get("clip") else [0, 0, *size]
                    pad = s.get("pad", 0 if not s.get("clip") else 16)
                    x0, y0 = max(0, clip[0] - pad), max(0, clip[1] - pad)
                    clip = [x0, y0, min(size[0], clip[0] + clip[2] + pad) - x0, min(size[1], clip[1] + clip[3] + pad) - y0]
                    clip[3] -= s.get("cut", 0)
                    if tall and boxes:
                        first, last = min(b[1] for _, b, _ in boxes), max(b[1] + b[3] for _, b, _ in boxes)
                        clip = [0, max(0, first - s.get("over", 18)), 390, 0]
                        clip[3] = min(size[1], last + 18, clip[1] + s.get("most", 1500)) - clip[1]
                        boxes = [q for q in boxes if q[1][1] + 30 < clip[1] + clip[3]]
                    elif phone and s.get("full", True):
                        clip[0], clip[2] = 0, 390
                    picture = draw(browser, page.screenshot(), boxes, clip, s.get("dim", .5), scale, phone, s.get("gap", 5), s.get("side", 0))
                    target = OUT / f"{name}{'-phone' if phone else ''}.webp"
                    picture.save(target, quality=88, method=6)
                    print(target.name, picture.size, f"{target.stat().st_size // 1024} KB")
                except Exception as e:
                    print("FAILED", name, "phone" if phone else "wide", str(e)[:300])
                page.context.close()
        browser.close()


def main(shots, **more):
    run(sys.argv[1].rstrip("/"), shots, sys.argv[2].split(",") if len(sys.argv) > 2 else (), **more)
