"""Draws two tours and one large map on /gotha/, wide and for a phone: a villa, a jet, a yacht, the way of the money and the accounts;
one photo with its file, its quay and the height of the sun; and the network on the map of the world.

    CHROMIUM=<path> uv run --with playwright --with pillow python python/gotha_finds.py http://localhost:8791 [house,jet,yacht,scheme,accounts,snap,match,sun,world]

The menu, the colours and the maps come from the running Gotha, the rest is drawn here. The maps are real: Sentinel-2 cloudless by EOX,
IGN and OpenStreetMap, and their names stay on the pictures. The villa in the photo is Villa Eilenroc, which belongs to the town of Antibes.
The drone photo is a turned and brightened piece of the same aerial photos of IGN, the port of Antibes. The ring of the sun is computed by Gotha.
Writes src/assets/tour/*.webp.
"""
import base64
import io
import math
import os
import sys
import urllib.request
from pathlib import Path

from PIL import Image, ImageEnhance, ImageFilter
from playwright.sync_api import sync_playwright

OUT = Path(__file__).resolve().parents[1] / "src" / "assets" / "tour"
BASE = sys.argv[1]
ICONS = {
    "house": '<path d="M6 23L24 8l18 15"/><path d="M11 20v20h26V20"/><path d="M20 40V28h8v12"/>',
    "plane": '<path d="M43 9c-2-3-6-2-9 1l-7 7L10 12l-4 4 14 8-7 7-6-1-3 3 8 4 4 8 3-3-1-6 7-7 8 14 4-4-5-17 7-7c3-3 4-5 4-6z"/>',
    "yacht": '<path d="M5 32h38l-5 9H11z"/><path d="M13 32l5-9h14l5 9M22 23V9M22 11l9 9h-9"/>',
    "state": '<path d="M7 18L24 8l17 10zM11 18v18M20 18v18M28 18v18M37 18v18M7 40h34"/>',
    "works": '<path d="M7 40V21l11 7v-7l11 7v-7l12 8v11zM14 34h4M24 34h4"/>',
    "key": '<circle cx="16" cy="31" r="8"/><path d="M22 25L40 7M33 14l6 6M28 19l4 4"/>',
    "x": '<path d="M9 9h7l23 30h-7zM38 9L26 22M22 26L10 39"/>',
    "instagram": '<rect x="7" y="7" width="34" height="34" rx="10"/><circle cx="24" cy="24" r="8"/><path d="M33.5 14.5v.1"/>',
    "tiktok": '<path d="M27 7v24a8.4 8.4 0 11-8.4-8.4M27 7c.4 6 4.6 10 11 10.4"/>',
    "site": '<circle cx="24" cy="24" r="17"/><path d="M7 24h34M24 7c5 5 7.5 10.5 7.5 17S29 36 24 41c-5-5-7.5-10.5-7.5-17S19 12 24 7z"/>',
}
icon = lambda name: f'<svg class="ic" viewBox="0 0 48 48">{ICONS[name]}</svg>'
face = lambda letters, css="": f'<span class="fc {css}">{letters}</span>'
PEOPLE = {"bal": "BO", "ines": "IO", "ciro": "CB"}


