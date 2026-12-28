"""Takes the numbered pictures of the article "How to use Gotha" and of the help of Gotha from a running copy that holds the example records.

    CHROMIUM=<path> LETTER=<a letter as .eml> uv run --with playwright --with pillow python python/gotha_guide.py http://localhost:8894 [home,record,...]

The copy needs the example records, one investigation, one report, one saved page and one case. Writes src/assets/guide/gotha-*.webp.
"""
import os

from marks import main

# the page without the menu on the left
SIZE = (1180, 1000)


def page(height, top=0):
    return [248, top, 912, height]


def sec(title):
    return f"section:has(> h2:text-is('{title}')), section:has(> .part-head > h2:text-is('{title}'))"


def fill(text):
    def do(page, phone):
        page.locator("form.ask textarea").fill(text)
        page.wait_for_timeout(1200)
    return do


def wait(ms):
    return lambda page, phone: page.wait_for_timeout(ms)


def later(times):
    def do(page, phone):
        for _ in range(times):
            page.locator("text=Later").or_(page.locator("text=I don't know")).first.click()
            page.wait_for_timeout(900)
    return do


def letter(page, phone):
    page.locator("form.ask input[type=file]").set_input_files(os.environ["LETTER"])
    page.wait_for_timeout(700)
    page.locator("form.ask button:has-text('Check')").click()
    page.wait_for_timeout(4500)


def shadow(page, phone):
    page.locator("text=Try an example").click()
    page.wait_for_timeout(3000)
    b = page.locator("text=Click the").first.bounding_box()
    img = max((e.bounding_box() for e in page.locator("canvas, img, svg").all() if e.bounding_box()), key=lambda r: r["width"] * r["height"])
    for x, y in ((.274, .376), (.274, .828), (.585, .831)):
        page.mouse.click(img["x"] + img["width"] * x, img["y"] + img["height"] * y)
        page.wait_for_timeout(700)
    page.mouse.move(5, 5)
    page.wait_for_timeout(5000)


def result(page, phone):
    shadow(page, phone)
    page.evaluate("[...document.querySelectorAll('canvas, img, svg, .map')].map(e => [e, e.getBoundingClientRect()]).filter(([, r]) => r.width > 250 && r.height > 150).at(-2)[0].scrollIntoView({block: 'start'}); scrollBy(0, -260)")
    page.wait_for_timeout(3500)


