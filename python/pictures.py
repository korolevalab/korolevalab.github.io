"""Pictures without words for the posts: Google shows them beside a result, small, so each is one idea in a few large shapes.

    uv run --with playwright python python/pictures.py [post ...]

They go to public/pictures/, and the page of a post names them in its structured data. A new post needs a function here and a line in POSTS.
CHROMIUM may point to a browser that is already there.

Every drawing has its origin in the middle. What matters lies in the inner square, so that one drawing serves 16:9, 4:3 and 1:1.
"""
import asyncio
import math
import os
import sys
from pathlib import Path

from playwright.async_api import async_playwright

GROUND, INK, VIOLET, LILAC, MID, WHITE = "#ece6f6", "#17131f", "#5b2da3", "#cbb5ee", "#9a78d0", "#ffffff"
FOLDER = Path(__file__).resolve().parent.parent / "public/pictures"
SIZES = {"16x9": (1600, 900), "4x3": (1200, 900), "1x1": (900, 900)}


def rect(x, y, w, h, fill, r=0):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}"/>'


def disc(x, y, r, fill):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/>'


def path(d, fill="none", stroke="none", width=0, more=""):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round" {more}/>'


def drawdown():
    """The floor climbs behind the account and never comes down again."""
    d = "M-800 450 L-800 330 L-300 330 L-300 210 L-90 210 L-90 90 L120 90 L120 -30 L800 -30 L800 450 Z"
    arc = "M-374 266 C-320 -90 -110 -390 40 -330 C140 -290 190 -215 222 -122"
    return path(arc, stroke=LILAC, width=52) + disc(-374, 266, 64, LILAC) + path(d, INK) + disc(222, -122, 92, VIOLET)


def atr():
    """Candles over a stop line, and the one wick that reaches it."""
    out = rect(-800, 210, 1600, 46, VIOLET)
    for x, top, bottom, low, high, fill in [(-700, -60, 90, 150, -150, INK), (-350, -200, 0, 90, -280, LILAC), (0, -180, 90, 360, -290, INK), (350, -130, 60, 140, -230, LILAC), (700, -270, -70, 20, -350, INK)]:
        out += rect(x - 21, high, 42, low - high, fill, 21) + rect(x - 88, top, 176, bottom - top, fill, 12)
    return out


def doors():
    """Closed registers and an open one."""
    def arch(x, w, h, fill, floor=250):
        return path(f"M{x - w / 2} {floor} V{floor - h + w / 2} A{w / 2} {w / 2} 0 0 1 {x + w / 2} {floor - h + w / 2} V{floor} Z", fill)
    out = rect(-800, 250, 1600, 200, LILAC)
    for x in (-690, -460, -230, 230, 460, 690):
        out += arch(x, 172, 430, INK) + disc(x + 48, 60, 13, GROUND)
    out += path("M-105 250 L105 250 L250 450 L-250 450 Z", WHITE) + arch(0, 210, 500, WHITE)
    return out + path("M105 250 V-145 L214 -76 V328 Z", VIOLET) + disc(180, 104, 13, WHITE)


def hours():
    """A clock at half past nine, when New York opens, and the hours in which NQ travels furthest."""
    def at(hour, r):
        a = math.radians(hour * 30 - 90)
        return f"{r * math.cos(a):.1f} {r * math.sin(a):.1f}"
    out = disc(0, 0, 285, INK) + path(f"M0 0 L{at(9.5, 400)} A400 400 0 0 1 {at(11, 400)} Z", VIOLET)
    for hour in (12, 3, 6):
        x, y = at(hour, 225).split()
        out += disc(x, y, 20, LILAC)
    return f'<g transform="translate(45 45)">{out}{path(f"M{at(9.5, 165)} L0 0 L{at(6, 150)}", stroke=WHITE, width=40)}</g>'


def sharpe():
    """Shots all over the wall, and a target drawn around the best one."""
    shots = [(-690, -230), (-540, 130), (-700, 330), (-380, -330), (-375, 300), (-500, -80), (-60, 375), (375, 330), (355, -310), (500, 70), (640, 290), (540, -200), (745, 60), (-20, -370)]
    out = "".join(disc(x, y, 38, INK) for x, y in shots)
    for r, fill in ((282, VIOLET), (208, WHITE), (136, VIOLET), (72, WHITE)):
        out += disc(0, 0, r, fill)
    return out + disc(0, 0, 38, INK)


