"""Draws the pictures for links in messages (public/og), the logo and the favicon in the brand violet.

    uv run --with playwright --with pillow python python/cards.py [name ...]

With names, such as `help-luft de/how-to-use-luft`, only those cards are drawn and everything else stays as it is.
Needs a Chromium for Playwright (`playwright install chromium`), or the path of one in CHROMIUM.
A new post gets its card here too, in every language it stands in: the title and the topic are read from its head.
"""
import asyncio
import os
import re
import sys
from html import escape
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from PIL import Image
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "public"
VIOLET, INK = "#5b2da3", "#17131f"
CARDS = {
    "home": ("See the whole board", "Intelligence for people and markets"),
    "gotha": ("Every name leads somewhere", "Gotha, OSINT and due diligence"),
    "luft": ("Most of it is noise", "Luft, a risk desk for futures traders"),
    "setups": ("32 famous trading setups went on trial. None survived", "Luft"),
    "blog": ("Notes from the lab", "Blog"),
    "calendar": ("Economic calendar 2027 with Fed and CPI dates", "Dates for 2027"),
    "jobs": ("There is a seat at the board", "Jobs"),
    "osint": ("Find the place, the hour and the aircraft", "Course in OSINT"),
    "trading": ("Know the trade before you make it", "Course in trading"),
    "help-luft": ("Every screen, every number", "Luft Docs"),
    "help-gotha": ("From a name to a report", "Gotha Docs"),
    "industries": ("Six desks, one question", "Gotha, OSINT by industry"),
    "industry-government": ("Public money leaves a trail", "Gotha for government"),
    "industry-defence": ("The fourth name behind the supplier", "Gotha for defence and national security"),
    "industry-police": ("The case is in the dates", "Gotha for law enforcement"),
    "industry-cyber": ("One letter away from your name", "Gotha for cyber threat intelligence"),
    "industry-banking": ("44.95 percent is a number somebody chose", "Gotha for banks"),
    "industry-insurance": ("Every loss has a witness", "Gotha for insurers"),
}

