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


def witness():
    """A picture of a house between two rocks, and behind it the same house on an older print."""
    def scene(x, y, k, sky, rock, house, ground):
        at = lambda *p: " ".join(f"{x + k * a:.0f} {y + k * b:.0f}" for a, b in zip(p[::2], p[1::2]))
        return rect(x - 300 * k, y - 210 * k, 600 * k, 420 * k, sky) + path(f"M{at(-300, 120)} L{at(-210, -40)} L{at(-120, -70)} L{at(-60, 120)} Z M{at(60, 120)} L{at(90, -110)} L{at(170, -140)} L{at(250, -20)} L{at(300, 120)} Z", rock) \
            + path(f"M{at(-85, 120)} L{at(-85, 10)} L{at(0, -60)} L{at(85, 10)} L{at(85, 120)} Z", house) + rect(x - 300 * k, y + 120 * k, 600 * k, 90 * k, ground)
    frame = lambda x, y, k, c: rect(x - 322 * k, y - 232 * k, 644 * k, 464 * k, c, 10)
    old = frame(-120, -130, .98, WHITE) + scene(-120, -130, .98, LILAC, MID, WHITE, MID)
    new = frame(110, 110, 1.0, INK) + scene(110, 110, 1.0, GROUND, VIOLET, WHITE, LILAC)
    return old + new


def suitcase():
    """A page with one line gone from it, and the line lying beside the page."""
    page = rect(-330, -350, 560, 760, INK, 30) + rect(-360, -380, 560, 760, WHITE, 30)
    rows = "".join(rect(-300, y, w, 44, LILAC, 10) for y, w in ((-310, 300), (-230, 440), (-150, 380), (150, 440), (230, 340), (310, 200)))
    hole = rect(-300, -62, 440, 150, INK, 16) + rect(-284, -46, 424, 134, VIOLET, 12)
    piece = f'<g transform="translate(262 214) rotate(-17)">{rect(-206, -60, 440, 150, INK, 16)}{rect(-220, -75, 440, 150, MID, 16)}{rect(-172, -24, 344, 48, WHITE, 10)}</g>'
    return f'<g transform="translate(-26 -14) scale(.86)"><g transform="rotate(-5) scale(.96)">{page}{rows}{hole}</g>{piece}</g>'


def oldest():
    """A shaft goes down through the layers of the ground to the one sheet that lies lowest."""
    layer = lambda y, a, fill: path(f"M-900 {y} C-600 {y - a} -350 {y + a} 0 {y} S600 {y - a} 900 {y} V600 H-900 Z", fill)
    sheet = lambda x, y, k, fill, line: rect(x - 62 * k, y - 82 * k, 124 * k, 164 * k, fill, 12) + "".join(rect(x - 36 * k, y - 46 * k + i * 36 * k, (72 if i < 2 else 44) * k, 13 * k, line, 6) for i in range(3))
    ground = layer(-190, 40, LILAC) + layer(0, 46, MID) + layer(190, 40, INK)
    loose = "".join(f'<g transform="rotate({turn} {x} {y})">' + sheet(x, y, .8, fill, line) + "</g>" for x, y, turn, fill, line in ((-250, -92, -14, WHITE, LILAC), (255, -100, 11, WHITE, LILAC), (-300, 94, 9, LILAC, MID), (290, 92, -10, LILAC, MID)))
    return ground + loose + path("M-112 -420 H112 V300 A112 112 0 0 1 -112 300 Z", GROUND) + sheet(0, 286, 1.05, VIOLET, WHITE)


def keep():
    """A web page in a preserving jar with the lid on."""
    glass = path("M-250 -190 C-330 -160 -350 -110 -350 -40 V270 C-350 340 -310 380 -240 380 H240 C310 380 350 340 350 270 V-40 C350 -110 330 -160 250 -190 Z", LILAC)
    shelf = rect(-900, 380, 1800, 200, INK)
    lid = rect(-272, -330, 544, 104, VIOLET, 20) + rect(-240, -232, 480, 50, MID, 8)
    sheet = rect(-210, -110, 420, 430, WHITE, 18) + path("M-210 -34 V-92 C-210 -102 -202 -110 -192 -110 H192 C202 -110 210 -102 210 -92 V-34 Z", INK)
    dots = "".join(disc(x, -72, 13, c) for x, c in ((-174, LILAC), (-134, MID), (-94, WHITE)))
    text = "".join(rect(-168, y, w, 28, c, 14) for y, w, c in ((8, 336, LILAC), (66, 270, LILAC), (124, 336, VIOLET), (182, 200, LILAC), (240, 300, LILAC)))
    shine = path("M-300 -60 C-304 -96 -296 -120 -276 -136", stroke=WHITE, width=22) + path("M-300 20 V190", stroke=WHITE, width=22)
    return shelf + glass + f'<g transform="rotate(-5 0 120)">{sheet}{dots}{text}</g>' + lid + shine


