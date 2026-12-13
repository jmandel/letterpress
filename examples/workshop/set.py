from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
import uharfbuzz as hb, numpy as np, cairosvg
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
        if name == "Anton":
            x += 30
        if name == "Righteous" and key in ["K", "X"]:
            x += 62
    l, d = np.min(bounds, 0)[:2]
    r, t = np.max(bounds, 0)[2:]
    return r - l, t - d, [(key, x - l, t - y) for key, x, y in items]


from math import sin, cos, pi, radians
from check_type import audit

R, C = "Righteous", "Coiny"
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


bend = 0


def settype(s, n, x, y, h=None, w=None, a=0, track=0, ornament=False):
    width, height, items = shape(s, n, track)
    scale = float(h / height if h else w / width)
    # Seat ink by the caps and let the commas hang into the gutter.
    if s == "AYE-AYE,":
        y += 2.8
    if s == lines[16]:
        y += 1.8
    if s == "CAPTAIN,":
        y += 1.4
    if s == "CAPTAIN":
        y -= 1.2
    role = "ornament" if ornament else "lyrics"
    art.append(f'<g data-role="{role}" aria-label="{escape(s)}">')
    rigid = a or n == "Lobster"
    if rigid and bend:
        q = (x - 1060) / 640
        y += bend * q**4
        a += np.degrees(np.arctan(4 * bend * q**3 / 640))
    for k, dx, dy in items:
        u, v = (dx - width / 2) * scale, (dy - height / 2) * scale
        if k == "comma" and s in ("AYE-AYE,", "CAPTAIN,"):
            v -= 3
        t = radians(a)
        if bend and not rigid:
            pen = BoundsPen(font(n)[0])
            font(n)[0][k].draw(pen)
            offset = (pen.bounds[0] + pen.bounds[2]) / 2 * scale
            pos = x + u + offset
            q = (pos - 1060) / 640
            slope = 4 * bend * q**3 / 640
            t = np.arctan(slope)
            place(
                n,
                k,
                pos - offset * cos(t) - v * sin(t),
                y + bend * q**4 - offset * sin(t) + v * cos(t),
                t * 180 / pi,
                scale,
            )
        else:
            place(
                n, k, x + u * cos(t) - v * sin(t), y + u * sin(t) + v * cos(t), a, scale
            )
    art.append("</g>")


A = "Anton"
lines = Path("lyrics.txt").read_text().upper().splitlines()


def ratio(s, n):
    w, h, it = shape(s, n)
    return w / h


def row(s, n, w, y, x=1030, track=0):
    width, h, _ = shape(s, n, track)
    high = w * h / width
    settype(s, n, x, y + high / 2, w=w, track=track)
    return y + high + 6


def wave(first):
    s = " ".join(lines[first : first + 4])
    n = R
    width, height, items = shape(s, n)
    t = np.linspace(0, 1, 4000)
    xx = 96 + 1700 * t
    yy = (1093 if first == 31 else 1135) + 26 * np.sin(5 * pi * t - 0.8)
    z = np.r_[0, np.hypot(np.diff(xx), np.diff(yy)).cumsum()]
    angle = np.arctan2(np.gradient(yy), np.gradient(xx))
    scale = z[-1] / (width + len(items) * 42)
    art.append(f'<g aria-label="{s}">')
    for i, (k, dx, dy) in enumerate(items):
        p = BoundsPen(font(n)[0])
        font(n)[0][k].draw(p)
        mid = (p.bounds[0] + p.bounds[2]) / 2
        at = (dx + mid + i * 42) * scale
        x, y, a = [np.interp(at, z, q) for q in (xx, yy, angle)]
        u, v = -mid * scale, (dy - height / 2) * scale
        place(
            n,
            k,
            x + u * cos(a) - v * sin(a),
            y + u * sin(a) + v * cos(a),
            a * 180 / pi,
            scale,
        )
    art.append("</g>")


L, S = "Lobster", "Bevan"


# Each piece exposes its natural width at unit height and a drawing function.
def word(s, n=A, a=0):
    rr = ratio(s, n)
    return (
        rr if not a else 1 / rr,
        lambda x, y, h: settype(s, n, x, y, w=h if a else h * rr, a=a),
    )


def script(s):
    return word(s, L)


def up(s, n=A):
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