# The same pages in the other languages (src/i18n), drawn into a folder of their own: public/og/es and so on.
TRANSLATED = {
    "es": {
        "home": ("El tablero completo, a la vista", "Inteligencia para personas y mercados"),
        "gotha": ("Cada nombre lleva a alguna parte", "Gotha, OSINT y due diligence"),
        "luft": ("Casi todo es ruido", "Luft, una mesa de riesgo para traders"),
        "setups": ("32 setups famosos fueron a juicio. Ninguno sobrevivió", "Luft"),
        "blog": ("Notas del laboratorio", "Blog"),
        "calendar": ("Calendario económico 2027 con las fechas de la Fed y del IPC", "Fechas de 2027"),
        "industries": ("Seis oficios, una pregunta", "Gotha, OSINT por sectores"),
        "industry-government": ("El dinero público deja rastro", "Gotha para la administración pública"),
        "industry-defence": ("El dueño del dueño de su proveedor", "Gotha para defensa y seguridad nacional"),
        "industry-police": ("El caso está en las fechas", "Gotha para fuerzas de seguridad"),
        "industry-cyber": ("A una letra de su nombre", "Gotha para inteligencia de ciberamenazas"),
        "industry-banking": ("Nadie llega al 44,95% por casualidad", "Gotha para bancos"),
        "industry-insurance": ("Todo siniestro tiene su testigo", "Gotha para aseguradoras"),
    },
    "pt-br": {
        "home": ("Veja o tabuleiro inteiro", "Inteligência para pessoas e mercados"),
        "gotha": ("Todo nome leva a algum lugar", "Gotha, OSINT e due diligence"),
        "luft": ("Quase tudo é ruído", "Luft, uma mesa de risco para traders"),
        "setups": ("32 setups famosos foram a julgamento. Nenhum sobreviveu", "Luft"),
        "blog": ("Notas do laboratório", "Blog"),
        "calendar": ("Calendário econômico 2027 com as datas do Fed e do CPI", "Datas de 2027"),
        "industries": ("Seis mesas, uma pergunta", "Gotha, OSINT por setor"),
        "industry-government": ("Dinheiro público deixa rastro", "Gotha para o setor público"),
        "industry-defence": ("O quarto nome por trás do fornecedor", "Gotha para defesa e segurança nacional"),
        "industry-police": ("O caso está nas datas", "Gotha para forças policiais"),
        "industry-cyber": ("A uma letra do seu nome", "Gotha para inteligência de ameaças cibernéticas"),
        "industry-banking": ("Ninguém chega a 44,95% por acaso", "Gotha para bancos"),
        "industry-insurance": ("Todo sinistro tem testemunha", "Gotha para seguradoras"),
    },
    "de": {
        "home": ("Das ganze Brett im Blick", "Klarheit über Menschen und Märkte"),
        "gotha": ("Jeder Name führt irgendwohin", "Gotha, OSINT und Due Diligence"),
        "luft": ("Das meiste ist Rauschen", "Luft, ein Risk Desk für Futures-Trader"),
        "setups": ("32 berühmte Setups standen vor Gericht. Keines kam durch", "Luft"),
        "blog": ("Notizen aus dem Labor", "Blog"),
        "calendar": ("Wirtschaftskalender 2027 mit den Terminen von Fed und CPI", "Termine 2027"),
        "industries": ("Sechs Schreibtische, eine Frage", "Gotha, OSINT nach Branchen"),
        "industry-government": ("Öffentliches Geld hinterlässt Spuren", "Gotha für Behörden"),
        "industry-defence": ("Der vierte Name hinter dem Lieferanten", "Gotha für Verteidigung und nationale Sicherheit"),
        "industry-police": ("Der Fall steht im Kalender", "Gotha für Polizei und Ermittler"),
        "industry-cyber": ("Ihr Name, bis auf einen Buchstaben", "Gotha für Cyber Threat Intelligence"),
        "industry-banking": ("44,95 Prozent. Die Zahl hat sich jemand ausgesucht", "Gotha für Banken"),
        "industry-insurance": ("Jeder Schaden hat einen Zeugen", "Gotha für Versicherer"),
    },
    "fr": {
        "home": ("Voir tout l’échiquier", "L’intelligence des personnes et des marchés"),
        "gotha": ("Chaque nom mène quelque part", "Gotha, OSINT et due diligence"),
        "luft": ("Presque tout n’est que bruit", "Luft, un desk de risque pour traders"),
        "setups": ("32 setups célèbres sont passés en jugement. Aucun n’a survécu", "Luft"),
        "blog": ("Notes du labo", "Blog"),
        "calendar": ("Calendrier économique 2027 avec les dates de la Fed et du CPI", "Dates de 2027"),
        "industries": ("Six métiers, une question", "Gotha, l’OSINT par secteur"),
        "industry-government": ("L’argent public laisse des traces", "Gotha pour le secteur public"),
        "industry-defence": ("Le quatrième nom derrière le fournisseur", "Gotha pour la défense et la sécurité nationale"),
        "industry-police": ("Tout est dans les dates", "Gotha pour la police et les enquêteurs"),
        "industry-cyber": ("À une lettre de votre nom", "Gotha pour le renseignement sur les cybermenaces"),
        "industry-banking": ("On ne tombe pas sur 44,95 % par hasard", "Gotha pour les banques"),
        "industry-insurance": ("Chaque sinistre a son témoin", "Gotha pour les assureurs"),
    },
    "ru": {
        "home": ("Видеть всю доску", "Понимать людей и рынки"),
        "gotha": ("Каждое имя куда-то ведёт", "Gotha, OSINT и проверка контрагентов"),
        "luft": ("Большая часть — шум", "Luft, риск-менеджер для трейдеров фьючерсов"),
        "setups": ("32 знаменитых сетапа предстали перед судом. Не устоял ни один", "Luft"),
        "blog": ("Записки из лаборатории", "Блог"),
        "calendar": ("Экономический календарь 2027 с датами ФРС и CPI", "Даты 2027 года"),
        "industries": ("Шесть кабинетов, один вопрос", "Gotha, OSINT по отраслям"),
        "industry-government": ("Бюджетные деньги оставляют след", "Gotha для госсектора"),
        "industry-defence": ("Четвёртое имя за спиной поставщика", "Gotha для обороны и нацбезопасности"),
        "industry-police": ("Всё дело в датах", "Gotha для правоохранительных органов"),
        "industry-cyber": ("В одной букве от вашего имени", "Gotha для киберразведки"),
        "industry-banking": ("44,95% — это чей-то выбор", "Gotha для банков"),
        "industry-insurance": ("У каждого убытка есть свидетель", "Gotha для страховщиков"),
    },
    "ar": {
        "home": ("شاهد الرقعة كاملة", "استخبارات عن الناس والأسواق"),
        "gotha": ("كل اسم يقود إلى ما وراءه", "Gotha للعناية الواجبة وOSINT"),
        "luft": ("معظم الحركة ضجيج", "Luft، مكتب مخاطر لمتداولي العقود الآجلة"),
        "setups": ("32 نموذج تداول شهيرًا خضعت للاختبار، ولم ينجُ أي منها", "Luft"),
        "blog": ("ملاحظات من المختبر", "المدونة"),
        "calendar": ("التقويم الاقتصادي 2027 بمواعيد الفيدرالي وCPI", "مواعيد 2027"),
        "industries": ("ستة مكاتب وسؤال واحد", "Gotha وOSINT حسب القطاع"),
        "industry-government": ("المال العام يترك أثرًا", "Gotha للقطاع الحكومي"),
        "industry-defence": ("الاسم الرابع وراء المورّد", "Gotha للدفاع والأمن الوطني"),
        "industry-police": ("التواريخ تروي القضية", "Gotha لإنفاذ القانون"),
        "industry-cyber": ("على بُعد حرف واحد من اسمك", "Gotha لاستخبارات التهديدات السيبرانية"),
        "industry-banking": ("44.95 بالمئة رقم اختاره أحدهم", "Gotha للبنوك"),
        "industry-insurance": ("لكل خسارة شاهد", "Gotha لشركات التأمين"),
    },
    "zh-hant": {
        "home": ("看清整盤棋", "洞悉人與市場"),
        "gotha": ("每個名字，都通往某處", "Gotha，OSINT 與盡職調查"),
        "luft": ("大多只是雜訊", "Luft，期貨交易者的風控台"),
        "setups": ("32 種知名交易型態受審，無一倖存", "Luft"),
        "blog": ("實驗室筆記", "部落格"),
        "calendar": ("2027 年經濟行事曆：聯準會與 CPI 日期", "2027 年日期"),
        "industries": ("六張辦公桌，同一個問題", "Gotha，各領域的 OSINT"),
        "industry-government": ("公帑走過，必留痕跡", "Gotha，給政府機關"),
        "industry-defence": ("從供應商往上數，第四個名字是誰", "Gotha，給國防與國家安全"),
        "industry-police": ("案情，就藏在日期裡", "Gotha，給執法機關"),
        "industry-cyber": ("和你的名字，只差一個字母", "Gotha，給網路威脅情資"),
        "industry-banking": ("44.95% 這個數字，是有人挑過的", "Gotha，給銀行"),
        "industry-insurance": ("每一次出險，都有目擊者", "Gotha，給保險業"),
    },
}