SHOTS = {
    "gotha-home": dict(path="/", size=(1280, 760), dim=0, marks=[("form.ask.simple", "tl"), ("ul.starts", "ml"), ("a[href='/questions'] >> nth=0", "mr"), (sec("Recent records"), "bl"), (sec("Needs your answer"), "tr")],
                       phone=dict(marks=[("form.ask.simple", "tl"), ("ul.starts", "ml"), None, (sec("Recent records"), "bl")])),
    "gotha-ask": dict(path="/", size=SIZE, do=fill("Daniel Reyes"), clip=page(300), pad=0, dim=.4, marks=[(".ask-says", "ml"), ("form.ask button:has-text('Check')", "tr")], phone=dict(height=520, clip=None)),
    "gotha-choose": dict(path="/lookups/45", size=SIZE, clip=page(790), pad=0, dim=.4, marks=[("xpath=//*[normalize-space(text())='Born 1971']/ancestor::*[self::li or contains(@class, 'row') or self::form][last()]", "ml"), ("text=Somebody else >> xpath=../..", "tl")], phone=dict(height=844, clip=None)),
    "gotha-check": dict(path="/investigations/20", size=(1180, 800), clip=page(800), pad=0, dim=.35, marks=[(".record-id", "ml"), (".fact.take >> nth=0", "ml"), ("text=How it was found >> xpath=..", "tl"), (".decide-bar", "ml")], phone=dict(clip=None, marks=[(".record-id", "ml"), (".fact.take >> nth=0", "ml")])),
    "gotha-question": dict(path="/questions?skip=2", size=SIZE, clip=page(480), pad=0, dim=0, marks=[("article.question blockquote, article.question .quote", "ml"), ("text=Only the name agrees >> xpath=..", "ml"), (".answers", "ml")], phone=dict(height=640, clip=None)),
    "gotha-facts": dict(path="/questions?skip=1", size=SIZE, clip=page(700), pad=0, dim=0, marks=[(".sure-lines > * >> nth=0", "ml")], phone=dict(height=700, clip=None)),
    "gotha-record": dict(path="/entities/1", size=(1180, 1100), clip=page(1100), pad=0, dim=.3, marks=[(".record-id", "ml"), (".tabs", "ml"), (".standing", "ml"), (sec("Findings"), "tl"), (sec("Checks"), "tr"), (sec("Questions to ask them"), "tl")], phone=dict(clip=None, tall=2600, marks=[(".record-id", "ml"), (".tabs", "ml"), (".standing", "ml"), (sec("Findings"), "tl"), None, (sec("Questions to ask them"), "tl")])),
    "gotha-review": dict(path="/review?record=7", size=SIZE, clip=page(1000), pad=0, dim=0, marks=[("section.whose", "tl"), ("div.fact:not(.small):has-text('Birth year')", "ml")], phone=dict(height=844, clip=None)),
    "gotha-network": dict(path="/graph?center=1&depth=2", size=(1180, 900), do=wait(2500), clip=page(900), pad=0, dim=0, marks=[('nav[aria-label="Steps away"]', "tr"), ("#graph", "tl")], phone=dict(height=844, clip=None)),
    "gotha-ties": dict(path="/entities/1/connections", size=(1180, 1150), do=wait(1500), clip=[248, 250, 912, 890], pad=0, marks=[], phone=dict(height=844, clip=None)),
    "gotha-hidden": dict(path="/links", size=SIZE, clip=page(570), pad=0, dim=.35, marks=[("text=Both have a role at Solar Altiplano >> xpath=..", "ml"), ("text=Not a link >> xpath=ancestor::*[self::form or self::div][1]", "mr")], phone=dict(height=700, clip=None)),
    "gotha-username": dict(path="/lookups/43", size=SIZE, clip=page(1000), pad=0, dim=.3, marks=[(".page-title", "ml"), ("text=/^GitHub links to Bluesky/ >> xpath=ancestor::*[self::section or self::div][1]", "tl"), ("text=/^Lichess and Chess.com show/ >> xpath=ancestor::*[self::section or self::div][1]", "bl"), ("text=One owner or two? >> xpath=..", "tr")], phone=dict(height=844, clip=None)),
    "gotha-owner": dict(path="/lookups/44", size=SIZE, clip=page(556), pad=0, dim=.3, marks=[(sec("Cannot be copied"), "tl"), (sec("Shared by many"), "tl")], phone=dict(height=844, clip=None)),
    "gotha-letter": dict(path="/", size=(1180, 960), do=letter, clip=sec("What does not fit"), pad=18, dim=0, gap=2, marks=[("section:has(> h2:text-is('What does not fit')) .row >> nth=0", "ml"), ("section:has(> h2:text-is('What does not fit')) .row >> nth=1", "ml"), ("section:has(> h2:text-is('What does not fit')) .row >> nth=2", "ml")], phone=dict(height=844, clip=None, over=54, marks=[("section:has(> h2:text-is('What does not fit')) .row >> nth=0", "tr"), ("section:has(> h2:text-is('What does not fit')) .row >> nth=1", "tr"), ("section:has(> h2:text-is('What does not fit')) .row >> nth=2", "tr")])),
    "gotha-shadow": dict(path="/shadow", size=SIZE, do=shadow, clip=page(1000), pad=0, marks=[], phone=dict(height=844, clip=None)),
    "gotha-place": dict(path="/shadow", size=SIZE, do=result, clip=page(1000), pad=0, marks=[], phone=dict(height=844, clip=None)),
    "gotha-domain": dict(path="/lookups/19", size=SIZE, clip=page(1000), pad=0, marks=[], phone=dict(height=844, clip=None)),
    "gotha-saved": dict(path="/captures/1", size=SIZE, clip=page(415, 240), pad=0, dim=.3, marks=[("text=SHA-256 >> xpath=..", "ml"), ("text=What you marked >> xpath=..", "tr"), ("text=Person or organization >> xpath=..", "ml")], phone=dict(clip=None, over=6, marks=[("text=SHA-256 >> xpath=..", "ml"), None, ("text=Person or organization >> xpath=..", "ml")])),
    "gotha-property": dict(path="/property", size=(1180, 900), do=wait(6000), clip=page(900), pad=0, marks=[], phone=dict(height=844, clip=None)),
    "gotha-case": dict(path="/cases/1", size=SIZE, clip=page(1000), pad=0, dim=0, marks=[(sec("Records"), "tl"), (sec("To find out"), "tr"), (sec("What speaks against it"), "tr"), (sec("Notes"), "tl")], phone=dict(height=844, clip=None)),
    "gotha-report": dict(path="/reports/8", size=(1180, 1150), clip=["#attention", "#analysis"], dim=.3, marks=[("#attention", "tl"), ("#analysis", "tl")], phone=dict(height=844, clip=None)),
    "gotha-export": dict(path="/export?show=people&center=1&depth=2", size=SIZE, clip=page(1000), pad=0, marks=[], phone=dict(height=844, clip=None)),
    "gotha-sources": dict(path="/sources", size=(1180, 960), clip=page(650, 300), pad=0, marks=[], phone=dict(height=800, clip=None, top="h2", above=-136)),
    "gotha-find": dict(path="/find?q=storage", size=(1180, 760), clip=page(760), pad=0, marks=[], phone=dict(height=844, clip=None)),
    "gotha-target": dict(path="/research/targets/1", size=(1180, 640), clip=page(640), pad=0, marks=[], phone=dict(height=844, clip=None)),
    "gotha-searched": dict(path="/entities/1/searches", size=(1180, 640), clip=page(620), pad=0, marks=[], phone=dict(height=844, clip=None)),
    "gotha-tools": dict(path="/tools", size=(1180, 960), clip=page(900), pad=0, marks=[], phone=dict(height=844, clip=None)),
    "gotha-new": dict(path="/updates", size=(1180, 480), clip=page(410), pad=0, marks=[], phone=dict(height=560, clip=None)),
}
if __name__ == "__main__":
    main(SHOTS)