CSS = """
main{padding:28px 36px 0!important;max-width:none!important;height:740px;overflow:hidden}
.sc h1{margin:0;font-size:28px;line-height:1.2;letter-spacing:-.025em}.sc .lead{margin:4px 0 18px;color:var(--soft);font-size:15px}
.sc h2{margin:0 0 6px;font-size:16px}.sc strong{font-weight:620}.s{display:block;color:var(--muted);font-size:13.5px;line-height:1.35}
.ic{flex:none;width:20px;height:20px;fill:none;stroke:currentColor;stroke-width:3.2;stroke-linecap:round;stroke-linejoin:round}
.fc{display:inline-flex;flex:none;align-items:center;justify-content:center;width:40px;height:40px;border-radius:50%;background:#e6dff6;color:#4a2590;font-size:14px;font-weight:650}.fc.sq{border-radius:10px;background:var(--raised);color:var(--soft)}
.st{display:inline-flex;align-items:baseline;gap:8px;color:var(--soft);font-size:14px;white-space:nowrap}.st:before{content:"";width:8px;height:8px;border-radius:50%;background:var(--accent)}.st.a{color:var(--amber-text)}.st.a:before{background:var(--amber);border-radius:1px;transform:rotate(45deg)}.st.r{color:var(--rose-text)}.st.r:before{background:var(--rose);border-radius:1px}
.bar{display:flex;align-items:center;gap:0 34px;padding:13px 20px;border-left:3px solid var(--line-strong);border-radius:4px 14px 14px 4px;background:var(--panel)}.bar.r{border-left-color:var(--rose)}.bar dl{display:flex;gap:34px;margin:0}.bar dt{color:var(--muted);font-size:13px}.bar dd{margin:1px 0 0;font-size:16.5px;font-weight:620;font-variant-numeric:tabular-nums}.bar .rose{color:var(--rose-text)}.bar .st{margin-left:auto}
.own{display:flex;align-items:center;gap:11px;line-height:1.3}
table{width:100%;border-collapse:collapse;font-size:14.5px}th{padding:0 14px 7px 0;color:var(--muted);font-size:13px;font-weight:500;text-align:left}td{padding:9.5px 14px 9.5px 0;border-top:1px solid var(--line);white-space:nowrap}td .s{display:inline;margin-left:7px}td.t{color:var(--muted);font-variant-numeric:tabular-nums}.hot td{color:var(--rose-text)}.hot .s,.hot td.t{color:var(--rose-text);opacity:.85}
/* the house */
.house{display:grid;grid-template-columns:1.45fr 1fr;gap:30px;margin-top:20px}.map.villa{height:470px;margin:0}.villa>.ground{filter:brightness(1.2) saturate(1.06)}.ours{fill:rgba(196,139,250,.13);stroke:#d3a6ff;stroke-width:2.4;stroke-linejoin:round}.lead-line{fill:none;stroke:#fff;stroke-width:1.2}
.inset{position:absolute;left:12px;bottom:12px;width:178px;height:128px;border-radius:10px;overflow:hidden;box-shadow:0 0 0 1.5px rgba(255,255,255,.55),0 6px 20px rgba(0,0,0,.45);z-index:3}.inset .ground-controls,.inset .place-dot{display:none}.inset .ground-credit{font-size:8.5px;padding:0 4px}.inset i.here{position:absolute;left:50%;top:50%;width:12px;height:12px;margin:-6px;border:2.5px solid #fff;border-radius:50%;background:var(--accent-strong,#8b3dff);z-index:2}
.chain{margin:0;padding:0;list-style:none}.chain li{position:relative;display:grid;grid-template-columns:40px 1fr;gap:14px;align-items:start;padding-bottom:70px}.chain li:last-child{padding:0}.chain li:not(:last-child):after{content:"";position:absolute;left:19.5px;top:46px;bottom:6px;width:1px;background:var(--line-strong)}.chain .via{position:absolute;left:54px;bottom:20px;font-size:13px}.chain strong{line-height:1.35}
/* maps */
.map{position:relative;height:300px;margin:16px 0 18px;border-radius:14px;overflow:hidden;background:var(--side)}#w{position:absolute;inset:0;width:100%;height:100%;z-index:1;pointer-events:none}.under{fill:none;stroke:rgba(8,6,12,.6);stroke-width:5}.leg{fill:none;stroke:#f2b84b;stroke-width:2}.leg.hot{stroke:#ff7d92;stroke-width:2.8}.spot{fill:#17111f;stroke:#d3a6ff;stroke-width:2.4}
#w text{fill:#fff;font-size:13.5px;font-weight:620;paint-order:stroke;stroke:rgba(8,6,12,.82);stroke-width:4.5px;stroke-linejoin:round}#w text tspan{fill:rgba(255,255,255,.78);font-weight:480}.arrow{fill:#f2b84b;stroke:rgba(8,6,12,.7);stroke-width:1.4;paint-order:stroke}.arrow.hot{fill:#ff7d92}
.sea2{display:grid;grid-template-columns:1.62fr 1fr;gap:30px;margin-top:18px}.sea2 .map{height:512px;margin:0}.sea2 td{padding:10.5px 12px 10.5px 0}
/* one photo */
.snap{display:grid;grid-template-columns:1.18fr 1fr;gap:34px}.post{margin:0;border-radius:14px;overflow:hidden;background:var(--panel)}.post img{display:block;width:100%;height:528px;object-fit:cover}.post figcaption{display:flex;align-items:center;gap:13px;padding:14px 18px;font-size:15.5px;line-height:1.4}
.fx{margin:0 0 18px}.fx div{display:grid;grid-template-columns:104px 1fr;padding:9.5px 0;border-top:1px solid var(--line);font-size:15px}.fx dt{color:var(--muted)}.fx dd{margin:0;font-weight:560}.fx .s{font-weight:400}.snap .map{height:304px;margin:0}.snap .ground-controls,.snap .ground-names,.duo .ground-names{display:none}
.duo{display:grid;grid-template-columns:1fr 1fr;gap:18px}.duo .map{height:478px;margin:0}.duo .map>img{display:block;width:100%;height:100%;object-fit:cover}.duo svg.pin{position:absolute;inset:0;width:100%;height:100%;z-index:2;pointer-events:none}.tagline{position:absolute;left:14px;top:14px;z-index:4;padding:5px 12px;border-radius:8px;background:rgba(12,9,17,.82);color:#fff;font-size:13.5px;font-weight:600}
.pin circle{fill:#1b1226;stroke:#d3a6ff;stroke-width:2.2}.pin text{fill:#fff;font-size:14px;font-weight:700;text-anchor:middle}.pin .halo{fill:none;stroke:rgba(8,6,12,.55);stroke-width:6}.pin .field{fill:rgba(196,139,250,.1);stroke:#d3a6ff;stroke-width:2.4;stroke-linejoin:round}
.same{display:grid;grid-template-columns:repeat(4,1fr);gap:18px;margin:18px 0 0;padding:0;list-style:none}.same li{display:flex;gap:11px;align-items:flex-start;font-size:14.5px;line-height:1.35}.same b{flex:none;display:inline-flex;align-items:center;justify-content:center;width:26px;height:26px;border:2px solid var(--accent);border-radius:50%;font-size:13px}
.go{display:flex;align-items:center;gap:10px;margin-top:20px;padding-top:16px;border-top:1px solid var(--line);font-size:15px}.go strong{margin-right:auto;font-size:17px}.go span{padding:7px 14px;border:1px solid var(--line-strong);border-radius:9px;font-size:14px;font-weight:560}
/* the world */
.world .map{height:560px;margin:0}.world #w .arc{fill:none;stroke-width:2.1;stroke-linecap:round}.world #w .glow{fill:none;stroke-width:9;opacity:.2;stroke-linecap:round}.world #w .hub{fill:#1b1226;stroke-width:2.4}.world #w .in{font-size:11.5px;font-weight:700;stroke:none;text-anchor:middle}.key{display:flex;gap:26px;margin:14px 0 0;color:var(--soft);font-size:14px}.key i{display:inline-block;width:22px;height:3px;margin:0 9px 4px 0;border-radius:2px}.key .n{margin-left:auto;color:var(--muted)}
/* the money */
.flow{position:relative;height:470px;margin-top:6px}.flow>svg{position:absolute;inset:0;width:100%;height:100%}.nd{position:absolute;width:190px;transform:translate(-50%,-26px);text-align:center;line-height:1.3}.nd .fc{width:52px;height:52px;margin:0 auto 7px;display:flex;font-size:16px;box-shadow:0 0 0 6px var(--bg)}.nd .fc .ic{width:24px;height:24px}.nd strong{display:block;font-size:14.5px}.nd strong,.nd .s{width:fit-content;margin-inline:auto;padding:0 5px;background:var(--bg)}
.am{position:absolute;transform:translate(-50%,-50%);text-align:center;font-weight:650;font-size:17px;line-height:1.25;white-space:nowrap}.am .s{font-weight:450;font-size:13px}.am.v{padding:0 9px;background:var(--bg);color:var(--soft);font-size:13px;font-weight:500}.am.up{transform:translate(-50%,-100%)}
.got{position:absolute;display:flex;align-items:center;gap:12px;width:190px;padding:11px 14px;border:1px solid var(--line);border-radius:12px;background:var(--panel);transform:translateY(-50%);line-height:1.3}.got .ic{color:var(--muted)}
/* the accounts */
.acc{position:relative;height:270px;margin-bottom:14px;border-radius:14px;background:var(--panel)}.acc>svg{position:absolute;inset:0;width:100%;height:100%}.an{position:absolute;display:flex;align-items:center;gap:11px;transform:translate(0,-50%);line-height:1.3}.an.l{flex-direction:row-reverse;text-align:right;transform:translate(-100%,-50%)}.an .fc{box-shadow:0 0 0 5px var(--panel)}.mid{position:absolute;left:50%;top:50%;transform:translate(-50%,-36px);text-align:center;line-height:1.3}.mid .fc{width:72px;height:72px;margin:0 auto 7px;display:flex;background:var(--accent);color:var(--accent-ink);font-size:22px}.why{position:absolute;transform:translate(-50%,-50%);padding:1px 8px;background:var(--panel);color:var(--soft);font-size:13px;white-space:nowrap}
.accs td{padding:11px 14px 11px 0}.accs .own .fc{width:32px;height:32px}.accs .own .ic{width:17px;height:17px}
.narrow{display:none!important}
@media(max-width:760px){body{display:block!important}.sidebar{display:none!important}main{padding:16px 16px 0!important;height:500px}.sc h1{font-size:19px;margin-bottom:12px}.sc .lead,.wide{display:none!important}.narrow{display:revert!important}
.fc{width:32px;height:32px;font-size:12px}.s{font-size:12px}
.ground-controls,.inset{display:none}.ground-credit{font-size:8.5px}.house,.sea2{grid-template-columns:1fr;gap:14px;margin:0}.map.villa{height:192px}.house h2,.sea2 h2{display:none}.chain li{grid-template-columns:32px 1fr;gap:11px;padding-bottom:27px;font-size:14px}.chain li:not(:last-child):after{left:15.5px;top:35px;bottom:3px}.chain .via{left:auto;right:0;bottom:auto;top:6px;font-size:12px}
.map{height:216px;margin:0 0 12px}.sea2 .map{height:204px}#w text{font-size:11.5px}table{font-size:13px}th{padding-bottom:4px;font-size:12px}td,.sea2 td{padding:6.5px 8px 6.5px 0}td .s{margin-left:5px}
.snap{grid-template-columns:1fr;gap:12px}.post img{height:196px}.post figcaption{gap:10px;padding:9px 12px;font-size:13px}.fx{margin:0}.fx div{grid-template-columns:62px 1fr;padding:6px 0;font-size:13px}.snap .map{display:none}
.duo{grid-template-columns:1fr;gap:8px}.duo .map{height:246px}.duo .map.real{height:158px}.tagline{left:9px;top:9px;padding:3px 9px;font-size:11.5px}.pin text{font-size:11.5px}.same,.go span{display:none}.go{margin-top:10px;padding:0;border:0;font-size:13px}.go strong{font-size:14px}
.world .map{height:392px}.key{flex-wrap:wrap;gap:2px 18px;margin-top:9px;font-size:12px}.key .n{display:none}.world #w .in{font-size:9.5px}
.flow{height:440px;margin:0}.nd{width:118px;transform:translate(-50%,-20px)}.nd .fc{width:40px;height:40px;margin-bottom:4px;font-size:13px}.nd .fc .ic{width:19px;height:19px}.nd strong{font-size:12px;padding:0 2px}.am{font-size:13.5px}.am .s{font-size:11px}.am.v{font-size:11px;padding:0 5px}.got{width:112px;padding:7px 9px;gap:8px;font-size:12px;transform:translate(-50%,-50%)}.got .ic{width:17px;height:17px}.got .s{font-size:11.5px}
.accs td{white-space:normal;padding:11px 8px 11px 0;line-height:1.3}.accs .s{display:block;margin:0}}
"""
rows = lambda head, lines: "<table><thead><tr>" + "".join(f"<th>{h}</th>" for h in head) + "</tr></thead><tbody>" + "".join(f'<tr class="{css}">' + "".join(f'<td class="{"t" if not k else ""}">{cell}</td>' for k, cell in enumerate(cells)) + "</tr>" for css, *cells in lines) + "</tbody></table>"
owner = lambda letters, css, name, says: f'<div class="own">{face(letters, css)}<div><strong>{name}</strong><span class="s">{says}</span></div></div>'
link = lambda letters, css, name, says, via="", tone="": f'<li>{face(letters, css)}<div><strong>{name}</strong><span class="s wide">{says}</span></div>' + (f'<span class="via st {tone}">{via}</span>' if via else "") + "</li>"
ACCOUNTS = [
    ("x", "@baltasar.ondarreta", "X, 41,000 followers", "Linked from the ministry’s site", "Confirmed", ""),
    ("instagram", "@bruma.clara.52", "Instagram, 212 followers", "The same photo of the bay, four minutes earlier", "Strong", "a"),
    ("site", "balta_v12", "Forum for old Ferraris, since 2011", "Signed with the email of his old law firm", "Strong", "a"),
    ("tiktok", "Capitán Migalón", "TikTok, a dog on a yacht", "The view from the window is the view of the villa", "Likely", "a"),
]
HEIGHT = 49.76  # of the sun over Antibes at that minute, in degrees
PHOTO = {"lat": 43.584795, "lon": 7.127719, "turn": -38, "wide": 1300, "high": 975}
# Four things that are on the photo and on the map: pixels of the photo, and their name
SAME = [((677, 121), "The round building on the pier"), ((640, 440), "Four yachts side by side"), ((1078, 905), "The long yacht at the quay"), ((690, 800), "The boats at the first pontoon")]


