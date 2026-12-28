"""Draws the pictures of the third tour on /gotha/, wide and for a phone: a villa, a jet, a yacht, the way of the money and the accounts.

    CHROMIUM=<path> uv run --with playwright --with pillow python python/gotha_finds.py http://localhost:8791 [house,jet,yacht,scheme,accounts]

The menu, the colours and the maps come from the running Gotha, the rest is drawn here. The maps are real: Sentinel-2 cloudless by EOX,
IGN and OpenStreetMap, and their names stay on the pictures. The villa in the photo is Villa Eilenroc, which belongs to the town of Antibes.
Writes src/assets/tour/*.webp.
"""
import io
import os
import sys
from pathlib import Path

from PIL import Image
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
.fc{display:inline-flex;flex:none;align-items:center;justify-content:center;width:40px;height:40px;border-radius:50%;background:#3d2a55;color:var(--text);font-size:14px;font-weight:650}.fc.sq{border-radius:10px;background:var(--raised);color:var(--soft)}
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
}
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
 s += `<path d="M${m}L${n}" stroke="#5b4a78" stroke-width="${30*k}"/><path d="M${n}L${c}" stroke="#8a6a3a" stroke-width="${14*k}"/>`;
 G.forEach(([kind,name,sum,f]) => { const q = phone ? [X(f), Y(.9)] : [X(1)-190, Y(f)]; s += phone ? `<path d="M${c}C${c[0]} ${(c[1]+q[1])/2} ${q[0]} ${(c[1]+q[1])/2} ${q}" stroke="#8d4a57" stroke-width="3"/>` : `<path d="M${c}C${(c[0]+q[0])/2} ${c[1]} ${(c[0]+q[0])/2} ${q[1]} ${q}" stroke="#8d4a57" stroke-width="5"/>`;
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
only = sys.argv[2].split(",") if len(sys.argv) > 2 else list(SCENES)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ["CHROMIUM"])
    for phone in (False, True):
        size = {"width": 390, "height": 500} if phone else {"width": 1280, "height": 740}
        g = b.new_context(viewport=size, device_scale_factor=2, reduced_motion="reduce", color_scheme="dark", bypass_csp=True).new_page()
        g.on("pageerror", lambda e: print("ERROR", e))
        g.goto(BASE + "/property")
        g.add_style_tag(content=CSS)
        for name in only:
            item, html = SCENES[name]
            g.evaluate("""([item, html]) => { for (const a of document.querySelectorAll('.menu a')) a.classList.toggle('active', a.textContent.trim().startsWith(item)); const m = document.querySelector('main'); m.innerHTML = '<div class="sc">' + html + '</div>'; scrollTo(0, 0); }""", [item, html])
            if name in ("house", "jet", "yacht"):
                g.evaluate(MAP_JS, [name, phone])
                g.wait_for_timeout(600)
                g.wait_for_function(READY, polling=700, timeout=40000)
            if name == "scheme": g.evaluate(FLOW_JS, [ICONS, phone])
            if name == "accounts" and not phone: g.evaluate(ACC_JS, [ICONS, ACCOUNTS])
            g.wait_for_timeout(250)
            print(name, phone, g.evaluate("[document.querySelector('.sc').getBoundingClientRect().bottom, document.documentElement.scrollWidth - innerWidth]"))
            Image.open(io.BytesIO(g.screenshot())).convert("RGB").save(OUT / f"{name}{'-phone' if phone else ''}.webp", quality=92, method=6)
    b.close()
