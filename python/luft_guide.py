"""Takes the numbered pictures of the article "How to use Luft" and of the help of Luft from a running copy with live prices and practice money.

    CHROMIUM=<path> uv run --with playwright --with pillow python python/luft_guide.py http://localhost:8895 [ticket,cone,...]

"running" needs an open practice trade. "journal", "trade" and "listen" need a history of some weeks. Writes src/assets/guide/luft-*.webp.
"""
from marks import main

WIDE = (1180, 800)


def tab(name):
    def do(page, phone):
        page.locator(f'#panel .tabs button:has-text("{name}")').first.click()
        page.wait_for_timeout(2500)
    return do


def plain(page, phone, tf="1h"):
    """One chart, as a new user sees it. Luft remembers the layout of the last visit."""
    if not phone and page.locator("#grid .view").count() > 1:
        page.locator("[data-do=layout]").first.click()
        page.locator("text=One chart").first.click()
        page.wait_for_timeout(1500)
    page.locator(f'#bar button:text-is("{tf}")').first.click()
    page.wait_for_timeout(2000)


def ticket(page, phone):
    plain(page, phone)
    tab("Trade")(page, phone)
    page.fill("#risk", "250")
    page.keyboard.press("Tab")
    page.wait_for_timeout(2500)


def cone(page, phone):
    plain(page, phone, "5m")


def press(*steps, wait=1500):
    def do(page, phone):
        for s in steps:
            page.locator(s).first.click()
            page.wait_for_timeout(wait)
    return do


def leverage(page, phone):
    ticket(page, phone)
    page.locator("[data-do2=lever]").first.click()
    page.wait_for_timeout(2500)


def search(page, phone):
    page.keyboard.press("Meta+k")
    page.wait_for_timeout(500)
    page.keyboard.type("gold", delay=40)
    page.wait_for_timeout(2500)


def limits(page, phone):
    for name, value in (("Trades per day", "6"), ("Pause after losses in a row", "3"), ("Length of the pause, min", "30")):
        page.get_by_label(name).fill(value)
    page.wait_for_timeout(500)


def lab(page, phone):
    page.locator("text=Buy the dip in a rising market").first.click()
    page.wait_for_timeout(500)


def read(page, phone):
    lab(page, phone)
    page.locator('button:has-text("Read it")').first.click()
    page.wait_for_timeout(6000)


def test(page, phone):
    read(page, phone)
    page.locator('button:has-text("Test it")').first.click()
    page.locator(".labverdict").first.wait_for(timeout=60000)
    page.wait_for_timeout(2500)
    page.evaluate("document.querySelector('#labresult').scrollIntoView({block: 'start'}); scrollBy(0, -12)")
    page.wait_for_timeout(500)


def replay(page, phone):
    test(page, phone)
    page.locator('button:has-text("Replay")').first.click()
    page.wait_for_timeout(6000)


def one(page, phone):
    page.evaluate("""() => { const gain = (r) => Number((r.textContent.match(/\\+\\$([\\d,.]+\\.\\d\\d)/) || [0, '0'])[1].replace(/,/g, ''));
      [...document.querySelectorAll('tbody#trades tr')].slice(0, 20).sort((a, b) => gain(b) - gain(a))[0].click(); }""")          # one that reached its target shows more than one that went nowhere
    page.wait_for_timeout(2500)
    page.evaluate("document.querySelector('#detail').scrollIntoView({block: 'start'})")


def heading(text, above=30):
    def do(page, phone):
        page.evaluate("([t, d]) => { [...document.querySelectorAll('h2,h3')].find(h => h.textContent.trim().startsWith(t)).scrollIntoView({block: 'start'}); scrollBy(0, -d) }", [text, above])
    return do


def card(title):
    return f".card:has(> h2:text-is('{title}'))"


def part(title):
    """The heading and what stands under it."""
    return f"section.card:has(h2:text-is('{title}'))"