def rsi():
    """The line leaves its band at the top and at the bottom."""
    line = "M" + " L".join(f"{x} {-275 * math.sin(math.pi * x / 320):.1f}" for x in range(-820, 821, 5))
    clip = '<clipPath id="in"><rect x="-820" y="-135" width="1640" height="270"/></clipPath>'
    return (clip + rect(-820, -135, 1640, 270, LILAC) + path(line, stroke=VIOLET, width=78)
            + f'<g clip-path="url(#in)">{path(line, stroke=INK, width=78)}</g>')


def uae():
    """Dubai: the stepped tower, the sail, and a seal that says the licence is real."""
    out = "".join(rect(x, y, w, 900, LILAC) for x, y, w in [(-770, 120, 150), (-600, -20, 130), (464, 40, 120), (600, -60, 130), (750, 130, 140)])
    out += path("M-272 450 V-215 C-385 -130 -440 130 -440 450 Z", INK)
    out += "".join(rect(-110 - w / 2, y, w, 900, INK) for w, y in ((236, 190), (178, 40), (122, -110), (70, -250), (24, -400)))
    square = lambda half, r, fill: "".join(f'<rect x="{-half}" y="{-half}" width="{2 * half}" height="{2 * half}" rx="{r}" fill="{fill}" transform="rotate({a})"/>' for a in (0, 45))
    return out + f'<g transform="translate(185 165)">{square(190, 18, GROUND)}{square(160, 14, VIOLET)}{path("M-84 6 L-22 68 L92 -58", stroke=WHITE, width=46)}</g>'


def owner():
    """A row of companies, and the person who stands behind one of them."""
    street = "".join(rect(x, y, w, 500, LILAC) for x, y, w in [(-760, 120, 150), (-592, 20, 128), (464, 80, 128), (610, -20, 150)])
    person = disc(0, -215, 142, VIOLET) + path("M-390 450 V270 C-390 60 -240 -40 0 -40 C240 -40 390 60 390 270 V450 Z", VIOLET)
    house = rect(-212, 28, 424, 430, GROUND) + rect(-184, 56, 368, 400, INK)
    windows = "".join(rect(x, y, 74, 74, WHITE) for y in (98, 214) for x in (-141, -37, 67))
    return street + person + house + windows + rect(-48, 334, 96, 130, WHITE)


def coin():
    """A candle on a coin that is still in the air."""
    def turned(x, y, squeeze):
        return f'<g transform="translate({x} {y}) rotate(-24)"><ellipse rx="104" ry="{104 * squeeze}" cy="22" fill="{MID}"/><ellipse rx="104" ry="{104 * squeeze}" fill="{LILAC}"/></g>'
    face = disc(0, 24, 285, INK) + disc(0, 0, 285, VIOLET) + disc(0, 0, 232, MID) + disc(0, 0, 212, VIOLET)
    candle = rect(-20, -160, 40, 320, WHITE, 20) + rect(-68, -88, 136, 176, WHITE, 10)
    return turned(-335, 315, 0.62) + turned(335, -325, 0.3) + face + candle


def tools():
    """One question in the middle and a different tool for each part of it."""
    ends = [(300 * math.cos(math.radians(a)), 300 * math.sin(math.radians(a))) for a in (-90, -18, 54, 126, 198)]
    out = f'<circle r="300" fill="none" stroke="{LILAC}" stroke-width="34"/>'
    out += "".join(path(f"M0 0 L{x:.0f} {y:.0f}", stroke=INK, width=34) for x, y in ends)
    shapes = [disc(0, 0, 96, INK), rect(-86, -86, 172, 172, INK, 14), path("M0 -84 L92 76 L-92 76 Z", INK, INK, 22),
              path("M0 -98 L98 0 L0 98 L-98 0 Z", INK, INK, 18), rect(-112, -58, 224, 116, INK, 58)]
    out += "".join(f'<g transform="translate({x:.0f} {y:.0f})">{s}</g>' for (x, y), s in zip(ends, shapes))
    return f'<g transform="translate(0 24)">{out}{disc(0, 0, 128, VIOLET)}</g>'