def rivals():
    """Four ways lead on from one aircraft. Three of them are barred, one arrives."""
    bar = lambda x, y, turn: f'<g transform="translate({x} {y}) rotate({turn})">{rect(-22, -74, 44, 148, INK, 8)}</g>'
    ways = path("M-120 10 C20 0 110 -210 250 -320", stroke=LILAC, width=46) + path("M-120 10 C40 0 140 -110 290 -130", stroke=LILAC, width=46) + path("M-120 10 C20 30 100 210 220 310", stroke=LILAC, width=46)
    plane = "M70 40 C70 12 20 0 -40 0 L-90 0 L-250 -250 L-330 -250 L-250 0 L-390 0 L-450 -84 L-510 -84 L-478 40 L-510 164 L-450 164 L-390 80 L-250 80 L-330 330 L-250 330 L-90 80 L-40 80 C20 80 70 68 70 40 Z"
    return ways + bar(262, -328, -36) + bar(304, -132, -8) + bar(230, 318, 36) + path("M-120 10 C60 20 140 72 300 72", stroke=VIOLET, width=54) + disc(310, 72, 92, VIOLET) + disc(310, 72, 38, WHITE) + f'<g transform="translate(-40 -20) scale(.72)">{path(plane, INK, INK, 30)}</g>'


def abroad():
    """A chain that runs on across the borders of several countries, with one link in sight that says whose it is."""
    lands = rect(-900, -600, 690, 1200, LILAC) + rect(-210, -600, 420, 1200, WHITE) + rect(210, -600, 690, 1200, LILAC)
    borders = "".join(path(f"M{x} -600 V600", stroke=MID, width=16, more='stroke-dasharray="46 34"') for x in (-210, 210))
    ring = lambda x, c: f'<rect x="{x - 165}" y="-105" width="330" height="210" rx="105" fill="none" stroke="{c}" stroke-width="58"/>'
    bar = lambda x: rect(x - 122, -32, 244, 64, INK, 32)
    chain = "".join(ring(x, VIOLET if x == 0 else INK) for x in (-840, -420, 0, 420, 840)) + "".join(bar(x) for x in (-630, -210, 210, 630))
    return lands + borders + f'<g transform="rotate(-14)">{chain}</g>'


def half():
    """Three vessels on a staircase. What stands at the half or higher runs over into the next one."""
    out = path("M-900 -60 H-130 V-40 H-90 V200 H190 V420 H900 V520 H-900 Z", LILAC)
    def vessel(x, y, full):
        w, h = 250, 250
        glass = path(f"M{x} {y} V{y + h - 40} Q{x} {y + h} {x + 40} {y + h} H{x + w - 40} Q{x + w} {y + h} {x + w} {y + h - 40} V{y} Z", WHITE)
        top = y + h * (1 - full)
        water = path(f"M{x} {top} V{y + h - 40} Q{x} {y + h} {x + 40} {y + h} H{x + w - 40} Q{x + w} {y + h} {x + w} {y + h - 40} V{top} Z", VIOLET)
        return glass + water
    a, b, c = (-400, -310), (-120, -50), (160, 170)
    out += vessel(*a, .55) + vessel(*b, .55) + vessel(*c, .3)
    for x, y, drop in ((-150, -185, 250), (130, 75, 268)):
        out += path(f"M{x - 20} {y + 23} H{x + 62} Q{x + 100} {y + 23} {x + 100} {y + 62} V{y + drop}", stroke=VIOLET, width=46)
    for x, y in (a, b, c):
        out += path(f"M{x} {y} V{y + 210} Q{x} {y + 250} {x + 40} {y + 250} H{x + 210} Q{x + 250} {y + 250} {x + 250} {y + 210} V{y + 172}", stroke=INK, width=24) + path(f"M{x + 250} {y} V{y + 125}", stroke=INK, width=24)
    return f'<g transform="translate(-6 -18) scale(.92)">{out}</g>'


def hull():
    """The stern of a ship: two lines painted over, and the short one below them still there."""
    house = rect(-170, -450, 340, 220, WHITE) + "".join(rect(x, -372, 52, 46, VIOLET, 6) for x in (-132, -62, 10, 80))
    hull = path("M-385 -230 H385 C385 20 360 190 290 330 H-290 C-360 190 -385 20 -385 -230 Z", INK)
    old = rect(-250, -140, 500, 92, VIOLET, 8) + rect(-180, -18, 360, 66, VIOLET, 8)
    number = rect(-130, 84, 260, 46, WHITE, 8)
    swell = "M-800 262 Q-700 202 -600 262 T-400 262 T-200 262 T0 262 T200 262 T400 262 T600 262 T800 262 V450 H-800 Z"
    return house + hull + old + number + path(swell, LILAC)


def cartao():
    """A table in which one row has been pulled out."""
    out = rect(-390, -370, 650, 900, WHITE, 28) + rect(-390, -370, 650, 84, INK, 28) + rect(-390, -330, 650, 44, INK)
    for y, widths in [(-235, (230, 120, 176)), (-105, (120, 256, 150)), (190, (180, 130, 216)), (320, (256, 170, 100))]:
        x = -344
        for i, w in enumerate(widths):
            out += rect(x, y, w, 64, MID if i == 1 else LILAC, 32)
            x += w + 16
    out += rect(-270, 8, 690, 134, VIOLET, 24)
    return out + rect(-226, 43, 216, 64, LILAC, 32) + rect(6, 43, 130, 64, LILAC, 32) + disc(346, 75, 38, WHITE)


def shelton():
    """A wall of letter boxes, and a thread between two of them."""
    out, w, h, lit = "", 244, 214, ((0, 2), (2, 4))
    for row in range(3):
        for col in range(7):
            x, y, on = (col - 3) * 276 - w / 2, (row - 1) * 246 - h / 2, (row, col) in lit
            out += rect(x, y, w, h, VIOLET if on else LILAC, 16) + rect(x + 46, y + 46, w - 92, 30, WHITE if on else MID, 15)
    (ax, ay), (bx, by) = (((col - 3) * 276, (row - 1) * 246 - h / 2 + 61) for row, col in lit)
    return out + path(f"M{ax} {ay} C{ax} {ay + 330} {bx - 300} {by + 190} {bx} {by}", stroke=INK, width=26) + disc(ax, ay, 30, INK) + disc(bx, by, 30, INK)