BOX = (900, 900)
SHOTS = {
    "luft-screen": dict(path="/#chart", size=(1180, 760), do=ticket, gap=1, dim=0, marks=[("#pair", "ml"), ("#grid", "tm"), ("#panel", "bm"), ("#dock", "ml"), ("#account", "tr"), (".jump", "ml")],
                        phone=dict(tall=1500, marks=[("#pair", "ml"), ("#grid", "tm"), ("#panel", "bm"), None, ("#account", "tr"), (".jump", "br")])),
    "luft-ticket": dict(path="/#chart", size=(1180, 900), do=ticket, clip="#ticket", pad=10, dim=0, gap=3, side=5,
                        marks=[("#ticket .side", "ml"), ("#ticket .field:has(#risk)", "ml"), ("#ticket .field:has(#holds)", "ml"), ("#ticket .two", "ml"), ("#verdict", "ml"), ("#sum", "ml"), ("#send", "ml")],
                        phone=False),
    "luft-running": dict(path="/#chart", size=(1180, 800), do=press('#bar button:has-text("15m")', wait=2500), gap=1, dim=0, marks=[("#grid", "tm"), ("#open", "tr"), ("#dock", "ml")],
                         phone=dict(marks=[None, ("#open", "tr"), None])),
    "luft-search": dict(path="/#chart", size=WIDE, do=search, clip="dialog[open]", pad=10, marks=[], phone=dict(height=600, clip=None)),
    "luft-leverage": dict(path="/#chart", size=(1180, 860), do=leverage, clip=["dialog[open] h2", "dialog[open] .seg", "dialog[open] dl", "dialog[open] svg", "text=/^Days of the last year/"], pad=16, dim=0, gap=7, marks=[("dialog[open] .seg", "ml"), ("dialog[open] dl", "ml"), ("dialog[open] svg", "ml")], phone=dict(height=844, clip=None)),
    "luft-indicators": dict(path="/#chart", size=(1180, 760), do=press("[data-do=indicators]"), clip=["dialog[open] h2", "dialog[open] input", "text=/^How far ordinary noise was/"], pad=18, cut=17, marks=[], phone=False),
    "luft-ideas": dict(path="/#chart", size=(1180, 620), do=tab("Ideas"), clip="#panel", pad=8, marks=[], phone=False),
    "luft-outlook": dict(path="/#chart", size=(1180, 860), do=tab("Outlook"), clip="#panel", pad=8, marks=[], phone=False),
    "luft-alerts": dict(path="/#chart", size=(1180, 620), do=tab("Alerts"), clip="#panel", pad=8, marks=[], phone=False),
    "luft-rules": dict(path="/#rules", size=(1040, 800), do=limits, dim=0, gap=2, clip=[part("One trade"), "[name=daily_loss]"], pad=6, marks=[(part("One trade"), "tl"), (part("The day"), "tl")], phone=dict(height=1250, most=630)),
    "luft-journal": dict(path="/#blackbox", size=(900, 660), dim=0, marks=[], phone=dict(height=844)),
    "luft-money": dict(path="/#blackbox", size=(1040, 460), do=heading("Where the money went"), dim=.35, gap=.5, side=7, marks=[(".bars .bar.total >> nth=0", "ml"), (".bars .bar:not(.total) >> nth=0", "ml"), (card("Skill or luck"), "tr")], phone=dict(height=844)),
    "luft-patterns": dict(path="/#blackbox", size=(900, 500), do=heading("Patterns, or luck?"), clip="#patterns", pad=8, marks=[], phone=dict(height=844)),
    "luft-listen": dict(path="/#blackbox", size=(900, 640), do=heading("If you had listened to Luft"), clip="#worth .worth", pad=6, marks=[], phone=dict(height=844)),
    "luft-trade": dict(path="/#blackbox", size=(1040, 720), do=one, dim=0, marks=[("#path", "ml"), ("#detail .bars", "ml"), ("#detail table >> nth=0", "tr")], phone=dict(height=844)),
    "luft-twins": dict(path="/#twin", size=(900, 860), do=press("text=An invented trader", wait=7000), marks=[], phone=dict(height=844)),
    "luft-words": dict(path="/#lab", size=(900, 560), do=lab, marks=[], phone=dict(height=700)),
    "luft-blocks": dict(path="/#lab", size=(1000, 960), do=read, dim=.35, clip=[["#labrules", "#labstages"]][0], pad=10,
                        marks=[(".labwhere", "ml"), (".conds >> nth=0", "ml"), (".blocks", "ml"), ("#labstages", "tl")], phone=dict(height=844, clip=None)),
    "luft-test": dict(path="/#lab", size=(900, 880), do=test, clip=["#labresult .kpi", ".worth.lucky"], pad=8, marks=[("#labresult .kpi", "ml"), (".worth.lucky", "ml")], dim=0, phone=dict(height=844, over=8)),
    "luft-detector": dict(path="/#detector", size=(1040, 1200), do=press("text=See an invented strategy", wait=9000), dim=0, clip=[".card.verdict", ".grid2.top"], pad=10,
                          marks=[(".card.verdict", "tl"), (".grid2.top .card >> nth=0", "tl"), (card("What else was found"), "tr"), (card("Is it luck?"), "bl")], phone=dict(height=844, clip=None, top=".card.verdict")),
    "luft-evidence": dict(path="/#evidence", size=(1040, 800), dim=0, marks=[(".kpi .card >> nth=0", "tl"), (".kpi .card >> nth=1", "tl"), (".kpi .card >> nth=2", "tl"), ("#matrix", "ml")], phone=dict(height=844)),
    "luft-cone": dict(path="/#chart", size=(1040, 700), do=cone, clip="#grid", pad=6, marks=[], phone=dict(top="#grid", height=560, clip=None)),
    "luft-layouts": dict(path="/#chart", size=(1180, 760), do=press("[data-do=layout]", "text=Two side by side", wait=3000), marks=[], phone=False),
    "luft-calendar": dict(path="/#calendar", size=(1000, 860), marks=[], phone=dict(height=844)),
    "luft-scorecard": dict(path="/#scorecard", size=(1000, 860), marks=[], phone=dict(height=844)),
    "luft-assistants": dict(path="/#assistants", size=(1000, 405), marks=[], phone=dict(height=720)),
    "luft-apprentice": dict(path="/#apprentice", size=(1000, 900), do=press("text=See an invented trader", wait=32000), marks=[], phone=dict(height=844)),
    "luft-replay": dict(path="/#lab", size=(1000, 860), do=replay, marks=[], phone=dict(height=844)),
}
if __name__ == "__main__":
    main(SHOTS)