def turned(x, y):
    """A pixel of the photo as longitude and latitude."""
    a, n = -math.radians(PHOTO["turn"]), 2**19 * 256
    dx, dy = x - PHOTO["wide"] / 2, y - PHOTO["high"] / 2
    px = (PHOTO["lon"] + 180) / 360 * n + math.cos(a) * dx + math.sin(a) * dy
    py = (1 - math.asinh(math.tan(math.radians(PHOTO["lat"]))) / math.pi) / 2 * n - math.sin(a) * dx + math.cos(a) * dy
    return [px / n * 360 - 180, math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * py / n))))]


def drone():
    """The photo itself, from the aerial pictures that Gotha fetches."""
    n, side = 2**19 * 256, 1800
    left = (PHOTO["lon"] + 180) / 360 * n - side / 2
    top = (1 - math.asinh(math.tan(math.radians(PHOTO["lat"]))) / math.pi) / 2 * n - side / 2
    whole = Image.new("RGB", (side, side))
    for x in range(int(left // 256), int((left + side) // 256) + 1):
        for y in range(int(top // 256), int((top + side) // 256) + 1):
            with urllib.request.urlopen(f"{BASE}/tiles/france/19/{x}/{y}", timeout=40) as answer:
                whole.paste(Image.open(io.BytesIO(answer.read())).convert("RGB"), (int(x * 256 - left), int(y * 256 - top)))
    w, h = PHOTO["wide"], PHOTO["high"]
    photo = whole.rotate(PHOTO["turn"], Image.BICUBIC).crop(((side - w) // 2, (side - h) // 2, (side + w) // 2, (side + h) // 2))
    for change, much in ((ImageEnhance.Brightness, 1.2), (ImageEnhance.Contrast, 1.05), (ImageEnhance.Color, 1.28)):
        photo = change(photo).enhance(much)
    out = io.BytesIO()
    photo.filter(ImageFilter.UnsharpMask(1.6, 60, 2)).save(out, "JPEG", quality=93)
    return "data:image/jpeg;base64," + base64.b64encode(out.getvalue()).decode()


def sun(b, phone):
    """The page of Gotha that finds places by a shadow, for the minute of the photo. A post of one metre stands for the thing in the picture."""
    g = b.new_context(viewport={"width": 390, "height": 500} if phone else {"width": 1280, "height": 740}, device_scale_factor=2, reduced_motion="reduce", color_scheme="light", bypass_csp=True).new_page()
    g.on("pageerror", lambda e: print("ERROR", e))
    g.goto(BASE + "/shadow")
    plain, exif = io.BytesIO(), Image.Exif()
    exif[271], exif[272] = "DJI", "FC3582"
    taken, place, parts = exif.get_ifd(0x8769), exif.get_ifd(0x8825), lambda v: (float(int(v)), float(int(v % 1 * 60)), round(v * 3600 % 60, 2))
    taken[0x9003], taken[0x9011] = "2026:06:08 10:42:07", "+02:00"
    place[1], place[2], place[3], place[4] = "N", parts(PHOTO["lat"]), "E", parts(PHOTO["lon"])
    Image.new("RGB", (1200, 900), "#8a94a0").save(plain, "JPEG", exif=exif)
    g.set_input_files(".shadow-start input[type=file]", {"name": "photo.jpg", "mimeType": "image/jpeg", "buffer": plain.getvalue()})
    g.wait_for_timeout(500)
    g.evaluate("document.querySelector('#shadow-frame').scrollIntoView({block:'center'})")
    for x, y in ((330, 270), (330, 600), (330 + 330 / math.tan(math.radians(HEIGHT)), 600)):
        box = g.query_selector("#shadow-image").bounding_box()
        g.mouse.move(box["x"] + x * box["width"] / 1200, box["y"] + y * box["width"] / 1200)
        g.mouse.down()
        g.mouse.up()
    g.mouse.move(3, 3)
    g.add_style_tag(content="main{padding-top:28px!important}#shadow-says{font-size:28px;letter-spacing:-.02em;margin:0 0 18px;max-width:900px}.shadow-world canvas{border-radius:14px}@media(max-width:760px){.sidebar,.topbar{display:none!important}#shadow-says{font-size:18px;margin-bottom:10px}#shadow-spot button{display:none}}")
    g.evaluate("scrollTo(0, document.querySelector('#shadow-says').getBoundingClientRect().top + scrollY - innerWidth / 1280 * 28)")
    g.wait_for_timeout(5000)
    print("sun", phone, g.evaluate("[document.querySelector('#shadow-sun').textContent, document.querySelector('#shadow-agrees').innerText, document.querySelector('#shadow-says').textContent]"))
    Image.open(io.BytesIO(g.screenshot())).convert("RGB").save(OUT / f"sun{'-phone' if phone else ''}.webp", quality=92, method=6)


fact = lambda name, says, more="": f'<div><dt>{name}</dt><dd>{says}' + (f'<span class="s">{more}</span>' if more else "") + "</dd></div>"
# The network of the large map: letters, name, place, kind (person or company), side of the label
NODES = {
    "em": ("EM", "Elena Márquez", [-70.65, -33.45], "p", "l"), "sa": ("SA", "Solar Altiplano", [-68.93, -22.46], "c", "l"), "ps": ("PS", "Pampa Storage", [-58.4, -34.6], "c", "r"),
    "hr": ("HR", "Harlan Ridge", [-104.99, 39.74], "c", "l"), "lc": ("LC", "Lumbre Capital", [-0.12, 51.5], "c", "u"), "nf": ("NF", "Nora Feldmann", [13.4, 52.5], "p", "r"),
    "bo": ("BO", "Baltasar Ondarreta", [-9.14, 38.72], "p", "l"), "ch": ("CH", "Corvantes Holding", [-64.62, 18.43], "c", "d"), "ai": ("AI", "Altabruma Invest", [7.13, 43.58], "c", "r"),
    "io": ("IO", "Inés Ondarreta", [55.3, 25.2], "p", "r"), "nt": ("NT", "Nilak Trading", [103.85, 1.29], "c", "r"), "tm": ("TM", "Tomás Márquez", [-46.6, -23.5], "p", "r"),
    "gh": ("GH", "Grace Harlan", [-74, 40.7], "p", "u"), "mf": ("MF", "Mbali Freight", [28.05, -26.2], "c", "r"),
}
TIES = [("em", "sa", "o"), ("em", "lc", "o"), ("lc", "sa", "m"), ("em", "tm", "f"), ("ps", "em", "o"), ("hr", "sa", "m"), ("gh", "hr", "o"), ("gh", "lc", "m"), ("nf", "lc", "o"), ("bo", "ch", "m"), ("ch", "ai", "m"),
        ("bo", "io", "f"), ("io", "ch", "o"), ("nt", "ch", "m"), ("nt", "io", "o"), ("mf", "nt", "m"), ("lc", "ch", "m"), ("mf", "ai", "m")]
SCENES = {
    "house": ("Property", f'''<h1>One flat declared, three houses found</h1><p class="lead">Baltasar Ondarreta, deputy minister of public works</p>
<div class="bar r wide"><dl><div><dt>Salary</dt><dd>€92,000 a year</dd></div><div><dt>Declared</dt><dd>One flat, 84 m²</dd></div><div><dt>This villa</dt><dd>€18.4 million</dd></div><div><dt>Found in 3 countries</dt><dd class="rose">€31.6 million</dd></div></dl><span class="st r">Serious</span></div>
<div class="house"><div class="map villa"><svg id="w"></svg><div class="inset place-map"><i class="here"></i></div></div><div><h2 style="margin-bottom:16px">Who owns the villa</h2><ol class="chain">
{link("AI", "sq", "Altabruma Invest", "Bought it in 2021 for €18.4 million", "Land register, France")}
{link("CH", "sq", "Corvantes Holding", "Owns Altabruma, British Virgin Islands", "Leaked offshore papers", "a")}
{link("IO", "", "Inés Ondarreta", "Holds all shares, a student aged 21", "Daughter", "r")}
{link("BO", "", "Baltasar Ondarreta", "Not a word in the declaration")}</ol></div></div>'''),
    "jet": ("Jets & yachts", f'''<h1>Gulfstream G550</h1><p class="lead">Registered in Aruba, bought for $24.5 million</p>
<div class="bar wide">{owner("CH", "sq", "Corvantes Holding", "Owner on paper")}{owner("BO", "", "Baltasar Ondarreta", "On board, 14 of 17 trips")}<span class="st r">Serious</span></div>
<div class="map"><svg id="w"></svg></div>''' + rows(["Date", "Trip", '<span class="wide">Where he was that day</span>'], [
        ("", "3 March", "Lisbon to Geneva", '<span class="wide">His photo from the lake, 4 pm</span>'),
        ("hot", "13 May", "Lisbon to Dubai", '<span class="wide">The morning after the contract was signed</span><span class="narrow">Day after the contract</span>'),
        ("", "2 August", "Nice to Malé", '<span class="wide">His daughter’s post from the airport</span>'),
        ("", "24 October", "Lisbon to New York", '<span class="wide">Guest list of a conference</span>'),
    ])),
    "yacht": ("Jets & yachts", f'''<h1>Bruma Clara</h1><p class="lead">Yacht of 52 metres, flag of the Cayman Islands, €39 million</p>
<div class="bar wide">{owner("CH", "sq", "Corvantes Holding", "Owner on paper")}{owner("IO", "", "Inés Ondarreta", "Nine photos from the same deck")}<span class="st a">To clarify</span></div>
<div class="sea2"><div class="map"><svg id="w"></svg></div><div><h2 style="margin:4px 0 12px">Summer 2026</h2>''' + rows(["Arrived", "Port", "Known from"], [
        ("", "8 June", "Antibes", "Port list"), ("", "14 June", "Portofino", "Her post"), ("", "29 June", "Porto Cervo", "Her post"),
        ("", "11 July", "Capri", "Photo of a guest"), ("", "27 July", "Palma", "Port list"), ("", "3 August", "Ibiza", "Her post"),
    ]) + "</div></div>"),
    "scheme": ("Network", '''<h1>From the budget to the villa</h1><p class="lead">Public contracts, company registers, leaked papers and family in one picture</p>
<div class="flow" id="flow"></div>
<div class="bar r wide"><div><strong style="font-size:16.5px">The money came back to the family 19 days after the contract</strong><span class="s">4 sources: contract register, company register, offshore papers, land register</span></div><span class="st r">Serious</span></div>'''),
    "accounts": ("People", '''<h1>Accounts of Baltasar Ondarreta</h1><p class="lead">One is official. Three he does not mention, each with the reason why it is his</p>
<div class="acc wide" id="acc"></div><div class="accs">''' + rows(["Account", '<span class="wide">Why it is his</span>', ""], [
        ("", f'<div class="own" style="color:var(--text)">{face(icon(kind), "sq")}<div><strong>{name}</strong><span class="s" style="display:block;margin:0">{where}</span><span class="narrow s" style="color:var(--soft)">{why}</span></div></div>', f'<span class="wide">{why}</span>', f'<span class="st {tone}">{sure}</span>')
        for kind, name, where, why, sure, tone in ACCOUNTS
    ]) + "</div>"),
    "snap": ("Check a photo", f'''<h1>A Monday in the office</h1><p class="lead">Inés Ondarreta on her own site, 8 June 2026</p>
<div class="snap"><figure class="post"><img id="photo" alt=""><figcaption>{face("IO")}<span>“Monday. Buried in work at my desk in Lisbon.”</span></figcaption></figure>
<div><h2 style="margin:2px 0 10px">What the file says</h2><dl class="fx">{fact("Place", "Antibes, France", "43.58479, 7.12772")}{fact("Taken", "8 June 2026, 10:42:07", "Local time, two hours ahead of world time")}{fact("Camera", "DJI FC3582", "A drone, 118 metres above the water")}</dl>
<div class="map"><svg id="w"></svg></div></div></div>'''),
    "match": ("Check a photo", f'''<h1>The same quay from above</h1><p class="lead">Four things on the photo stand in the same place on the map</p>
<div class="duo"><div class="map"><img id="photo" alt=""><svg class="pin" id="pins"></svg><span class="tagline">Her photo</span></div><div class="map real"><svg class="pin" id="w"></svg><span class="tagline">Port Vauban, Antibes</span></div></div>
<ol class="same">{"".join(f"<li><b>{k}</b>{name}</li>" for k, (_, name) in enumerate(SAME, 1))}</ol>
<div class="go"><strong>43.58479, 7.12772</strong><span>Copy</span><span>Google Maps</span><span>Street View</span></div>'''),
    "sun": ("Check a photo", ""),
    "world": ("Network", '''<h1>Who is tied to whom, and where</h1><p class="lead">People and companies of one investigation on the map of the world</p>
<div class="world"><div class="map"><svg id="w"></svg></div><p class="key"><span><i style="background:#c48bfa"></i>Runs or owns</span><span><i style="background:#f2b84b"></i>Money</span><span><i style="background:#ff7d93"></i>Family</span><span class="n">14 names, 18 ties, 12 countries</span></p></div>'''),
}
PLACES_JS = """([kind, phone, photo, corners, same, nodes, ties]) => {
 const box = document.querySelector(kind === 'match' ? '.map.real' : '.map'), svg = d3.select('#w'); let taken = [];
 const bow = (p, q, k) => `M${p}Q${(p[0]+q[0])/2 + (q[1]-p[1])*k} ${(p[1]+q[1])/2 - Math.abs(q[0]-p[0])*Math.abs(k) - (q[1]-p[1])*0}  ${q}`;
 const img = document.getElementById('photo'); if (img) img.src = photo.src;
 const pin = (to, x, y, n) => { const r = phone ? 9 : 13; to.append('circle').attr('class','halo').attr('cx',x).attr('cy',y).attr('r',r+2); to.append('circle').attr('cx',x).attr('cy',y).attr('r',r); to.append('text').attr('x',x).attr('y',y+(phone?4:5)).text(n); };
 if (kind === 'match') { const b = img.parentNode, k = Math.max(b.clientWidth/photo.wide, b.clientHeight/photo.high), dx = (b.clientWidth-photo.wide*k)/2, dy = (b.clientHeight-photo.high*k)/2;
  same.forEach(([[x,y]], i) => pin(d3.select('#pins'), x*k+dx, y*k+dy, i+1)); }
 const draw = map => { svg.selectAll('*').remove(); taken = phone ? [] : [[box.clientWidth-330,0,box.clientWidth,48]]; const at = p => map.at(p);
  const words = (x,y,anchor,text) => { const t = svg.append('text').attr('x',x).attr('y',y).attr('text-anchor',anchor).text(text), b = t.node().getBBox(); taken.push([b.x-4,b.y-2,b.x+b.width+4,b.y+b.height+2]); };
  if (kind === 'match') { svg.append('path').attr('class','halo').attr('d',`M${corners.map(at).join('L')}z`); svg.append('path').attr('class','field').attr('d',`M${corners.map(at).join('L')}z`); same.forEach(([,p], i) => pin(svg, ...at(p), i+1)); return; }
  if (kind === 'snap') { const p = at([-9.14,38.72]), q = at([7.1277,43.5848]), d = bow(p,q,.16); svg.append('path').attr('class','under').attr('d',d); svg.append('path').attr('class','leg hot').attr('d',d);
   for (const [x,y] of [p,q]) svg.append('circle').attr('class','spot').attr('cx',x).attr('cy',y).attr('r',5); words(p[0],p[1]+22,'middle','Lisbon'); words(q[0]+11,q[1]+5,'start','Antibes'); words((p[0]+q[0])/2-6,(p[1]+q[1])/2-Math.abs(q[0]-p[0])*.08-16,'end','1,462 km'); return; }
  const tone = {o:'#c48bfa', m:'#f2b84b', f:'#ff7d93'}, r = phone ? 11 : 15;
  for (const [a,b,k] of ties) { const p = at(nodes[a][2]), q = at(nodes[b][2]), far = Math.hypot(q[0]-p[0],q[1]-p[1]), lift = Math.min(phone?46:110, far*.3), d = `M${p}Q${(p[0]+q[0])/2} ${(p[1]+q[1])/2-lift} ${q}`;
   svg.append('path').attr('class','glow').attr('d',d).attr('stroke',tone[k]); svg.append('path').attr('class','under').attr('d',d).style('stroke-width',4.5).style('opacity',.6); svg.append('path').attr('class','arc').attr('d',d).attr('stroke',tone[k]); }
  for (const [letters,name,place,type,side] of Object.values(nodes)) { const [x,y] = at(place);
   if (type === 'p') svg.append('circle').attr('class','hub').attr('cx',x).attr('cy',y).attr('r',r).attr('stroke','#e2c6ff'); else svg.append('rect').attr('class','hub').attr('x',x-r+1).attr('y',y-r+1).attr('width',2*r-2).attr('height',2*r-2).attr('rx',5).attr('stroke','#e2c6ff');
   svg.append('text').attr('class','in').attr('x',x).attr('y',y+(phone?3.5:4.2)).text(letters); taken.push([x-r,y-r,x+r,y+r]);
   if (!phone) words(x+(side==='r'?r+8:side==='l'?-r-8:0), y+(side==='u'?-r-9:side==='d'?r+19:4.5), side==='r'?'start':side==='l'?'end':'middle', name); } };
 const map = RealMap.create(box, draw, {avoid: () => taken});
 if (kind === 'match') map.fit([[7.12795,43.58465]], {most: phone ? 15.85 : 17.3}); else if (kind === 'snap') map.fit([[-9.14,38.72],[7.13,43.58]], {most: 6, sides: [64,64,48,92]});
 else map.fit(phone ? [[-105,53],[56,-35]] : [[-108,57],[112,-37]], {most: 5, sides: phone ? [26,16,20,16] : [30,96,26,96]});
}"""
MAP_JS = """async ([kind, phone]) => {
 const box = document.querySelector('.map'), svg = d3.select('#w'), house = kind === 'house', jet = kind === 'jet'; let taken = [];
 const C = {Lisbon:[-9.14,38.72],Geneva:[6.14,46.2],Nice:[7.27,43.7],Dubai:[55.3,25.2],'Malé':[73.5,4.2],'New York':[-74,40.7],London:[-.1,51.5],Antibes:[7.13,43.56],Portofino:[9.21,44.3],'Porto Cervo':[9.54,41.13],Palma:[2.63,39.55],Ibiza:[1.44,38.9],Capri:[14.24,40.55]};
 const OURS = [[7.129612,43.545683],[7.130103,43.545735],[7.130599,43.545754],[7.130948,43.545589],[7.13106,43.545298],[7.13084,43.545045],[7.130492,43.545002],[7.130122,43.544983],[7.130095,43.54521],[7.129754,43.545243],[7.129633,43.545443]], VILLA = [7.13047,43.54548];
 const SEA = [[[7.13,43.53],[7.5,43.55],[8.5,43.9],[9.2,44.28]],[[9.21,44.28],[9.6,43.5],[9.85,42.5],[9.8,41.6],[9.57,41.15]],[[9.57,41.14],[10.6,41.0],[12.4,40.6],[14.2,40.53]],[[14.22,40.52],[12.9,39.6],[10.6,38.6],[8.7,38.35],[6.5,38.7],[4.4,39.1],[3.2,39.0],[2.65,39.5]],[[2.62,39.52],[2.35,39.25],[1.47,38.9]]];
 const draw = map => { svg.selectAll('*').remove(); taken = [[box.clientWidth-(phone?0:330),0,box.clientWidth,phone?0:48]];
  const at = p => map.at(p), words = (x,y,anchor,text,sub='') => { const t = svg.append('text').attr('x',x).attr('y',y).attr('text-anchor',anchor).text(text); if (sub && !phone) t.append('tspan').attr('dx',6).text(sub); const b = t.node().getBBox(); taken.push([b.x-6,b.y-4,b.x+b.width+6,b.y+b.height+4]); return t; };
  if (house) { svg.append('path').attr('class','ours').attr('d',`M${OURS.map(at).join('L')}z`); const [x,y] = at(phone?VILLA:[7.130599,43.545754]);
   if (!phone) { svg.append('path').attr('class','lead-line').attr('d',`M${x} ${y}L${x-40} ${y-64}h-176`); words(x-44,y-73,'end','Plot of 7,410 m² by the sea'); } return; }
  const leg = (d, hot, shares) => { svg.append('path').attr('class','under').attr('d',d); const n = svg.append('path').attr('class','leg'+(hot?' hot':'')).attr('d',d).node(), L = n.getTotalLength();
   if (L > 60) for (const s of shares) { const a = n.getPointAtLength(L*s), b = n.getPointAtLength(L*s+1); svg.append('path').attr('class','arrow'+(hot?' hot':'')).attr('d','M-6-5.5L6 0L-6 5.5z').attr('transform',`translate(${a.x},${a.y}) rotate(${Math.atan2(b.y-a.y,b.x-a.x)*180/Math.PI})`); } };
  const spot = (n, side='r', sub='') => { const [x,y] = at(C[n]); svg.append('circle').attr('class','spot').attr('cx',x).attr('cy',y).attr('r',phone?3.5:5); taken.push([x-8,y-8,x+8,y+8]);
   words(x+(side==='r'?12:side==='l'?-12:side==='c'?-6:0), y+(side==='u'?-13:side==='d'||side==='c'?(phone?18:23):4.5), side==='r'||side==='c'?'start':side==='l'?'end':'middle', n, sub); };
  if (jet) { for (const [a,b,k] of [['Lisbon','Geneva',.3],['Nice','Malé',.2],['Lisbon','New York',.2],['Lisbon','London',.4],['Lisbon','Dubai',.24]]) { const p = at(C[a]), q = at(C[b]), far = Math.hypot(q[0]-p[0],q[1]-p[1]); leg(`M${p}Q${(p[0]+q[0])/2} ${(p[1]+q[1])/2-far*k} ${q}`, b==='Dubai', far > 90 ? [.56] : []); }
   spot('Lisbon','l'); spot('Geneva','r'); spot('Dubai','r'); spot('Malé',phone?'u':'r'); spot('New York',phone?'c':'l'); spot('London','u'); spot('Nice','d');
  } else { for (const part of SEA) leg(d3.line().curve(d3.curveCatmullRom)(part.map(at)), false, [.52]);
   spot('Antibes','l','8 June'); spot('Portofino','u','14 June'); spot('Porto Cervo',phone?'l':'l','29 June'); spot('Capri','u','11 July'); spot('Palma','u','27 July'); spot('Ibiza',phone?'l':'d','3 August'); } };
 const map = RealMap.create(box, draw, {avoid: () => taken});
 if (house) { map.fit([phone?VILLA:[7.12985,43.54575]], {most: phone ? 17.3 : 17.75}); if (!phone) { const inset = document.querySelector('.inset'); RealMap.create(inset, () => {}).fit([[7.1305,43.546]], {most: 9.6}); inset.querySelector('[data-layer=streets]').click(); localStorage.removeItem('gotha-map'); } }
 else if (jet) map.fit([[-74,52],[73.5,4]], {most: 5, sides: phone ? [40,34,22,34] : [58,130,30,130]});
 else map.fit([[1.44,44.3],[14.24,38.6]], {most: 8, sides: phone ? [26,46,26,56] : [84,66,60,66]});
}"""
READY = """() => { const all = [...document.querySelectorAll('.sc .ground img')]; const n = all.filter(i => i.classList.contains('is-there')).length; const same = n === all.length && window.seen === n; window.seen = n; return n > 3 && same; }"""
FLOW_JS = """([icons, phone]) => { const box = document.getElementById('flow'), W = box.clientWidth, H = box.clientHeight, X = f => f*W, Y = f => f*H, ic = n => `<svg class="ic" viewBox="0 0 48 48">${icons[n]}</svg>`;
 const row = phone ? [.1,.47] : [.13,.6], col = phone ? [.165,.5,.835] : [.1,.385,.67];
 const N = {bal:[0,0,'BO','','Baltasar Ondarreta','Signs the contract'],ciro:[1,0,'CB','','Ciro Belvanza','Owns the builder'],ines:[2,0,'IO','','Inés Ondarreta','Owns the holding'],state:[0,1,ic('state'),'sq','Ministry of public works','Pays from the budget'],nort:[1,1,ic('works'),'sq','Nortavia Obras','No staff, no diggers'],corv:[2,1,ic('key'),'sq','Corvantes Holding','British Virgin Islands']};
 const at = n => [X(col[N[n][0]]), Y(row[N[n][1]])]; const G = phone ? [['house','Villa','€18.4M',.17],['yacht','Yacht','€39M',.5],['plane','Jet','$24.5M',.83]] : [['house','Villa in Antibes','€18.4 million',.3],['yacht','Yacht Bruma Clara','€39 million',.6],['plane','Gulfstream G550','$24.5 million',.9]];
 let s = '', h = ''; const [m,n,c] = ['state','nort','corv'].map(at), k = phone ? .6 : 1;
 s += `<path d="M${m}L${n}" stroke="#cdbff0" stroke-width="${30*k}"/><path d="M${n}L${c}" stroke="#f0c98a" stroke-width="${14*k}"/>`;
 G.forEach(([kind,name,sum,f]) => { const q = phone ? [X(f), Y(.9)] : [X(1)-190, Y(f)]; s += phone ? `<path d="M${c}C${c[0]} ${(c[1]+q[1])/2} ${q[0]} ${(c[1]+q[1])/2} ${q}" stroke="#e59aa9" stroke-width="3"/>` : `<path d="M${c}C${(c[0]+q[0])/2} ${c[1]} ${(c[0]+q[0])/2} ${q[1]} ${q}" stroke="#e59aa9" stroke-width="5"/>`;
  h += `<div class="got" style="left:${q[0]}px;top:${q[1]}px">${ic(kind)}<div><strong>${name}</strong><span class="s">${sum}</span></div></div>`; });
 const tie = (a,b) => `<path d="M${at(a)}L${at(b)}" stroke="var(--line-strong)" stroke-width="1.5" stroke-dasharray="5 5"/>`; s += tie('bal','state')+tie('ciro','nort')+tie('ines','corv')+tie('bal','ciro')+tie('ciro','ines');
 for (const [i,j,f,css,name,says] of Object.values(N)) h += `<div class="nd" style="left:${X(col[i])}px;top:${Y(row[j])}px"><span class="fc ${css}">${f}</span><strong>${name}</strong><span class="s wide">${says}</span></div>`;
 const mid = (a,b,t,c='',up=0) => `<div class="am ${c}" style="left:${(at(a)[0]+at(b)[0])/2}px;top:${(at(a)[1]+at(b)[1])/2-up}px">${t}</div>`;
 h += mid('bal','ciro',phone?'In-laws':'Brother-in-law','v')+mid('ciro','ines','Uncle','v') + (phone ? mid('state','nort','€480M','up',14)+mid('nort','corv','€83M','up',10) : mid('state','nort','€480 million<span class="s">Three roads, one bidder</span>','up',22)+mid('nort','corv','€83 million<span class="s">“Advice”</span>','up',14));
 box.innerHTML = `<svg viewBox="0 0 ${W} ${H}" fill="none">${s}</svg>${h}`; }"""
ACC_JS = """([icons, accounts]) => { const box = document.getElementById('acc'), W = box.clientWidth, H = box.clientHeight; let s = '', h = '';
 const why = ['Linked from the ministry','Same photo, 4 minutes apart','His old email','The same view'], at = [[.2,.24],[.8,.24],[.2,.78],[.8,.78]];
 accounts.forEach(([kind,name,where,,,tone],i) => { const [x,y] = [at[i][0]*W, at[i][1]*H], left = i%2 === 0; s += `<path d="M${W/2} ${H/2}L${x} ${y}" stroke="${tone?'var(--amber)':'var(--accent)'}" stroke-width="1.6" ${tone?'stroke-dasharray="6 5"':''}/>`;
  h += `<div class="an ${left?'l':''}" style="left:${x+(left?20:-20)}px;top:${y}px"><span class="fc sq"><svg class="ic" viewBox="0 0 48 48">${icons[kind]}</svg></span><div><strong>${name}</strong></div></div><span class="why" style="left:${W/2+(x-W/2)*.55}px;top:${H/2+(y-H/2)*.55}px">${why[i]}</span>`; });
 box.innerHTML = `<svg viewBox="0 0 ${W} ${H}" fill="none">${s}</svg>${h}<div class="mid"><span class="fc">BO</span><strong style="background:var(--panel);padding:0 6px">Baltasar Ondarreta</strong></div>`; }"""
photo = None
only = sys.argv[2].split(",") if len(sys.argv) > 2 else list(SCENES)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ["CHROMIUM"])
    for phone in (False, True):
        size = {"width": 390, "height": 500} if phone else {"width": 1280, "height": 740}
        g = b.new_context(viewport=size, device_scale_factor=2, reduced_motion="reduce", color_scheme="light", bypass_csp=True).new_page()
        g.on("pageerror", lambda e: print("ERROR", e))
        g.goto(BASE + "/property")
        g.add_style_tag(content=CSS)
        for name in only:
            item, html = SCENES[name]
            if name == "sun":
                sun(b, phone)
                continue
            g.evaluate("""([item, html]) => { for (const a of document.querySelectorAll('.menu a')) a.classList.toggle('active', a.textContent.trim().startsWith(item)); const m = document.querySelector('main'); m.innerHTML = '<div class="sc">' + html + '</div>'; scrollTo(0, 0); }""", [item, html])
            if name in ("house", "jet", "yacht"):
                g.evaluate(MAP_JS, [name, phone])
                g.wait_for_timeout(600)
                g.wait_for_function(READY, polling=700, timeout=40000)
            if name in ("snap", "match", "world"):
                photo = photo or {"src": drone(), "wide": PHOTO["wide"], "high": PHOTO["high"]}
                corners = [turned(x, y) for x, y in ((0, 0), (PHOTO["wide"], 0), (PHOTO["wide"], PHOTO["high"]), (0, PHOTO["high"]))]
                g.evaluate(PLACES_JS, [name, phone, photo, corners, [[list(at), turned(*at)] for at, _ in SAME], NODES, TIES])
                g.wait_for_timeout(600)
                g.wait_for_function(READY if not (name == "snap" and phone) else "() => document.getElementById('photo').complete", polling=700, timeout=40000)
            if name == "scheme": g.evaluate(FLOW_JS, [ICONS, phone])
            if name == "accounts" and not phone: g.evaluate(ACC_JS, [ICONS, ACCOUNTS])
            g.wait_for_timeout(250)
            print(name, phone, g.evaluate("[document.querySelector('.sc').getBoundingClientRect().bottom, document.documentElement.scrollWidth - innerWidth]"))
            Image.open(io.BytesIO(g.screenshot())).convert("RGB").save(OUT / f"{name}{'-phone' if phone else ''}.webp", quality=92, method=6)
    b.close()