def myself():
    """Somebody seen from behind in front of a round mirror, and the reflection is put together from pieces."""
    glass = disc(0, -60, 372, INK) + disc(0, -60, 330, WHITE)
    shape = "M0 -262 A96 96 0 0 1 0 -70 A96 96 0 0 1 0 -262 Z M-190 190 V98 C-190 -6 -110 -40 0 -40 C110 -40 190 -6 190 98 V190 Z"
    step, tiles = 76, ""
    for row in range(-4, 4):
        for col in range(-3, 3):
            x, y = col * step, row * step + 42
            fill = {(-3, 0): MID, (-2, 1): MID, (1, -1): LILAC, (-1, -3): MID, (0, -2): LILAC, (1, 2): LILAC, (-3, 2): LILAC, (0, 1): MID}.get((col, row), VIOLET)
            tiles += rect(x + 3, y + 3, step - 6, step - 6, fill, 8)
    mirror = f'<clipPath id="bust"><path d="{shape}"/></clipPath><g clip-path="url(#bust)">{tiles}</g>'
    loose = f'<g transform="translate(196 -150) rotate(16)">{rect(-35, -35, 70, 70, VIOLET, 8)}</g><g transform="translate(-214 -96) rotate(-12)">{rect(-35, -35, 70, 70, MID, 8)}</g>'
    viewer = path("M-330 470 C-330 300 -230 262 -120 262 H120 C230 262 330 300 330 470 Z", INK, GROUND, 26) + path("M-62 300 V216 H62 V300 Z", INK) + disc(0, 168, 128, GROUND) + disc(0, 168, 114, INK)
    return rect(-800, 330, 1600, 120, LILAC) + glass + mirror + loose + viewer


def namesake():
    """Two people behind one name plate."""
    def bust(x, coat, face):
        return path(f"M{x - 200} 450 V230 C{x - 200} 90 {x - 120} 20 {x} 20 C{x + 120} 20 {x + 200} 90 {x + 200} 230 V450 Z", coat) + disc(x, -150, 138, face)
    # a hat with its brim turned up, as sailors of the 1760s wore it
    hat = path("M-376 -262 C-330 -214 -272 -200 -212 -200 C-152 -200 -94 -214 -48 -262 C-98 -266 -112 -338 -212 -338 C-312 -338 -326 -266 -376 -262 Z", INK)
    plate = rect(-396, 164, 800, 196, INK, 26) + rect(-410, 150, 800, 196, WHITE, 26) + rect(-340, 198, 380, 44, VIOLET, 22) + rect(80, 198, 240, 44, VIOLET, 22) + rect(-340, 272, 260, 30, LILAC, 15)
    return bust(212, LILAC, MID) + bust(-212, MID, VIOLET) + hat + plate


def handle():
    """Two posts, and the clock inside one of them."""
    import math
    back = rect(-60, -372, 430, 300, LILAC, 56) + path("M250 -110 L350 10 L330 -140 Z", LILAC) + rect(20, -300, 270, 40, WHITE, 20) + rect(150, -228, 150, 40, WHITE, 20)
    front = rect(-386, -210, 620, 500, INK, 90) + path("M-290 250 L-340 400 L-130 270 Z", INK)
    x, y = -76, 40
    face = disc(x, y, 196, VIOLET) + disc(x, y, 158, WHITE)
    for k in range(12):
        a = math.radians(30 * k); r = 11 if k % 3 == 0 else 6
        face += disc(round(x + 126 * math.sin(a), 1), round(y - 126 * math.cos(a), 1), r, MID)
    hand = lambda deg, long, w, c: path(f"M{x} {y} L{x + long * math.sin(math.radians(deg)):.1f} {y - long * math.cos(math.radians(deg)):.1f}", stroke=c, width=w)
    return back + front + face + hand(222, 74, 26, INK) + hand(150, 104, 20, VIOLET) + disc(x, y, 20, INK)


def archive():
    """A shelf of closed volumes, and one drawn out with a slip of paper in it."""
    out = rect(-800, 300, 1600, 150, LILAC)
    for x, h, w in ((-790, 500, 130), (-650, 560, 110), (-530, 470, 140), (-380, 540, 120), (-250, 500, 120), (130, 540, 130), (270, 470, 120), (400, 560, 130), (540, 500, 110), (660, 540, 140)):
        out += rect(x, 300 - h, w, h, INK, 14) + rect(x, 300 - h + 70, w, 22, MID) + rect(x, 226, w, 22, MID)
    out += path("M-30 -250 V-395 L34 -355 L98 -395 V-250 Z", WHITE)
    out += rect(-112, -290, 224, 680, VIOLET, 18) + rect(-112, -214, 224, 24, LILAC) + rect(-112, 210, 224, 24, LILAC)
    return out + rect(-72, -120, 144, 190, WHITE, 10) + rect(-44, -76, 88, 22, INK, 8) + rect(-44, -28, 88, 22, INK, 8) + rect(-44, 20, 54, 22, INK, 8)