def compose():
    global bend
    y = 208

    def lay(l, r, part, space=7, arc=0):
        nonlocal y
        global bend
        bend = arc
        k, draw = part
        h = (r - l) / k
        draw((l + r) / 2, y + h / 2, h)

        y += h + space
        bend = 0

    lay(
        905,
        1335,
        chain(
            up("in the", L),
            word("TOWN", S),
            stack(script("where I"), word("WAS", A)),
            word("BORN", A),
        ),
        5,
    )
    lay(
        906,
        1334,
        chain(word("LIVED A MAN", R), script("who"), word("SAILED TO SEA", A), g=0.24),
        5,
    )
    lay(
        902,
        1338,
        chain(word("AND HE TOLD US", A), script("of his"), word("LIFE", S), g=0.23),
        5,
    )
    lay(
        883,
        1357,
        chain(word("IN THE LAND", R), up("OF", R), word("SUBMARINES", A), g=0.2),
    )
    lay(
        702,
        1514,
        chain(
            word("SO WE SAILED ON", A),
            stack(script("to the"), word("SUN", S)),
            word("'TIL WE FOUND", R),
            g=0.17,
        ),
        6,
        20,
    )
    lay(
        525,
        1624,
        chain(
            word("A SEA", S),
            script("of"),
            word("GREEN", S),
            stack(word("AND WE LIVED", R), word("BENEATH THE WAVES", A), g=0.033),
            up("in our", L),
            word("YELLOW SUBMARINE", A),
            g=0.15,
        ),
        9,
        7,
    )
    anchor = y
    p = chain(
        stack(
            word("WE ALL", S), chain(word("LIVE", A), up("in a", L), g=0.095), g=0.032
        ),
        word("YELLOW", R),
        stack(word("SUBMARINE", A), word(lines[9], R), g=0.012),
        g=0.075,
    )
    lay(361, 1734, p, 7)
    H = 1373 / p[0]
    # Optical centers of the two L counters and the O, relative to the title.
    ox = (
        1734
        - (
            stack(word("SUBMARINE", A), word(lines[9], R), g=0.012)[0]
            + 0.075
            + ratio("YELLOW", R)
        )
        * H
    )
    for cx in [ox + u * H for u in [2.191, 2.932, 3.6725]]:
        settype("O", R, cx, anchor + 0.50 * H, h=0.34 * H, ornament=True)
    lay(
        265,
        1784,
        chain(
            up("and our", L),
            word("FRIENDS", S),
            stack(word("ARE ALL ABOARD", R), word("MANY MORE OF THEM", A), g=0.021),
            word("LIVE", A),
            stack(word("NEXT", S), word("DOOR", R), g=0.052),
            up("and the", L),
            word("BAND", S),
            stack(word("BEGINS", A), script("to play"), g=0.055),
            g=0.112,
        ),
        7,
    )

    lay(
        221,
        1810,
        chain(
            word("WE ALL LIVE IN A", A),
            word("YELLOW SUBMARINE", S),
            word(lines[16], A),
            g=0.32,
        ),
    )
    lay(
        286,
        1795,
        chain(
            word("FULL STEAM AHEAD,", S),
            stack(script("Mister"), word("BOATSWAIN,", A)),
            word("FULL STEAM AHEAD", S),
            g=0.15,
        ),
    )
    # Hang the first comma between the lines. Bring the answering phrase up to the baseline.
    row(lines[20], A, 521, y - 11, 634.5)
    row(lines[21], A, 556, y + 29, 649, 0)
    lay(
        935,
        1746,
        chain(
            word("AYE-AYE,", A),
            script("Sir,"),
            word("AYE-AYE", A),
            stack(word("CAPTAIN,", S), word("CAPTAIN", R), g=0.018),
            g=0.12,
        ),
        7,
        0,
    )
    for i, j, l, r in [
        (24, 26, 515, 1685),
        (26, 28, 620, 1617),
        (28, 30, 710, 1551),
        (30, 31, 823, 1440),
    ]:
        parts = []
        for s in lines[i:j]:
            call, echo = s.split(" (")
            parts.extend([word(call, R), word("(" + echo, A)])
        lay(l, r, chain(*parts, g=0.29), 7, {24: -5, 26: -15, 28: -37, 30: -104}[i])

    settype("J", R, 1180, 143, h=115, a=180, ornament=True)
    settype("I", R, 1228, 115, h=72, ornament=True)
    for x, y, h in [(1280, 125, 25), (1337, 93, 43), (1292, 54, 17), (1390, 44, 22)]:
        settype("O", R, x, y, h=h, ornament=True)
    cy = 700
    settype(",", C, 94, cy - 102, h=104, a=-49, ornament=True)
    settype(",", C, 142, cy + 102, h=104, a=131, ornament=True)
    settype("•", R, 118, cy, h=65, ornament=True)
    settype("=", R, 186, cy, w=48, ornament=True)


def export():
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="16in" height="10.4in" viewBox="0 0 1920 1248"><g transform="translate(15 33)" fill="INK">'
        + "".join(art)
        + "</g></svg>"
    )
    data = svg.replace("INK", "#ffcd31")
    Path("sub.svg").write_text(data)
    cairosvg.svg2png(
        bytestring=data.encode(),
        write_to="proof.png",
        output_width=1920,
        output_height=1248,
        background_color="#102f46",
    )
    plate = svg.replace("INK", "#000000")
    Path("plate.svg").write_text(plate)
    cairosvg.svg2pdf(bytestring=plate.encode(), write_to="plate.pdf")
    for file in ["sub.svg", "plate.svg"]:
        audit(file, "fonts", "lyrics.txt", [11, 12, 18, 19])


if __name__ == "__main__":
    compose()
    wave(31)
    wave(35)
    export()
