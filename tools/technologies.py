"""Generate the Technologies illustration (my past -> me, now), light + dark.

usage:
  sh tools/technologies-fetch.sh <dl>   # icons + Gochi Hand font, once
  python3 -I tools/technologies.py <dl> assets/robots assets
Writes assets/technologies-{light,dark}.svg. Text is converted to paths so the
SVG renders identically on GitHub without web fonts.
"""
import re, sys
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

DL, ROBOTS, OUT = sys.argv[1:4]

# ---------- text -> path ----------
_fonts = {}
def _font(name, wght=None):
    k = (name, wght)
    if k not in _fonts:
        f = TTFont(f"{DL}/{name}.ttf")
        if "fvar" in f:
            f = instantiateVariableFont(f, {"wght": wght or 400, "opsz": 14})
        _fonts[k] = f
    return _fonts[k]

def text_path(s, font, size, wght=None):
    f = _font(font, wght)
    sc = size / f["head"].unitsPerEm
    cmap, gs, hmtx = f.getBestCmap(), f.getGlyphSet(), f["hmtx"]
    pen = SVGPathPen(gs, lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
    x = 0.0
    for ch in s:
        g = cmap[ord(ch)]
        gs[g].draw(TransformPen(pen, (sc, 0, 0, -sc, x, 0)))
        x += hmtx[g][0] * sc
    return pen.getCommands(), x

def text(s, x, y, fill, font="gochi", size=28, wght=None, anchor="middle"):
    d, w = text_path(s, font, size, wght)
    if anchor == "middle":
        x -= w / 2
    return f'<path transform="translate({x:.1f} {y:.1f})" d="{d}" fill="{fill}"/>'

# ---------- embedding helpers ----------
_n = [0]
def prefix_ids(svg):
    _n[0] += 1
    p = f"e{_n[0]}-"
    svg = re.sub(r'id="([^"]+)"', lambda m: f'id="{p}{m.group(1)}"', svg)
    svg = re.sub(r'url\(#([^)]+)\)', lambda m: f'url(#{p}{m.group(1)})', svg)
    svg = re.sub(r'href="#([^"]+)"', lambda m: f'href="#{p}{m.group(1)}"', svg)
    return svg

def inner_svg(path):
    s = open(path).read()
    s = re.sub(r"<title>.*?</title>", "", s)
    # skillicons wrap the real icon in an outer <svg>; take the innermost one
    m = list(re.finditer(r"<svg\b", s))
    s = s[m[-1].start():]
    s = s[: s.index("</svg>") + 6]
    return prefix_ids(s)

def place(svg, x, y, w, h, extra=""):
    end = svg.index(">")
    head = re.sub(r'\s(width|height|x|y|style|class)="[^"]*"', "", svg[:end])
    head = head.replace("<svg", f'<svg x="{x:.1f}" y="{y:.1f}" width="{w}" height="{h}" {extra}', 1)
    return head + svg[end:]

# ---------- palettes ----------
THEME = {
    "light": dict(card="#FFF9EC", line="#EADFCB", ink="#2A1D0E", muted="#7D6E5C", head="#FFFDF6",
                  stroke="#2A1D14", eye="#2A1D14", purple="#7C4DFF", strike="#E5484D", tile="#F3E9D4",
                  table="#F3E9D4", bubble="#FFFFFF", sk="light", glow="#E9DFFF", note="#FFF4C2", lens="#CFE8FF", past=".82"),
    "dark": dict(card="#1B1E1C", line="#323632", ink="#EEEADF", muted="#A7AAA1", head="#221E2B",
                 stroke="#E6DFCD", eye="#F4EFE2", purple="#A77BFF", strike="#FF6B6E", tile="#272A28",
                 table="#272A28", bubble="#232624", sk="dark", glow="#3A2D5C", note="#3A3526", lens="#5B7FA6", past=".72"),
}

PAST = ["rust", "go", "py", "ts", "js", "dart", "kotlin", "swift",
        "kubernetes", "grafana", "prometheus", "postgres", "nix", "tauri", "react", "flutter"]

def simple_tile(name, x, y, s, bg, fg):
    icon = open(f"{DL}/si-{name}.svg").read()
    d = re.search(r'd="([^"]+)"', icon).group(1)
    pad = s * 0.2
    k = (s - 2 * pad) / 24
    return (f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="{s*60/256:.1f}" fill="{bg}"/>'
            f'<path transform="translate({x+pad:.1f} {y+pad:.1f}) scale({k:.3f})" d="{d}" fill="{fg}"/>')

def robot(cx, top, tilt, c, logo, w=74, h=60, look=0):
    """Garden-style robot head: tilted square head, dot eyes, no mouth, brand-logo antenna bulb."""
    x0, y0 = cx - w / 2, top
    head = (f'<path d="M{x0+10} {y0+1}C{x0+30} {y0-.5} {x0+48} {y0+.6} {x0+w-10} {y0}'
            f'c6 0 10 4 10 10.5c.4 13 .3 26-.2 {h-22}c-.2 6-4 10-10 10'
            f'c-18 .8-36 .6-{w-20} -.2c-6 -.2-10-4-10-10c-.4-13-.4-26 0-{h-22}'
            f'c.2-6 4-10 10-10.3Z" fill="{c["head"]}" stroke="{c["stroke"]}" stroke-width="2.4" stroke-linejoin="round"/>')
    eyes = (f'<circle class="eye" cx="{cx-14+look}" cy="{y0+h*0.52:.1f}" r="5" fill="{c["eye"]}"/>'
            f'<circle class="eye" cx="{cx+14+look}" cy="{y0+h*0.52:.1f}" r="5" fill="{c["eye"]}"/>')
    ant = f'<path d="M{cx} {y0}c-.4-4 .3-8 0-12" fill="none" stroke="{c["stroke"]}" stroke-width="2.4" stroke-linecap="round"/>'
    arcs = (f'<path d="M{cx-28} {y0-44}a16 16 0 0 0 0 20M{cx+28} {y0-44}a16 16 0 0 1 0 20" fill="none" '
            f'stroke="{c["purple"]}" stroke-width="2" stroke-linecap="round" opacity=".8"/>')
    bulb = f'<circle cx="{cx}" cy="{y0-34}" r="22" fill="{c["bubble"]}" stroke="{c["stroke"]}" stroke-width="2.2"/>' + \
        place(logo, cx - 15, y0 - 49, 30, 30)
    return f'<g transform="rotate({tilt} {cx} {y0+h/2})">{ant}{arcs}{head}{eyes}{bulb}</g>'

def bubble(cx, y, h, tail_x, tail_y, c, label):
    w = text_path(label, "gochi", 19)[1] + 30
    x = cx - w / 2
    r = h / 2
    body = (f'<path d="M{x+r} {y}H{x+w-r}a{r} {r} 0 0 1 0 {h}H{tail_x+9}L{tail_x} {tail_y}L{tail_x-3} {y+h}H{x+r}'
            f'a{r} {r} 0 0 1 0 -{h}Z" fill="{c["bubble"]}" stroke="{c["stroke"]}" stroke-width="1.8" stroke-linejoin="round"/>')
    return body + text(label, x + w / 2, y + h / 2 + 6.5, c["ink"], size=19, anchor="middle")

def arrow(x1, y1, x2, y2, c, lift=40):
    """Bold hand-drawn swoosh with a filled head, aimed along the curve's end tangent."""
    import math
    c1 = (x1 + (x2 - x1) * .3, y1 - lift)
    c2 = (x1 + (x2 - x1) * .72, y2 - lift)
    dx, dy = x2 - c2[0], y2 - c2[1]
    n = math.hypot(dx, dy); ux, uy = dx / n, dy / n
    L, Wd = 24, 14
    bx, by = x2 - ux * L * .55, y2 - uy * L * .55          # body stops inside the head
    tip = (x2 + ux * L * .45, y2 + uy * L * .45)
    base = (x2 - ux * L * .55, y2 - uy * L * .55)
    l = (base[0] - uy * Wd, base[1] + ux * Wd); r = (base[0] + uy * Wd, base[1] - ux * Wd)
    col = c["purple"]
    return (f'<path d="M{x1} {y1}C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {bx:.1f} {by:.1f}" fill="none" '
            f'stroke="{col}" stroke-width="7" stroke-linecap="round"/>'
            f'<path d="M{tip[0]:.1f} {tip[1]:.1f}L{l[0]:.1f} {l[1]:.1f}Q{base[0]+ux*4:.1f} {base[1]+uy*4:.1f} {r[0]:.1f} {r[1]:.1f}Z" '
            f'fill="{col}" stroke="{col}" stroke-width="3" stroke-linejoin="round"/>')

def magnifier(x, y, c, rot=-20):
    return (f'<g transform="rotate({rot} {x} {y})">'
            f'<path d="M{x} {y+13}v20" stroke="#8A5A3B" stroke-width="6" stroke-linecap="round"/>'
            f'<path d="M{x} {y+13}v20" stroke="{c["stroke"]}" stroke-width="1.6" stroke-linecap="round" opacity=".0"/>'
            f'<circle cx="{x}" cy="{y}" r="13" fill="{c["lens"]}" fill-opacity=".55" stroke="{c["stroke"]}" stroke-width="2.6"/>'
            f'<path d="M{x-6} {y-5}a8 8 0 0 1 5-4" fill="none" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round"/></g>')

def chart(x, y, c):
    bars = "".join(f'<rect x="{x+6+i*10}" y="{y+30-h}" width="7" height="{h}" rx="1.5" fill="{col}"/>'
                   for i, (h, col) in enumerate([(10, c["muted"]), (16, c["muted"]), (24, c["purple"])]))
    return (f'<g transform="rotate(6 {x+20} {y+18})"><rect x="{x}" y="{y}" width="42" height="38" rx="5" fill="{c["bubble"]}" '
            f'stroke="{c["stroke"]}" stroke-width="2.2"/>{bars}'
            f'<path d="M{x+5} {y+33}h32" stroke="{c["stroke"]}" stroke-width="1.6" stroke-linecap="round"/></g>')

def wrench(x, y, c, scale=1.5, rot=30):
    return (f'<g transform="translate({x} {y}) rotate({rot}) scale({scale}) translate(-50 -48)">'
            f'<rect x="47.6" y="40" width="5" height="20" rx="2.4" fill="#B9C2CC" stroke="{c["stroke"]}" stroke-width="1.6"/>'
            f'<path d="M44.6 36a6 6 0 1 0 11 0l-3 3h-5Z" fill="#B9C2CC" stroke="{c["stroke"]}" stroke-width="1.6" stroke-linejoin="round"/></g>')


def problem_card(x, y, c, rot=-8):
    l1, l2 = "a real-world", "problem"
    w = max(text_path(l1, "gochi", 18)[1], text_path(l2, "gochi", 18)[1]) + 26
    return (f'<g transform="rotate({rot} {x + w/2} {y + 30})">'
            f'<rect x="{x}" y="{y}" width="{w:.1f}" height="60" rx="6" fill="{c["note"]}" stroke="{c["stroke"]}" stroke-width="2.2"/>'
            + text(l1, x + w / 2, y + 26, c["ink"], size=18, anchor="middle")
            + text(l2, x + w / 2, y + 48, c["ink"], size=18, anchor="middle") + "</g>")

def build(mode):
    c = THEME[mode]
    W, H = 1190, 420
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
           f'aria-label="My past: Rust, Go, Python, TypeScript, JavaScript, Dart, Kotlin, Swift, Kubernetes, Grafana, '
           f'Prometheus, PostgreSQL, Nix, Tauri, React, Flutter, Argo CD, ClickHouse and DuckDB. Me, now: three robots with '
           f'Claude, Codex and Gemini antennas talk through a real-world problem: what does it really need, measure it, build our own if nothing fits.">',
           '<defs><filter id="past" color-interpolation-filters="sRGB"><feColorMatrix type="matrix" '
           'values="0.788 0.269 0.066 0 0 0.122 0.890 0.059 0 0 0.095 0.187 0.696 0 0 0 0 0 1 0"/></filter></defs>',
           '<style>.eye{transform-box:fill-box;transform-origin:center;animation:blink 5.5s infinite}'
           '.eye2{animation-delay:1.7s}.eye3{animation-delay:3.1s}'
           '@keyframes blink{0%,92%,100%{transform:scaleY(1)}95%{transform:scaleY(.12)}}</style>',
           f'<rect x="12" y="12" width="{W-24}" height="{H-24}" rx="24" fill="{c["card"]}" stroke="{c["line"]}" stroke-width="2"/>']

    # ---- BACK THEN: faded, scattered like old photos ----
    S, G, X0, Y0 = 56, 14, 60, 104
    tilts = [-4, 2, -1, 3, -3, 1, -2, 4, -1, 2, 3, -3, 1, -2, 2, -4, 1, -1, 3, -2]
    tiles = []
    for i, name in enumerate(PAST + ["argo", "clickhouse", "duckdb", "more"]):
        r, q = divmod(i, 5)
        x, y = X0 + q * (S + G), Y0 + r * (S + G)
        if name in PAST:
            t = place(inner_svg(f"{DL}/sk-{name}-{c['sk']}.svg"), x, y, S, S)
        elif name == "argo":
            t = simple_tile("argo", x, y, S, c["tile"], "#EF7B4D")
        elif name == "clickhouse":
            t = simple_tile("clickhouse", x, y, S, "#1E1E1E", "#FAFF69")
        elif name == "duckdb":
            t = simple_tile("duckdb", x, y, S, "#FFF100", "#000000")
        else:
            t = (f'<rect x="{x+1}" y="{y+1}" width="{S-2}" height="{S-2}" rx="13" fill="none" '
                 f'stroke="{c["muted"]}" stroke-width="1.6" stroke-dasharray="4 4"/>'
                 + "".join(f'<circle cx="{x + S / 2 + d}" cy="{y + S / 2}" r="2.6" fill="{c["muted"]}"/>' for d in (-10, 0, 10)))
        tiles.append(f'<g transform="rotate({tilts[i]} {x + S/2} {y + S/2})">{t}</g>')
    out.append(f'<g filter="url(#past)" opacity="{c["past"]}">{"".join(tiles)}</g>')
    out.append(text("my past", X0 + 168, 70, c["muted"], size=34, anchor="middle"))

    out.append(arrow(420, 268, 526, 256, c))

    # ---- ME, NOW: I bring a real problem, the crew talks it through ----
    logos = {n: inner_svg(f"{DL}/{n}-color.svg") for n in ("claude", "codex", "gemini")}
    out.append(text("me, now", 820, 70, c["ink"], size=34, anchor="middle"))
    out.append(problem_card(560, 244, c, rot=-6))
    out.append(bubble(734, 146, 34, 740, 188, c, "what does it really need?"))
    out.append(bubble(900, 96, 34, 866, 176, c, "measure it, don't guess"))
    out.append(bubble(1040, 150, 34, 990, 192, c, "nothing fits? build our own!"))
    out.append(robot(730, 252, -5, c, logos["claude"], look=-3))
    out.append(robot(850, 240, 2, c, logos["codex"], look=-3).replace('class="eye"', 'class="eye eye2"'))
    out.append(robot(970, 254, 6, c, logos["gemini"], look=-3).replace('class="eye"', 'class="eye eye3"'))
    out.append(magnifier(684, 304, c, rot=-35))
    out.append(chart(829, 288, c))
    out.append(wrench(1016, 304, c, scale=1.7, rot=35))
    out.append(text("always learning with AI, never boxed in by what I knew before", 820, 384, c["muted"], size=24, anchor="middle"))

    out.append("</svg>\n")
    return "".join(out)

for m in ("light", "dark"):
    open(f"{OUT}/technologies-{m}.svg", "w").write(build(m))