def domain():
    """A web page stands like a screen in a room. Hands hold it from behind, and two shoes show below."""
    floor = rect(-900, 300, 1800, 300, LILAC)
    leg = lambda x, way: rect(x - 42, 120, 84, 190, INK) + path(f"M{x - 46 * way} 352 V286 H{x + 46 * way} C{x + 60 * way} 312 {x + 138 * way} 300 {x + 142 * way} 352 Z", VIOLET)
    page = rect(-330, -330, 660, 520, WHITE, 26) + path("M-330 -226 V-304 A26 26 0 0 1 -304 -330 H304 A26 26 0 0 1 330 -304 V-226 Z", INK)
    dots = "".join(disc(x, -278, 15, c) for x, c in ((-122, LILAC), (-76, MID), (-30, WHITE))) + rect(10, -294, 130, 32, MID, 16)
    words = rect(-278, -172, 250, 190, LILAC, 12) + "".join(rect(18, y, w, 32, LILAC, 16) for y, w in ((-172, 260), (-118, 200), (-64, 260), (-10, 150))) + "".join(rect(-278, y, w, 32, LILAC, 16) for y, w in ((64, 556), (120, 400)))
    hand = lambda x: "".join(rect(x + k * 47, -372 + (10 if k in (0, 3) else 0), 41, 104 - (14 if k in (0, 3) else 0), VIOLET, 20) for k in range(4))
    return floor + leg(-120, -1) + leg(120, 1) + page + dots + words + hand(-344) + hand(162)


def exposed():
    """A suitcase that is shut, and a sleeve and a tie that hang out of it."""
    floor = rect(-900, 300, 1800, 300, LILAC)
    handle = path("M-110 -226 V-300 A40 40 0 0 1 -70 -340 H70 A40 40 0 0 1 110 -300 V-226", stroke=INK, width=44)
    case = rect(-390, -230, 780, 540, VIOLET, 54) + rect(-390, 10, 780, 30, INK)
    straps = "".join(rect(x - 34, -230, 68, 540, MID) + rect(x - 52, -16, 104, 84, WHITE, 14) + rect(x - 24, 8, 48, 36, INK, 8) for x in (-250, 250))
    sleeve = path("M-150 28 L-20 28 L-44 300 L-158 292 Z", WHITE) + path("M-163 292 L-39 301 L-44 372 L-168 362 Z", INK)
    tie = path("M74 28 H134 L178 300 L118 384 L56 300 Z", INK) + path("M82 92 L142 72 L147 104 L79 128 Z M72 180 L157 152 L163 186 L67 218 Z M60 272 L171 236 L176 272 L58 308 Z", LILAC)
    return floor + handle + case + straps + sleeve + tie


def header():
    """An envelope with its row of postmarks, one upon the other, and a clock hand in each."""
    envelope = rect(-384, -196, 780, 500, INK, 34) + rect(-400, -214, 780, 500, WHITE, 34)
    flap = path("M-366 -190 L-10 70 L346 -190", stroke=LILAC, width=30)
    def mark(x, y, r, colour, hour, minute):
        hand = lambda a, l: f"L{x + l * math.sin(math.radians(a)):.0f} {y - l * math.cos(math.radians(a)):.0f}"
        return disc(x, y, r + 20, WHITE) + disc(x, y, r, colour) + disc(x, y, r - 30, WHITE) + path(f"M{x} {y} {hand(hour, r * .42)} M{x} {y} {hand(minute, r * .6)}", stroke=colour, width=26)
    return f'<g transform="translate(-16 -22) rotate(-4) scale(.95)">{envelope}{flap}{mark(-196, 196, 128, MID, 240, 0)}{mark(36, 176, 128, INK, 320, 90)}{mark(262, 190, 148, VIOLET, 40, 180)}</g>'


def trail():
    """One coin rolls up to a wall, and behind the wall all coins are the same."""
    out = rect(10, -470, 830, 940, INK)
    for x in (90, 230, 370, 510, 650):
        for y in (-350, -210, -70, 70, 210, 350):
            out += disc(x, y, 50, LILAC)
    out += "".join(disc(x, 0, 17, MID) for x in range(-860, -380, 62))
    return out + disc(-210, 0, 160, VIOLET) + disc(-210, 0, 122, GROUND) + disc(-210, 0, 92, VIOLET)


def helper():
    """A dome that exists only as measured points, over ground with a gap in it. The highest point is the answer."""
    out = rect(-800, 250, 500, 200, INK) + rect(300, 250, 500, 200, INK)
    for k in range(1, 8):
        a = math.radians(180 - (k - 1) * 30)
        out += disc(round(330 * math.cos(a), 1), round(140 - 400 * math.sin(a), 1), 88 if k == 4 else 58, VIOLET if k == 4 else MID)
    return out


def four():
    """A rowing boat from above: three at the oars and one who steers."""
    water = rect(-1400, -1000, 2800, 2000, LILAC)
    water += "".join(path(f"M{x} {y} h{w}", stroke=MID, width=16) for x, y, w in ((-560, -330, 170), (250, 330, 190), (-520, 300, 120), (330, -310, 130)))
    oars = ""
    for x, side in ((-190, -1), (0, 1), (190, -1)):
        oars += path(f"M{x} {20 * side} L{x + 96} {318 * side}", stroke=INK, width=20) + path(f"M{x + 84} {272 * side} L{x + 118} {378 * side}", stroke=INK, width=58)
    hull = path("M-470 0 C-400 -112 -250 -128 0 -128 C250 -128 400 -98 520 0 C400 98 250 128 0 128 C-250 128 -400 112 -470 0 Z", WHITE)
    seats = "".join(rect(x - 20, -104, 40, 208, GROUND, 8) for x in (-190, 0, 190))
    crew = "".join(disc(x, 0, 66, INK) for x in (-190, 0, 190)) + disc(-352, 0, 66, VIOLET)
    return f'<g transform="rotate(-24) scale(.8)">{water}{oars}{hull}{seats}{crew}</g>'