def cone():
    """Candles, the forecast that opens to the right of them, and a stop below its noise."""
    fan = "".join(f'<path d="M120 0 Q330 {-h * .82:.0f} 620 {-h} L1100 {-h * 1.25:.0f} V{h * 1.25:.0f} L620 {h} Q330 {h * .82:.0f} 120 0 Z" fill="{c}"/>' for h, c in ((330, LILAC), (205, MID), (105, VIOLET)))
    bars = [(-902, 150, 120, 50), (-788, 200, 150, 40), (-674, 90, 170, 60), (-560, 120, 190, 40), (-446, 60, 150, 60), (-332, 110, 170, 30), (-218, 10, 160, 70), (-104, -60, 150, 50), (10, -20, 120, 60)]
    candles = "".join(rect(x - 9, y - w, 18, h + 2 * w, INK, 9) + rect(x - 34, y, 68, h, VIOLET if i in (2, 4, 6, 7) else INK, 8) for i, (x, y, h, w) in enumerate(bars))
    return f'<g transform="translate(-20 -20) scale(.8)">{fan}{candles}</g>' + path("M-900 300 H900", stroke=INK, width=16, more='stroke-dasharray="44 30"')


def proof():
    """A person, the page about them, and the line on it that proves it."""
    back = f'<g transform="rotate(7 160 0)">{rect(-30, -330, 480, 640, LILAC, 26)}</g>'
    page = rect(-60, -330, 480, 640, WHITE, 26) + "".join(rect(0, y, w, 30, LILAC, 15) for y, w in ((-262, 300), (-196, 360), (-130, 240), (90, 360), (156, 300), (222, 200)))
    line = rect(-24, -66, 408, 116, VIOLET, 20) + path("M34 -10 L70 26 L136 -40", stroke=WHITE, width=20, more='stroke-linecap="round" stroke-linejoin="round"') + rect(172, -24, 170, 30, WHITE, 15)
    person = disc(-330, -110, 112, INK) + path("M-560 300 V230 C-560 90 -460 30 -330 30 C-200 30 -100 90 -100 230 V300 Z", INK)
    drawn = back + page + line + person + path("M-232 -80 Q-130 -70 -30 -10", stroke=VIOLET, width=16)
    return f'<g transform="translate(46 8) scale(.8)">{drawn}</g>'


def platform():
    """An oil platform above the water, and the aircraft that a map makes of it below."""
    water = 40
    rig = rect(-250, water - 210, 500, 74, INK, 10) + rect(-190, water - 300, 210, 92, INK, 8) + rect(60, water - 268, 150, 60, INK, 8)
    rig += path(f"M100 {water - 268} L142 {water - 420} L184 {water - 268} Z", INK) + rect(-300, water - 236, 90, 22, INK, 8)
    rig += "".join(rect(x, water - 150, 34, 150, INK) for x in (-206, -17, 172)) + path(f"M-189 {water} L0 {water - 130} L189 {water}", stroke=INK, width=16)
    plane = path("M0 -190 C28 -190 34 -150 34 -110 V-52 L250 66 V112 L34 50 V136 L92 180 V214 L0 190 L-92 214 V180 L-34 136 V50 L-250 112 V66 L-34 -52 V-110 C-34 -150 -28 -190 0 -190 Z", VIOLET)
    return rect(-800, water, 1600, 420, LILAC) + rig + f'<g transform="translate(0 {water + 205}) rotate(180) scale(.92)">{plane}</g>'


def canal():
    """A long ship across a canal, seen from above."""
    boxes = "".join(rect(x, -34, w, 68, c, 4) for x, w, c in ((-196, 62, VIOLET), (-122, 84, WHITE), (-26, 84, VIOLET), (70, 62, WHITE)))
    hull = path("M-250 -50 H214 C252 -50 292 -22 302 0 C292 22 252 50 214 50 H-250 C-262 50 -268 42 -268 32 V-32 C-268 -42 -262 -50 -250 -50 Z", INK)
    water = path("M-306 -560 H54 L306 560 H-54 Z", LILAC) + path("M-306 -560 L-54 560", stroke=MID, width=14) + path("M54 -560 L306 560", stroke=MID, width=14)
    return water + f'<g transform="rotate(-52) scale(.98)">{hull}{boxes}</g>'


def lines():
    """Houses on a hill, and the lines of sight that meet at the camera."""
    house = lambda x, y, s, c: rect(x - 52 * s, y - 46 * s, 104 * s, 92 * s, c, 5) + path(f"M{x - 70 * s} {y - 44 * s} L{x} {y - 104 * s} L{x + 70 * s} {y - 44 * s} Z", INK)
    places = ((-290, -70, 1.1, WHITE), (-60, -190, .85, VIOLET), (120, -40, 1.1, WHITE), (300, -170, .85, VIOLET))
    hill = path("M-900 30 C-520 -20 -300 -140 0 -170 C300 -200 560 -150 900 -230 V700 H-900 Z", LILAC)
    sight = "".join(path(f"M-20 330 L{x} {y + 30 * s}", stroke=INK, width=7, more='stroke-dasharray="4 20" stroke-linecap="round"') for x, y, s, _ in places)
    return hill + rect(-900, 170, 1800, 600, MID) + sight + "".join(house(*p) for p in places) + disc(-20, 330, 46, WHITE) + disc(-20, 330, 30, VIOLET)