# The topics of the posts, as src/i18n names them.
TOPICS = {
    "es": {"Due diligence": "Due diligence", "Trading risk": "Riesgo de trading", "Testing strategies": "Estrategias a prueba", "Guides": "Guías"},
    "pt-br": {"Due diligence": "Due diligence", "Trading risk": "Risco no trading", "Testing strategies": "Teste de estratégias", "Guides": "Guias"},
    "de": {"Due diligence": "Due Diligence", "Trading risk": "Risiko im Trading", "Testing strategies": "Strategien im Test", "Guides": "Anleitungen"},
    "fr": {"Due diligence": "Due diligence", "Trading risk": "Risque de trading", "Testing strategies": "Stratégies à l’épreuve", "Guides": "Guides"},
    "ru": {"Due diligence": "Проверка контрагентов", "Trading risk": "Риски в торговле", "Testing strategies": "Проверка стратегий", "Guides": "Руководства"},
    "ar": {"Due diligence": "العناية الواجبة", "Trading risk": "مخاطر التداول", "Testing strategies": "اختبار الاستراتيجيات", "Guides": "أدلة الاستخدام"},
    "zh-hant": {"Due diligence": "盡職調查", "Trading risk": "交易風險", "Testing strategies": "策略測試", "Guides": "指南"},
}