def crystal():
    """A crystal ball on its stand, and in it the front page of a newspaper."""
    ball = disc(0, -60, 318, LILAC)
    stand = path("M-176 196 H176 L250 372 H-250 Z", INK) + rect(-800, 372, 1600, 90, INK)
    page = rect(-142, -250, 284, 372, "#ffffff", 10)
    lines = rect(-112, -218, 224, 34, INK, 4) + rect(-112, -160, 224, 118, VIOLET, 4)
    for y in (-18, 14, 46, 78):
        lines += rect(-112, y, 100, 14, INK, 4) + rect(12, y, 100, 14, INK, 4)
    return ball + stand + page + lines


def ledge():
    """A ball leaves a high ledge and passes the shelf that was meant to catch it."""
    left = path("M-800 -130 H-170 V450 H-800 Z", INK)
    floor = rect(-170, 330, 970, 130, INK)
    shelf = rect(-170, 40, 250, 46, VIOLET) + rect(330, 40, 470, 46, VIOLET)
    arc = path("M-300 -226 C-120 -420 205 -330 205 190", stroke=LILAC, width=46)
    return left + floor + arc + shelf + disc(-300, -222, 62, LILAC) + disc(205, 238, 92, VIOLET)


def fifth():
    """A coin with a fifth of it lifted out as the bet."""
    def wedge(a, b, r, fill, dx=0, dy=0):
        x1, y1, x2, y2 = (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), r * math.cos(math.radians(b)), r * math.sin(math.radians(b)))
        return f'<path transform="translate({dx} {dy})" d="M0 0 L{x1:.1f} {y1:.1f} A{r} {r} 0 {1 if b - a > 180 else 0} 1 {x2:.1f} {y2:.1f} Z" fill="{fill}"/>'
    floor = rect(-800, 350, 1600, 100, LILAC)
    a, b = -90, -18  # a fifth of the circle
    coin = "".join(wedge(b, 360 + a, r, fill, -24, 50) for r, fill in ((300, INK), (238, MID), (214, INK)))
    bet = "".join(wedge(a, b, r, fill, 48, -48) for r, fill in ((300, VIOLET), (238, LILAC), (214, VIOLET)))
    return floor + coin + bet


def pendulum():
    """A pendulum, the whole width of its swing, and a post just out of its reach."""
    R, top, left, a = 640, -400, -48, math.radians(33)
    at = lambda r, angle: f"{left + r * math.sin(math.radians(angle)):.0f} {top + r * math.cos(math.radians(angle)):.0f}"
    out = rect(-800, 330, 1600, 120, INK) + path(f"M{left} {top} L{at(R, -33)} A{R} {R} 0 0 0 {at(R, 33)} Z", LILAC)
    bx, by = (float(v) for v in at(R * .84, -20).split())
    out += path(f"M{left} {top} L{bx} {by}", stroke=INK, width=22) + disc(bx, by, 84, INK) + disc(left, top, 40, INK)
    return out + rect(318, -60, 62, 392, VIOLET, 14)


def toll():
    """A coin in two halves that no longer meet, and the strip between them that somebody keeps."""
    left = path("M-52 -372 A322 322 0 0 0 -52 272 Z", INK)
    right = path("M52 -272 A322 322 0 0 1 52 372 Z", VIOLET)
    return rect(-52, -450, 104, 900, LILAC) + left + right


def barrel():
    """Barrels on a floor, and the one that went through it."""
    def barrel(x, top, fill, hoop, w=206, h=310):
        a, b = w / 2, w / 2 + 34
        out = path(f"M{x - a + 20} {top} H{x + a - 20} Q{x + a} {top} {x + a + 4} {top + 20} Q{x + b + 12} {top + h / 2} {x + a + 4} {top + h - 20} Q{x + a} {top + h} {x + a - 20} {top + h} H{x - a + 20} Q{x - a} {top + h} {x - a - 4} {top + h - 20} Q{x - b - 12} {top + h / 2} {x - a - 4} {top + 20} Q{x - a} {top} {x - a + 20} {top} Z", fill)
        for y, grow in ((top + 78, 17), (top + h - 104, 17)):
            out += rect(x - a - grow, y, w + 2 * grow, 26, hoop)
        return out
    out = rect(-800, 10, 1600, 54, INK)
    out += rect(-152, 10, 304, 54, GROUND)
    for x in (-608, -304, 304, 608):
        out += barrel(x, -300, LILAC, MID)
    return out + barrel(0, 92, VIOLET, LILAC)


def nine():
    """Nine balls on one board, and the board stands on one point."""
    floor = rect(-800, 330, 1600, 120, INK)
    post = path("M0 30 L150 330 H-150 Z", VIOLET)
    balls = "".join(disc(-360 + 90 * k, -78, 43, INK if k % 2 == 0 else MID) for k in range(9))
    board = f'<g transform="rotate(14 0 20)">{rect(-440, -35, 880, 62, LILAC, 14)}{balls}</g>'
    return floor + post + board


