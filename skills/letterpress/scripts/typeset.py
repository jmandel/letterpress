from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
import uharfbuzz as hb, numpy as np
from pathlib import Path
from functools import cache
from html import escape


@cache
def font(name):
    p = Path("fonts", name + "-Regular.ttf")
    return TTFont(p).getGlyphSet(), hb.Font(hb.Face(p.read_bytes()))


@cache
def shape(s, name, track=0):
    g, f = font(name)
    b = hb.Buffer()
    b.add_str(s)
    b.guess_segment_properties()
    hb.shape(f, b)
    items = []
    bounds = []
    x = 0
    for info, p in zip(b.glyph_infos, b.glyph_positions):
        assert info.codepoint, s
        key = g.font.getGlyphName(info.codepoint)
        a = g[key]
        pen = BoundsPen(g)
        a.draw(pen)
        if pen.bounds:
            dx = x + p.x_offset
            dy = p.y_offset
            bounds.append(np.array(pen.bounds) + [dx, dy, dx, dy])
            items.append((key, dx, dy))
        x += p.x_advance + track
    l, d = np.min(bounds, 0)[:2]
    r, t = np.max(bounds, 0)[2:]
    return r - l, t - d, [(key, x - l, t - y) for key, x, y in items]


from math import sin, cos, pi, radians

art = []


@cache
def path(n, k):
    g, _ = font(n)
    pen = SVGPathPen(g)
    g[k].draw(pen)
    return pen.getCommands()


def place(n, k, x, y, a, scale):
    art.append(
        f'<path data-font="{n}" data-key="{k}" transform="translate({x} {y}) rotate({a}) scale({scale} {-scale})" d="{path(n,k)}"/>'
    )


def settype(s, n, x, y, h=None, w=None, a=0, track=0, ornament=False):
    if (h is None) == (w is None):
        raise ValueError("Supply exactly one ink dimension")
    width, height, items = shape(s, n, track)
    scale = h / height if h else w / width
    role = "ornament" if ornament else "lyrics"
    art.append(f'<g data-role="{role}" aria-label="{escape(s)}">')
    t = radians(a)
    for k, dx, dy in items:
        u, v = (dx - width / 2) * scale, (dy - height / 2) * scale
        place(n, k, x + u * cos(t) - v * sin(t), y + u * sin(t) + v * cos(t), a, scale)
    art.append("</g>")


def ratio(s, n):
    w, h, _ = shape(s, n)
    return w / h


def save(file, width, height, ink="#000000"):
    data = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}"><g fill="{ink}" transform="translate(0 0)">'
        + "".join(art)
        + "</g></svg>"
    )
    Path(file).write_text(data)


def word(s, n, a=0):
    rr = ratio(s, n)
    return (
        rr if not a else 1 / rr,
        lambda x, y, h: settype(s, n, x, y, w=h if a else h * rr, a=a),
    )


def script(s):
    return word(s, "Lobster")


def up(s, n):
    return word(s, n, -90)


def chain(*parts, g=0.135):
    r = sum(k for k, f in parts) + g * (len(parts) - 1)

    def draw(x, y, h):
        p = x - r * h / 2
        for k, f in parts:
            f(p + k * h / 2, y, h)
            p += (k + g) * h

    return r, draw


def stack(*parts, g=0.085):
    r = 1 / (sum(1 / k for k, f in parts) + g * (len(parts) - 1))

    def draw(x, y, h):
        p = y - h / 2
        for k, f in parts:
            fh = r * h / k
            f(x, p + fh / 2, fh)
            p += fh + g * r * h

    return r, draw
