"""Turn text runs into SVG path data. stdin: JSON list of {id,font,wght,size,text}; stdout: {id:{d,w}}."""
import json, sys
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

FONT_DIR = sys.argv[1]
cache = {}

def font(name, wght):
    key = (name, wght)
    if key not in cache:
        f = TTFont(f"{FONT_DIR}/{name}.woff2")
        if "fvar" in f:
            f = instantiateVariableFont(f, {"wght": wght})
        cache[key] = f
    return cache[key]

def run(spec):
    f = font(spec["font"], spec.get("wght", 400))
    upm = f["head"].unitsPerEm
    s = spec["size"] / upm
    cmap = f.getBestCmap(); gs = f.getGlyphSet(); hmtx = f["hmtx"]
    kern = {}
    pen = SVGPathPen(gs, lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
    x = 0.0
    ls = spec.get("tracking", 0) * spec["size"]
    for ch in spec["text"]:
        g = cmap.get(ord(ch))
        if g is None:
            raise SystemExit(f"missing glyph {ch!r} in {spec['font']}")
        gs[g].draw(TransformPen(pen, (s, 0, 0, -s, x, 0)))
        x += hmtx[g][0] * s + ls
    return {"d": pen.getCommands(), "w": round(x - ls, 2)}

specs = json.load(sys.stdin)
json.dump({sp["id"]: run(sp) for sp in specs}, sys.stdout)