def margin():
    """Ten slabs on top of each other: nine are borrowed, and the one at the bottom, which carries them, is the trader's own."""
    floor = rect(-800, 330, 1600, 120, LILAC)
    own = rect(-70, 266, 140, 64, VIOLET, 10)
    lean = (0, 5, 12, 22, 35, 52, 73, 98, 127)
    borrowed = "".join(rect(-190 + x, 200 - 66 * k, 380, 58, INK, 10) for k, x in enumerate(lean))
    return floor + own + borrowed


def doubled():
    """A bucket on a rope that swings, and more than half of what was in it lies on the ground."""
    a = math.radians(24)
    turn = lambda x, y: (x * math.cos(a) - y * math.sin(a) - 60, x * math.sin(a) + y * math.cos(a) - 20)
    P = lambda points: "M" + " L".join("%.0f %.0f" % turn(x, y) for x, y in points) + " Z"
    bucket = P([(-190, -150), (190, -150), (138, 190), (-138, 190)])
    hx, hy = turn(0, -330)
    l, r = turn(-176, -150), turn(176, -150)
    out = rect(-800, 330, 1600, 120, LILAC)
    out += path("M-50 330 C-50 292 90 300 140 288 C210 270 310 280 352 300 C392 312 422 302 422 330 Z", VIOLET)
    out += path("M%.0f %.0f L%.0f %.0f" % (hx, hy, hx + 330 * math.sin(a), hy - 330 * math.cos(a)), stroke=INK, width=22)
    out += path("M%.0f %.0f L%.0f %.0f L%.0f %.0f" % (*l, hx, hy, *r), stroke=INK, width=22)
    out += '<clipPath id="in"><path d="%s"/></clipPath>' % bucket
    out += path(bucket, WHITE) + '<g clip-path="url(#in)">' + rect(-400, 40, 800, 400, VIOLET) + "</g>"
    out += path(bucket, stroke=INK, width=40)
    for x, y, s in ((232, 10, 36), (262, 138, 30), (244, 240, 22)):
        out += path(f"M{x} {y - 2 * s} C{x + .5 * s} {y - s} {x + s} {y - .5 * s} {x + s} {y} A{s} {s} 0 0 1 {x - s} {y} C{x - s} {y - .5 * s} {x - .5 * s} {y - s} {x} {y - 2 * s} Z", VIOLET)
    return out


def evaluation():
    """A coin taken for a walk on a lead. The hand at the other end is somebody else's."""
    ground = rect(-800, 330, 1600, 120, INK)
    coin = disc(-150, 90, 240, MID) + disc(-182, 90, 240, LILAC) + path("M-182 -82 A172 172 0 1 0 -182 262 A172 172 0 1 0 -182 -82 Z", stroke=MID, width=20) + rect(-206, -4, 48, 188, MID, 24)
    collar = path("M-346 -50 C-290 16 -80 16 -18 -50", stroke=INK, width=46) + disc(-30, 2, 27, WHITE) + disc(-30, 2, 12, INK)
    lead = path("M-30 2 C60 190 200 60 268 -184", stroke=VIOLET, width=24)
    sleeve = path("M330 -226 L820 -420", stroke=INK, width=170) + path("M322 -222 L366 -240", stroke=WHITE, width=176)
    hand = path("M252 -196 L306 -217", stroke=VIOLET, width=132, more='stroke-linecap="round"') + "".join(path(f"M{206 + 15 * k} {-236 + 37 * k} l38 -15", stroke=MID, width=33, more='stroke-linecap="round"') for k in range(4))
    return sleeve + ground + coin + collar + lead + hand


def hidden():
    """Candles of a day, and the rest of it behind a closed blind."""
    day = ((-366, 40, 130), (-288, -20, 120), (-210, -90, 140), (-132, -50, 100), (-54, 20, 150))
    candles = "".join(rect(x - 4, y - 50, 8, h + 100, INK, 4) + rect(x - 25, y, 50, h, INK if k % 2 else VIOLET, 8) for k, (x, y, h) in enumerate(day))
    return candles + curtain()


def curtain():
    """The closed blind of the blind days, in the right half."""
    return "".join(rect(18, -212 + 62 * k, 366, 50, LILAC, 8) for k in range(7)) + rect(2, -246, 398, 26, INK, 8) + rect(197, 228, 8, 50, INK, 4) + disc(201, 288, 16, VIOLET)


def lent():
    """Five coins, of which one is the trader's own, in front of a closed blind."""
    coins = "".join(rect(-366 + x, 150 - 78 * k, 270, 64, INK if k else VIOLET, 32) for k, x in enumerate((20, 0, 34, 8, 26)))
    return coins + curtain()


def valley():
    """A valley filled up to a line: the ball has rolled up the slope, but not far enough to come out of it."""
    fill = path("M-320 -70 L320 -70 L0 310 Z", fill=LILAC)
    line = rect(-330, -82, 660, 26, MID)
    ground = path("M-900 -210 L-420 -210 L0 310 L420 -210 L900 -210 L900 500 L-900 500 Z", fill=INK)
    way = path("M-2 214 L46 154", stroke=WHITE, width=17, more=' stroke-linecap="round" stroke-dasharray="0.1 36"')
    return fill + line + ground + way + disc(88, 88, 72, VIOLET)


