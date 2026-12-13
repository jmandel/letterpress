from typeset import *
from check_type import audit
import cairosvg

A, B, L, R = "Anton", "Bevan", "Lobster", "Righteous"
X = 800
y = 125


def mark(c, n, x, y, w, a=0):
    settype(c, n, X + x, y, w=w, a=a, ornament=True)


def piece(s, n=A, t=32):
    if n == L:
        t = 0
    w, h, _ = shape(s, n, t)
    return w / h, lambda x, y, h: settype(s, n, x, y, h=h, track=t)


def row(p, w=None, g=6):
    global y
    if type(p) == str:
        p = piece(p)
    if w == None:
        w = 334 + 0.17 * (y - start)
    r, d = p
    h = w / r
    d(X, y + h / 2, h)
    y += h + g


def pair(s, t, n=A, m=A):
    return stack(piece(s, n), piece(t, m), g=0.038)


def link(*args):
    return chain(*args, g=0.157)


mark("•", R, 0, y, 28)
mark("|", L, 0, y + 33, 3)
y += 58
row(piece("THE", B), 92)
row(piece("ROCKY", B), 193)
row(piece("LEDGE RUNS", B), 313)
row(piece("FAR INTO THE SEA,", B), 445, 2)
row("AND ON ITS OUTER POINT, SOME MILES AWAY,", 527, 7)
cy = y + 84
for sign in [-1, 1]:
    for u in [105, 193]:
        mark("|", L, u * sign, cy, 14.6)
    for j in range(-2, 3):
        a = j * 6
        for dist, w in [(326, 182), (518, 142), (648, 76)]:
            if abs(j) == 1 and dist == 648:
                continue
            mark(
                "—",
                B,
                sign * dist * cos(radians(a)),
                cy + dist * sin(radians(a)),
                w,
                sign * a,
            )
settype("The", L, X, cy, w=161)

y += 175
row(piece("LIGHTHOUSE", B), 645, 9)
row(piece("LIFTS ITS MASSIVE MASONRY,", B), 520, 4)
start = y
row(link(piece("A PILLAR"), piece("of", L), piece("FIRE", B)))
row("BY NIGHT, OF CLOUD BY DAY.")
row(piece("EVEN AT THIS DISTANCE", B))
row("I CAN SEE THE TIDES,")
row("UPHEAVING, BREAK UNHEARD")
row(piece("ALONG ITS BASE,", B))
row("A SPEECHLESS WRATH,")
row("THAT RISES AND SUBSIDES")
row(piece("IN THE WHITE LIP", B))
row("AND TREMOR OF THE FACE.")
row("AND AS THE EVENING DARKENS,")
row(link(piece("lo!", L), pair("HOW", "BRIGHT,", B, B)))
row("THROUGH THE DEEP PURPLE")
row(piece("OF THE TWILIGHT AIR,", B))
row(link(piece("BEAMS", B), pair("FORTH", "THE SUDDEN", B)))
row(link(pair("RADIANCE", "OF ITS", A, B), piece("LIGHT", B)))
row("WITH STRANGE, UNEARTHLY")
row(link(piece("Splendor", L), pair("IN THE", "GLARE!", B)), g=3)
row("NOT ONE ALONE; FROM EACH PROJECTING CAPE")
row(piece("AND PERILOUS REEF", B))
row("ALONG THE OCEAN'S VERGE,")
row(piece("STARTS INTO LIFE A DIM,", B))
row("GIGANTIC SHAPE,")
row(link(pair("HOLDING", "ITS", A, B), piece("LANTERN", B)))
row("O'ER THE RESTLESS SURGE.")
row("LIKE THE GREAT GIANT CHRISTOPHER IT STANDS")
row(piece("UPON THE BRINK OF THE", B))
row("TEMPESTUOUS WAVE,")
row(piece("WADING FAR OUT AMONG", B), 720)
row(piece("THE ROCKS AND SANDS,", B), 950)
row(piece("THE NIGHT-O'ERTAKEN MARINER TO SAVE.", B), 1190)


def water(s, y, w, n):
    width, height, items = shape(s, n, 56)
    xx = np.linspace(-w / 2, w / 2, 8000)
    yy = y + 20 * np.sin(xx * 2 * pi / 580 + 0.65)
    z = np.r_[0, np.hypot(np.diff(xx), np.diff(yy)).cumsum()]
    angle = np.arctan2(np.gradient(yy), np.gradient(xx))
    scale = z[-1] / width
    art.append(f'<g aria-label="{s}">')
    for k, dx, dy in items:
        p = BoundsPen(font(n)[0])
        font(n)[0][k].draw(p)
        mid = (p.bounds[0] + p.bounds[2]) / 2
        x, b, a = [np.interp((dx + mid) * scale, z, q) for q in (xx, yy, angle)]
        u, v = -mid * scale, (dy - height / 2) * scale
        place(
            n,
            k,
            X + x + u * cos(a) - v * sin(a),
            b + u * sin(a) + v * cos(a),
            a * 180 / pi,
            scale,
        )
    art.append("</g>")


for i, line in enumerate(Path("excerpt.txt").read_text().strip().splitlines()[-4:]):
    water(line.strip().upper(), y + 78 + i * 59, 1390, R)
H = 2700
save("master.svg", 1600, H)
master = Path("master.svg")
data = master.read_text().replace(
    'width="1600" height="2700"', 'width="16in" height="27in"'
)
master.write_text(data)
audit("master.svg", "fonts", "excerpt.txt")
from PIL import Image
from io import BytesIO

# Render once. All color studies share the same coverage mask.
coverage = Image.open(
    BytesIO(cairosvg.svg2png(bytestring=data.encode(), dpi=200))
).getchannel("A")


def proof(stops, file):
    from PIL import ImageColor

    pos, inks = zip(*stops)
    colors = np.asarray([ImageColor.getrgb(c) for c in inks])
    strip = np.stack([np.interp(np.arange(5400) / 2, pos, c) for c in colors.T], axis=1)
    ink = Image.fromarray(np.uint8(strip[:, None, :])).resize(coverage.size)
    paper = Image.new("RGB", ink.size, "#faf4e4")
    paper.paste(ink, mask=coverage)
    paper.save(file, dpi=(200, 200))


stops = [
    (230, "#341c39"),
    (360, "#b53127"),
    (cy - 24, "#e88011"),
    (cy + 24, "#e88011"),
    (600, "#b53127"),
    (890, "#421f44"),
    (1420, "#292043"),
    (2000, "#102d41"),
    (2400, "#006377"),
]
proof(stops, "proof.png")