def rays(x, y, far, width, colour, square):
    """The queen's eight moves from one square."""
    ways = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]
    lines = "".join(f'<line x1="{x}" y1="{y}" x2="{x + a * far}" y2="{y + b * far}" stroke="{colour}" stroke-width="{width}"/>' for a, b in ways)
    return lines + f'<rect x="{x - square / 2}" y="{y - square / 2}" width="{square}" height="{square}" fill="{colour}"/>'


def mark(size, colour=INK, stroke=None):
    """The mark of the site: a board with the queen's moves from its third column and fourth row."""
    s, c = stroke or size * .055, size / 8
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" width="{size}" height="{size}"><defs><clipPath id="b"><rect width="{size}" height="{size}"/></clipPath></defs>'
            f'<g clip-path="url(#b)">{rays(2.5 * c, 3.5 * c, size, s, colour, c * .9)}</g><rect x="{s / 2}" y="{s / 2}" width="{size - s}" height="{size - s}" fill="none" stroke="{colour}" stroke-width="{s}"/></svg>')


def card(title, label, lang="en"):
    """Arabic runs from the right and needs its own letters, more height and no tight spacing. Chinese takes the letters of the computer. Russian has its letters in a file of their own."""
    fonts = PUBLIC / "fonts"
    font = (fonts / "manrope-latin.woff2").as_uri()
    other = f"""@font-face{{font-family:M;src:url({(fonts / "plex-arabic-600.woff2").as_uri()});font-weight:400 700;unicode-range:U+0600-06FF}}
      body{{direction:rtl}}h1{{left:auto!important;right:72px;line-height:1.36!important;letter-spacing:0!important}}.f span:last-child{{margin:0 auto 0 0!important}}""" if lang == "ar" else """
      body,h1{font-family:M,"PingFang TC","Microsoft JhengHei","Noto Sans TC"!important}h1{line-height:1.3!important;letter-spacing:0!important;word-break:keep-all;overflow-wrap:anywhere}""" if lang == "zh-hant" else f"""@font-face{{font-family:M;src:url({(fonts / "manrope-cyrillic.woff2").as_uri()});font-weight:400 700;unicode-range:U+0400-045F}}""" if lang == "ru" else ""
    long = len(title) + len(re.findall(r"[\u3000-\u9fff\uff00-\uffef]", title))  # a Chinese sign is as wide as two letters
    size = 104 if long < 30 else 74 if long < 50 else 64
    return f"""<html lang="{"zh-Hant" if lang == "zh-hant" else lang}"><style>@font-face{{font-family:M;src:url({font});font-weight:400 700}}*{{box-sizing:border-box;margin:0}}
      body{{width:1200px;height:630px;background:#fff;color:{INK};font:600 30px M;position:relative;overflow:hidden}}
      h1{{position:absolute;left:72px;top:72px;width:960px;font:600 {size}px/1.12 M;letter-spacing:-.035em;text-wrap:balance}}
      .f{{position:absolute;left:72px;right:72px;bottom:56px;padding-top:36px;border-top:2px solid #e3e0e9;display:flex;align-items:center;gap:20px}}.f span:last-child{{margin-left:auto;font-weight:500;color:#6a6476}}{other}</style>
      <h1>{escape(title)}</h1><div class="f">{mark(48, VIOLET)}<span>Koroleva Lab</span><span>{escape(label)}</span></div>"""


