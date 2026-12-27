"""Small SVG charts in the site's palette. Every chart is drawn from data passed in; nothing is decorative."""
import math

from html import escape

INK, ACC, ACC2, PALE = "#17131f", "#5b2da3", "#a58bd0", "#e9e6ee"
MUTED, FAINT, LINE = "#6a6476", "#81748f", "#e3e0e9"

SANS = "Manrope, system-ui, sans-serif"
MONO = "JetBrains Mono, ui-monospace, monospace"


def esc(s):
    return escape(str(s), quote=True)


def _t(x, y, s, size=12, color=MUTED, anchor="start", weight=400, mono=False, extra=""):
    fam = MONO if mono else SANS
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{fam}" font-size="{size}" font-weight="{weight}" fill="{color}" '
            f'text-anchor="{anchor}"{extra}>{esc(s)}</text>')


def line_chart(series, x_range, y_range, x_ticks, y_ticks, x_label="", y_label="", w=760, h=360, x_log=False,
               marks=(), bands=(), legend=(), mr=150, name=None):
    """series: dicts with name, xy, color, dash, width, label_at ('end' or (x, y, anchor)).
    marks: (x, y, text, anchor, dy) annotations with a dot. bands: (x0, x1, text) shaded spans."""
    ml, mt, mb = 58, 16, 50
    pw, ph = w - ml - mr, h - mt - mb

    def X(v):
        if x_log:
            a, b = math.log10(x_range[0]), math.log10(x_range[1])
            return ml + (math.log10(v) - a) / (b - a) * pw
        return ml + (v - x_range[0]) / (x_range[1] - x_range[0]) * pw

    def Y(v):
        return mt + ph - (v - y_range[0]) / (y_range[1] - y_range[0]) * ph

    out = [f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{esc(name or y_label)} against {esc(x_label)}">']
    for x0, x1, text in bands:
        out.append(f'<rect x="{X(x0):.1f}" y="{mt}" width="{X(x1) - X(x0):.1f}" height="{ph}" fill="#f4edfb"/>')
        out.append(_t((X(x0) + X(x1)) / 2, mt + 14, text, 11, FAINT, "middle", mono=True))
    for v, lab in y_ticks:
        out.append(f'<line x1="{ml}" y1="{Y(v):.1f}" x2="{ml + pw}" y2="{Y(v):.1f}" stroke="{LINE}" stroke-width="1"/>')
        out.append(_t(ml - 10, Y(v) + 4, lab, 11, FAINT, "end", mono=True))
    for v, lab in x_ticks:
        out.append(f'<line x1="{X(v):.1f}" y1="{mt + ph}" x2="{X(v):.1f}" y2="{mt + ph + 5}" stroke="{FAINT}" stroke-width="1"/>')
        out.append(_t(X(v), mt + ph + 19, lab, 11, FAINT, "middle", mono=True))
    out.append(f'<line x1="{ml}" y1="{mt + ph}" x2="{ml + pw}" y2="{mt + ph}" stroke="{INK}" stroke-width="1.2"/>')
    if x_label:
        out.append(_t(ml + pw / 2, h - 6, x_label, 12.5, MUTED, "middle"))
    if y_label:
        out.append(_t(14, mt + ph / 2, y_label, 12.5, MUTED, "middle", extra=f' transform="rotate(-90 14 {mt + ph / 2:.1f})"'))
    for s in series:
        pts = " ".join(f"{X(x):.1f},{Y(y):.1f}" for x, y in s["xy"])
        dash = ' stroke-dasharray="6 5"' if s.get("dash") else ""
        out.append(f'<polyline points="{pts}" fill="none" stroke="{s.get("color", ACC)}" stroke-width="{s.get("width", 2.2)}" '
                   f'stroke-linejoin="round" stroke-linecap="round"{dash}/>')
        if s.get("dots"):
            for x, y in s["xy"]:
                out.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="3.6" fill="{s.get("color", ACC)}" stroke="#fff" stroke-width="1.5"/>')
        la = s.get("label_at", "end")
        if la == "end":
            x, y = s["xy"][-1]
            out.append(_t(X(x) + 10, Y(y) + 4, s["name"], 12.5, s.get("color", ACC), weight=600))
        elif la:
            x, y, anchor = la
            out.append(_t(X(x), Y(y), s["name"], 12.5, s.get("color", ACC), anchor, weight=600))
    lx = ml + 14
    for name, color, kind in legend:
        if kind == "dot":
            out.append(f'<circle cx="{lx + 6}" cy="{mt + 14}" r="3.6" fill="{color}"/>')
        else:
            out.append(f'<line x1="{lx}" y1="{mt + 14}" x2="{lx + 18}" y2="{mt + 14}" stroke="{color}" stroke-width="2.2"/>')
        out.append(_t(lx + 26, mt + 18, name, 12.5, INK, weight=500))
        lx += 40 + 7.2 * len(name)
    for x, y, text, anchor, dy in marks:
        out.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="4.5" fill="{INK}" stroke="#fff" stroke-width="1.5"/>')
        out.append(_t(X(x) + (8 if anchor == "start" else -8 if anchor == "end" else 0), Y(y) + dy, text, 12, INK, anchor, 600))
    out.append("</svg>")
    return "".join(out)


def hbars(rows, vmax, ticks, unit_label="", w=760, label_w=230, row_h=34, value_fmt=None):
    """rows: (label, value, shown_text, color or None, sublabel or None)."""
    mt, mb, mr = 8, 34, 70
    h = mt + mb + row_h * len(rows)
    pw = w - label_w - mr
    out = [f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{esc(unit_label)}">']
    for v, lab in ticks:
        x = label_w + v / vmax * pw
        out.append(f'<line x1="{x:.1f}" y1="{mt}" x2="{x:.1f}" y2="{mt + row_h * len(rows)}" stroke="{LINE}"/>')
        out.append(_t(x, h - 14, lab, 11, FAINT, "middle", mono=True))
    for i, (label, value, shown, color, sub) in enumerate(rows):
        y = mt + i * row_h
        out.append(_t(label_w - 12, y + row_h / 2 + (0 if sub else 4), label, 13, INK, "end", 600))
        if sub:
            out.append(_t(label_w - 12, y + row_h / 2 + 14, sub, 11, FAINT, "end"))
        bw = max(2.0, value / vmax * pw)
        out.append(f'<rect x="{label_w}" y="{y + 7}" width="{bw:.1f}" height="{row_h - 14}" fill="{color or ACC}" rx="1"/>')
        out.append(_t(label_w + bw + 8, y + row_h / 2 + 4, shown, 12.5, INK, mono=True))
    if unit_label:
        out.append(_t(label_w + pw / 2, h - 0, "", 1))
    out.append("</svg>")
    return "".join(out)


def timeline(events, x_range, ticks, w=760, h=210, highlight=()):
    """events: (x, top_text, bottom_text, level) along one axis; level 0 above the line, 1 below.
    `highlight` holds the x values drawn in the accent colour."""
    ml, mr = 30, 30
    pw = w - ml - mr
    y0 = h / 2 + 6

    def X(v):
        return ml + (v - x_range[0]) / (x_range[1] - x_range[0]) * pw

    out = [f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="timeline">',
           f'<line x1="{ml}" y1="{y0}" x2="{ml + pw}" y2="{y0}" stroke="{INK}" stroke-width="1.5"/>']
    for v, lab in ticks:
        out.append(f'<line x1="{X(v):.1f}" y1="{y0 - 4}" x2="{X(v):.1f}" y2="{y0 + 4}" stroke="{FAINT}"/>')
        out.append(_t(X(v), h - 8, lab, 11, FAINT, "middle", mono=True))
    for x, top, bottom, level in events:
        color = ACC if x in highlight else INK
        up = level == 0
        y1 = y0 - 44 if up else y0 + 44
        out.append(f'<line x1="{X(x):.1f}" y1="{y0}" x2="{X(x):.1f}" y2="{y1:.1f}" stroke="{color}" stroke-width="1.2"/>')
        out.append(f'<rect x="{X(x) - 5:.1f}" y="{y0 - 5}" width="10" height="10" fill="{color}"/>')
        ty = y1 - 22 if up else y1 + 16
        out.append(_t(X(x), ty, top, 13, color, "middle", 700))
        out.append(_t(X(x), ty + 16, bottom, 11.5, MUTED, "middle"))
    out.append("</svg>")
    return "".join(out)