def sundial():
    """A round pad with a mast, and the shadow that tells the time."""
    ring = lambda rx, ry, c: f'<ellipse cx="0" cy="130" rx="{rx}" ry="{ry}" fill="{c}"/>'
    pad = ring(430, 240, MID) + ring(388, 212, WHITE) + ring(330, 176, LILAC)
    shadow = path("M-8 130 L262 238 L250 268 L-8 158 Z", INK)
    mast = rect(-16, -330, 32, 480, VIOLET, 6) + rect(-46, -300, 92, 60, VIOLET, 8)
    return disc(-300, -270, 100, WHITE) + disc(-300, -270, 70, VIOLET) + pad + shadow + mast


def peaks():
    """Rows of mountains, and the skyline that finds the place."""
    sky = "M-900 -20 L-640 -120 L-430 -30 L-170 -330 L40 -110 L210 -230 L420 -10 L640 -140 L900 -30"
    back = path(sky + " V700 H-900 Z", MID)
    front = path("M-900 190 C-620 40 -420 60 -200 150 C40 250 260 60 480 90 C680 120 780 180 900 170 V700 H-900 Z", VIOLET)
    return disc(290, -300, 84, WHITE) + back + path(sky, stroke=WHITE, width=26) + front + path("M-900 330 C-500 270 -100 300 200 350 C480 390 700 350 900 330 V700 H-900 Z", INK) + disc(-170, -330, 46, WHITE) + disc(-170, -330, 30, VIOLET)



def footbridge():
    """A road to the horizon beside the sea, and the one footbridge across it."""
    sea = rect(-900, -70, 1800, 600, LILAC) + disc(-250, -300, 78, WHITE)
    hill = path("M-900 -260 C-700 -300 -480 -200 -330 -70 L-300 530 H-900 Z", MID)
    road = path("M-620 460 L-46 -70 L46 -70 L420 460 Z", INK) + "".join(path(f"M{-w - s} {y} L{w - s} {y} L{w * 1.5 - s * 1.5} {y + h} L{-w * 1.5 - s * 1.5} {y + h} Z", WHITE) for w, s, y, h in ((5, 5, 0, 40), (9, 18, 90, 70), (15, 44, 230, 130)))
    bridge = rect(-900, -190, 1240, 74, VIOLET) + rect(250, -130, 56, 330, VIOLET)
    return sea + hill + road + bridge + disc(0, -153, 74, WHITE) + disc(0, -153, 48, VIOLET)


POSTS = {"apex-topstep-trailing-drawdown": drawdown, "atr-stop-loss-multiplier": atr, "beneficial-ownership-register-by-country": doors,
         "best-time-to-trade-nq-es-futures": hours, "deflated-sharpe-ratio": sharpe, "does-rsi-work-5-minute-chart": rsi,
         "how-to-check-if-a-company-is-legit-in-uae": uae, "how-to-find-out-who-owns-a-company": owner,
         "how-to-use-gotha": proof, "how-to-use-luft": cone, "is-tradingview-backtest-accurate": coin, "maltego-alternatives": tools, "strange-aircraft-on-flightradar24": platform, "check-news-with-satellite-images": canal, "how-to-find-where-a-photo-was-taken": lines, "how-to-find-when-a-photo-was-taken": sundial, "how-to-identify-mountains-in-a-photo": peaks, "which-clue-in-a-photo-to-look-up-first": footbridge}


async def main(only=()):
    FOLDER.mkdir(parents=True, exist_ok=True)
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(executable_path=os.environ.get("CHROMIUM"))
        for shape, (w, h) in SIZES.items():
            page = await browser.new_page(viewport={"width": w, "height": h})
            for name, draw in POSTS.items():
                if only and name not in only:
                    continue
                svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="{-w / 2} {-h / 2} {w} {h}"><rect x="{-w / 2}" y="{-h / 2}" width="{w}" height="{h}" fill="{GROUND}"/>{draw()}</svg>'
                await page.set_content(f'<body style="margin:0">{svg}</body>')
                await page.screenshot(path=FOLDER / f"{name}-{shape}.png")
        await browser.close()


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1:]))