def melting():
    """Four candles at four hours of one afternoon. They burn down slowly at first, and the last one is a pool with a flame."""
    floor = 300
    out = rect(-800, floor, 1600, 150, INK)
    for x, h in ((-312, 540), (-127, 420), (58, 260)):
        out += rect(x - 68, floor - h, 136, h, LILAC, 16) + rect(x - 7, floor - h - 44, 14, 50, INK, 7)
        out += path(f"M{x - 68} {floor - h + 30} v64 a19 19 0 0 0 38 0 v-50 Z", LILAC)
    x = 262
    out += path(f"M{x - 118} {floor} C{x - 118} {floor - 46} {x - 70} {floor - 62} {x} {floor - 62} C{x + 70} {floor - 62} {x + 118} {floor - 46} {x + 118} {floor} Z", LILAC)
    out += rect(x - 7, floor - 106, 14, 50, INK, 7)
    return out + path(f"M{x} {floor - 326} C{x + 60} {floor - 236} {x + 78} {floor - 196} {x + 78} {floor - 164} A78 78 0 0 1 {x - 78} {floor - 164} C{x - 78} {floor - 196} {x - 60} {floor - 236} {x} {floor - 326} Z", VIOLET)


def needle():
    """A gauge whose needle has swung far to the right, above a counter that is still empty."""
    at = lambda r, a: f"{r * math.sin(math.radians(a)):.0f} {170 - r * math.cos(math.radians(a)):.0f}"
    def ring(a, b, colour, r=430, w=130):
        big = 1 if b - a > 180 else 0
        return path(f"M{at(r, a)} A{r} {r} 0 {big} 1 {at(r, b)} L{at(r - w, b)} A{r - w} {r - w} 0 {big} 0 {at(r - w, a)} Z", colour)
    out = rect(-800, 330, 1600, 120, INK) + ring(-90, 24, LILAC) + ring(30, 90, VIOLET)
    out += path(f"M{at(52, -36)} L{at(392, 54)} L{at(52, 144)} Z", INK) + disc(0, 170, 74, INK) + disc(0, 170, 26, WHITE)
    return out


def twentieth():
    """Twenty contracts at five cents, and one of them came true: nineteen stay on the counter, the twentieth is lifted out."""
    counter = rect(-800, 306, 1600, 160, LILAC)
    slips = ""
    for row in range(4):
        for k in range(5):
            x, y = -270 + 112 * k, 214 - 112 * row
            slips += rect(x, y - 150, 92, 92, VIOLET, 12) if (row, k) == (3, 3) else rect(x, y, 92, 92, INK, 12)
    return counter + slips


def cups():
    """Three cups upside down on a table. Two are shut, and through the third one you can see the ball."""
    def cup(x, fill, rim):
        return path(f"M{x - 88} -190 H{x + 88} L{x + 138} 210 H{x - 138} Z", fill, fill, 24) + rect(x - 164, 176, 328, 54, rim, 27)
    out = rect(-800, 230, 1600, 220, INK)
    out += cup(-560, MID, VIOLET) + cup(560, MID, VIOLET)
    return out + cup(0, WHITE, LILAC) + disc(0, 78, 98, VIOLET)


def gap():
    """A share closed high in the evening and begins far below in the morning, past the line that had been expected. The rest of the day is behind the blind."""
    evening = "".join(rect(x - 4, y - 44, 8, h + 88, INK, 4) + rect(x - 25, y, 50, h, INK if k % 2 else VIOLET, 8) for k, (x, y, h) in enumerate(((-366, -186, 120), (-288, -226, 130), (-210, -196, 110))))
    lines = "".join(rect(-392 + 62 * k, y, 36, 14, MID, 7) for y in (30,) for k in range(6))
    morning = rect(-88, 96, 8, 200, INK, 4) + rect(-109, 130, 50, 120, VIOLET, 8)
    return evening + lines + morning + curtain()


def alarm():
    """An alarm clock that goes off at half past eight, a little above the floor it stood on."""
    at = lambda r, a: (r * math.sin(math.radians(a)), 20 - r * math.cos(math.radians(a)))
    def bell(side):
        x, y = at(330, 38 * side)
        a = 38 * side
        return f'<g transform="translate({x:.0f} {y:.0f}) rotate({a})">' + path("M-105 30 A105 105 0 0 1 105 30 Z", LILAC) + rect(-14, -112, 28, 40, INK) + "</g>"
    out = rect(-800, 330, 1600, 120, INK)
    for side in (-1, 1):
        (x0, y0), (x1, y1) = at(230, 180 - 35 * side), at(330, 180 - 38 * side)
        out += path(f"M{x0:.0f} {y0:.0f} L{x1:.0f} {y1:.0f}", stroke=INK, width=44) + bell(side)
        for k, r in enumerate((372, 424)):  # it rings
            a, b = at(r, side * (78 - 4 * k)), at(r, side * (102 + 4 * k))
            out += path(f"M{a[0]:.0f} {a[1]:.0f} A{r} {r} 0 0 {1 if side > 0 else 0} {b[0]:.0f} {b[1]:.0f}", stroke=MID, width=20)
    out += disc(0, 20, 270, VIOLET) + disc(0, 20, 212, WHITE)
    for k in range(12):
        x, y = at(178, 30 * k)
        out += disc(x, y, 9 if k % 3 else 14, MID)
    h, m = at(104, 255), at(150, 180)  # half past eight
    out += path(f"M0 20 L{h[0]:.0f} {h[1]:.0f}", stroke=INK, width=30) + path(f"M0 20 L{m[0]:.0f} {m[1]:.0f}", stroke=INK, width=22) + disc(0, 20, 26, INK)
    return out