# Where a Chinese heading may break, as on the pages.
SPLIT = "() => { const h = document.querySelector('h1'); " + (ROOT / "src/lib/chinese.js").read_text().replace("export ", "") + " h.innerHTML = breaks(h.innerHTML); }"
# Which words of a Russian heading stay together, as on the pages.
JOIN = "() => { const h = document.querySelector('h1'); " + (ROOT / "src/lib/russian.js").read_text().replace("export ", "") + " h.innerHTML = words(h.innerHTML); }"


async def main(only=()):
    cards = dict(CARDS)
    for post in (ROOT / "src/content/blog").rglob("*.mdx"):
        head, lang = post.read_text().split("---")[1], post.parent.name
        title, topic = (re.search(rf'^{k}: "(.+)"$', head, re.M)[1].replace('\\"', '"') for k in ("title", "topic"))
        cards[post.stem if lang == "blog" else f"{lang}/{post.stem}"] = (title, TOPICS[lang][topic] if lang in TOPICS else topic)
    for lang, pages in TRANSLATED.items():
        cards |= {f"{lang}/{name}": words for name, words in pages.items()}
        (PUBLIC / "og" / lang).mkdir(parents=True, exist_ok=True)
    tile = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="6" fill="{VIOLET}"/><g transform="translate(5 5)">{mark(22, "#fff", 1.7)}</g></svg>'
    (PUBLIC / "favicon.svg").write_text(tile + "\n")
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(executable_path=os.environ.get("CHROMIUM"))
        work = ROOT / "public" / "og" / "_.html"
        page = await browser.new_page(viewport={"width": 1200, "height": 630})
        for name, (title, label) in cards.items():
            if only and name not in only:
                continue
            work.write_text(card(title, label, name.split("/")[0] if "/" in name else "en"))
            await page.goto(work.as_uri())
            await page.evaluate("document.fonts.ready")
            if name.startswith("zh-hant/"):
                await page.evaluate(SPLIT)
            if name.startswith("ru/"):
                await page.evaluate(JOIN)
            await page.screenshot(path=PUBLIC / "og" / f"{name}.png")
        if only:
            work.unlink()
            return await browser.close()
        await page.set_viewport_size({"width": 512, "height": 512})
        await page.set_content(f'<body style="margin:0;background:{VIOLET};display:grid;place-items:center;height:512px">{mark(320, "#fff")}</body>')
        await page.screenshot(path=PUBLIC / "logo.png")
        work.unlink()
        await press(browser)
        await browser.close()
    print("wrote", ", ".join(sorted(cards)))


async def press(browser):
    """The files behind /press/: logos as SVG and PNG, screenshots as PNG, and all of them in one archive."""
    folder = PUBLIC / "press"
    folder.mkdir(exist_ok=True)
    assets = ROOT / "src" / "assets"
    for name, svg in {"koroleva-lab": mark(512, VIOLET), "koroleva-lab-white": mark(512, "#fff"), **{n: (assets / f"{n}.svg").read_text() for n in ("gotha", "luft")}}.items():
        (folder / f"{name}.svg").write_text(svg.strip() + "\n")
        page = await browser.new_page(viewport={"width": 1024, "height": 1024})
        await page.goto((PUBLIC / "CNAME").as_uri())
        await page.set_content(f'<style>body{{margin:0}}svg{{display:block;width:1024px;height:1024px}}</style>{svg}')
        await page.screenshot(path=folder / f"{name}.png", omit_background=True)
        await page.close()
    for name in ("gotha-network", "gotha-review", "luft-open", "luft-twins"):
        Image.open(assets / f"{name}.webp").convert("RGB").quantize(256, dither=Image.Dither.NONE).save(folder / f"{name}.png", optimize=True)
    with ZipFile(folder / "koroleva-lab-press.zip", "w", ZIP_DEFLATED) as archive:
        for file in sorted(folder.iterdir()):
            if file.suffix in (".svg", ".png"):
                archive.writestr(ZipInfo(f"koroleva-lab-press/{file.name}", (2026, 12, 26, 0, 0, 0)), file.read_bytes(), ZIP_DEFLATED)


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1:]))