def sheets():
    """Two sheets of news, one behind the other: the same lines on both, and the seal only on the one in front."""
    def sheet(x, y, paper, line):
        out = rect(x, y, 380, 560, paper)
        for k, w in enumerate((280, 280, 180)):
            out += rect(x + 50, y + 62 + 66 * k, w, 30, line)
        return out
    out = rect(-800, 300, 1600, 150, INK)
    out += sheet(-330, -340, LILAC, WHITE) + sheet(-50, -230, WHITE, INK)
    return out + disc(216, 196, 92, VIOLET) + disc(216, 196, 44, WHITE)


def funnel():
    """Everybody has to go through the same narrow door, and at the same minute."""
    wall = "L330 -40 L78 200 V450 H800 V-40 Z"
    out = path("M800 -40 " + wall, INK) + path("M-800 -40 L-330 -40 L-78 200 V450 H-800 Z", INK)
    for x, y, r, fill in [(-118, -66, 150, VIOLET), (172, -112, 128, LILAC), (34, -322, 112, MID), (-262, -296, 92, LILAC), (262, -330, 78, VIOLET), (0, 148, 60, LILAC), (0, 330, 60, VIOLET)]:
        out += disc(x, y, r, fill)
    return out


def step():
    """Friday's price and Monday's, a step apart, and over the gap between them the price of the weekend, climbing late."""
    out = rect(-800, 190, 570, 260, INK) + rect(250, -110, 550, 560, VIOLET)
    for x, y, r, fill in [(-158, 128, 50, LILAC), (-34, 104, 50, LILAC), (88, 0, 62, MID), (196, -196, 84, INK)]:
        out += disc(x, y, r, fill)
    return out


def frame():
    """Bars of different length around one line, and a pale frame for the one that hasn't come yet."""
    out = rect(-800, -8, 1600, 16, INK)
    for x, up, down in [(-655, 60, 90), (-500, 110, 50), (-370, 80, 110), (-240, 190, 130), (-110, 250, 200), (20, 190, 270)]:
        out += rect(x - 42, -up, 84, up + down, INK if x != 20 else MID, 14)
    out += rect(110, -320, 250, 640, LILAC, 22) + rect(110, -320, 250, 34, VIOLET, 17) + rect(110, 286, 250, 34, VIOLET, 17)
    return out + rect(110, -8, 250, 16, INK) + disc(235, 0, 50, VIOLET)


POSTS = {"apex-topstep-trailing-drawdown": drawdown, "atr-stop-loss-multiplier": atr, "beneficial-ownership-register-by-country": doors,
         "best-time-to-trade-nq-es-futures": hours, "deflated-sharpe-ratio": sharpe, "does-rsi-work-5-minute-chart": rsi,
         "how-to-check-if-a-company-is-legit-in-uae": uae, "how-to-find-out-who-owns-a-company": owner,
         "how-to-use-gotha": proof, "how-to-use-luft": cone, "is-tradingview-backtest-accurate": coin, "maltego-alternatives": tools, "strange-aircraft-on-flightradar24": platform, "check-news-with-satellite-images": canal, "how-to-find-where-a-photo-was-taken": lines, "how-to-find-when-a-photo-was-taken": sundial, "how-to-identify-mountains-in-a-photo": peaks, "which-clue-in-a-photo-to-look-up-first": footbridge, "how-to-check-if-an-image-is-ai-generated": witness,
         "how-to-start-an-osint-investigation": suitcase, "how-to-find-the-oldest-page-about-something": oldest,
         "how-to-save-a-web-page-as-evidence": keep,
         "how-to-test-rival-explanations": rivals,
         "how-to-follow-a-company-owner-abroad": abroad, "ofac-50-percent-rule-example": half,
         "how-to-find-out-who-owns-a-ship": hull, "how-to-search-government-spending-in-another-language": cartao,
         "companies-registered-at-the-same-address": shelton, "how-to-find-out-what-is-online-about-me": myself,
         "how-to-tell-two-people-with-the-same-name-apart": namesake, "how-to-find-accounts-by-username": handle,
         "how-to-find-a-person-in-national-archives": archive, "how-to-find-out-who-is-behind-a-website": domain,
         "how-to-see-what-a-company-exposes-online": exposed, "how-to-read-email-headers": header,
         "how-to-trace-a-bitcoin-payment": trail, "how-to-use-ai-agents-for-osint": helper,
         "osint-ctf-team-roles": four,
         "why-tomorrows-news-is-not-enough": crystal,
         "market-limit-and-stop-orders": ledge,
         "how-much-to-bet": fifth,
         "where-to-put-a-stop-loss": pendulum,
         "what-a-trade-costs": toll,
         "what-one-futures-contract-moves": barrel,
         "how-many-bets-do-you-hold": nine,
         "how-liquidation-price-works": margin,
         "why-leveraged-etfs-lose-money": doubled,
         "how-to-size-a-prop-firm-evaluation": evaluation,
         "trade-a-hidden-real-day": hidden,
         "trade-a-hidden-day-with-5x-leverage": lent,
         "how-to-find-the-expected-move-from-options": valley,
         "do-0dte-options-make-money": melting,
         "why-the-vix-jumped-to-65": needle,
         "are-prediction-market-prices-accurate": twentieth,
         "insider-trading-on-prediction-markets": cups,
         "trade-a-hidden-day-after-earnings": gap,
         "how-to-trade-cpi-and-fed-days": alarm,
         "how-to-trade-breaking-news": sheets,
         "who-has-to-sell-at-the-close": funnel,
         "what-weekend-prices-say-about-monday": step,
         "how-to-forecast-tomorrows-range": frame}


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
