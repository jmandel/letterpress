from typeset import *
from check_type import audit
import cairosvg

A, B, R, L = "Anton", "Bevan", "Righteous", "Lobster"
X = 600
y = 0


def block(s, n=A, t=21):
    s = s if n == L else s.upper()
    w, h, _ = shape(s, n, t)
    return w / h, lambda x, y, h: settype(s, n, x, y, h=h, track=t)


def hanging(s):
    # Smaller punctuation lets an adjacent stack use the full cap height.
    s = s.upper()
    w, h, items = shape(s, B, 35)
    cap = shape(s[:-1], B, 35)[1]
    factor = 0.68
    end = items[-1][1]
    height = cap + (h - cap) * 0.36

    def draw(x, y, h):
        scale = h / height
        art.append(f'<g data-role="lyrics" aria-label="{s}">')
        for k, dx, dy in items:
            comma = k == "comma"
            place(
                B,
                k,
                x + (dx - (end + factor * (w - end)) / 2) * scale,
                y + (dy - height / 2 - (0.058 * cap if comma else 0)) * scale,
                0,
                scale * (factor if comma else 1),
            )
        art.append("</g>")

    return (end + factor * (w - end)) / height, draw


def row(w, *parts, g=0.245, pad=4):
    global y
    r, f = chain(*[block(b) if type(b) == str else b for b in parts], g=g)
    h = w / r
    f(X, y + h / 2, h)
    y += h + pad


def b(s):
    return block(s, B, 26)


def a(s):
    return block(s)


def r(s):
    return block(s, R, 38)


def l(s):
    return block(s, L, 0)


def ornament(s, n, x, y, h, angle=0):
    settype(s, n, x + X, y, h=h, a=angle, ornament=True)


def beam(data, left):
    halves = [p[0] * h / 2 for p, h in data]
    scale = 430 / (sum(halves) * 2 + 9 * (len(data) - 1))
    x = X - 563 if left else X + 133
    for ((_, f), h), half in zip(data, halves):
        f(x + scale * half, y + 61, h * scale)
        x += scale * (half * 2 + 9)


def head():
    global y
    y = 91
    ornament("•", R, 0, 69, 18)
    ornament("I", R, 0, 84, 8)
    row(40, l("The"), pad=2)
    row(81, b("rocky"), pad=3)
    row(128, r("ledge runs"), pad=3)
    row(181, r("far into the sea,"), pad=1)
    row(237, r("and on its outer point,"), pad=1)
    row(285, b("some miles away,"), pad=2)
    row(357, up("The", L), r("Lighthouse"), pad=4)
    row(242, block("lifts its massive masonry,", R, 85), pad=4)
    beam(
        [
            (a("A PILLAR"), 106),
            (up("of", L), 65),
            (a("fire"), 52),
            (l("by"), 44),
            (a("night,"), 36),
        ],
        True,
    )
    for side in [-1, 1]:
        ornament("I", R, side * 108, y + 61, 120)
    ornament("O", R, 0, y + 61, 54)
    for i in range(12):
        rad = i * pi / 6
        ornament("—", R, 44 * cos(rad), y + 61 + 44 * sin(rad), 5.6, i * 30)
    beam([(l("of"), 29), (r("cloud"), 44), (up("by", L), 53), (a("day."), 78)], False)
    y += 127
    row(395, r("Even at this distance I can see the tides,"), pad=2)
    row(333, r("Upheaving,"), "break unheard", pad=4, g=0.3)
    row(276, r("along its"), hanging("base,"), g=0.26)


def tower():
    global y
    start = y

    def tier(*parts, **kwargs):
        row(211 + 0.235 * (y - start), *parts, **kwargs)

    tier(a("A speechless"), hanging("wrath,"))
    tier(r("that rises"), l("and"), "subsides")
    tier(up("In the", L), b("white"), a("lip"))
    tier(r("and tremor of the face."))
    tier(l("And as"), "the evening darkens,")
    tier(b("lo!"), l("how"), "bright,")
    tier("Through the", r("deep purple"), g=0.34)
    tier(r("of the twilight air,"))
    tier(b("Beams"), stack(a("forth"), l("the"), g=0.075))
    tier("sudden", r("radiance"), g=0.32)
    tier(stack(a("of"), a("its"), g=0.08), b("light"))
    tier("With strange, unearthly")
    tier(r("splendor"), l("in the"), "glare!")
    tier(b("Not one alone;"), pad=2)
    tier("from each", r("projecting cape"), g=0.34)
    tier(l("And"), "perilous", b("reef"), l("along"))
    tier(r("the ocean's verge,"))
    tier(
        stack(r("Starts"), r("into"), g=0.06),
        b("life"),
        stack(l("a dim,"), a("gigantic"), g=0.06),
    )
    tier(hanging("shape,"), stack(a("Holding its"), r("lantern"), g=0.05))

    tier(l("o'er the"), r("restless"), a("surge."))
    tier(stack(l("Like the"), r("great"), g=0.055), b("giant"))
    tier(r("Christopher"), "it stands")
    tier(r("Upon the brink"), l("of the"))
    tier("tempestuous", hanging("wave,"))
    tier(l("Wading"), "far out among the")
    tier(b("rocks"), l("and"), hanging("sands,"))
    row(448, r("The night-o'ertaken"))
    row(523, b("mariner"), up("to", L), "save.")


def swell(s, n, phase, width, amp, track):
    global y
    s = s.upper()
    w, h, items = shape(s, n, track)
    t = np.linspace(0, 1, 4000)
    xx = X + width * (t - 0.5)
    yy = y + amp * np.sin(5 * pi * (xx - 45) / 1110 + phase)
    z = np.r_[0, np.hypot(np.diff(xx), np.diff(yy)).cumsum()]
    angle = np.arctan2(np.gradient(yy), np.gradient(xx))
    scale = z[-1] / w
    art.append(f'<g data-role="lyrics" aria-label="{escape(s)}">')
    for k, dx, dy in items:
        p = BoundsPen(font(n)[0])
        font(n)[0][k].draw(p)
        mid = (p.bounds[0] + p.bounds[2]) / 2
        at = (dx + mid) * scale
        x, cy, a = [np.interp(at, z, q) for q in (xx, yy, angle)]
        u, v = -mid * scale, (dy - h / 2) * scale
        place(
            n,
            k,
            x + u * cos(a) - v * sin(a),
            cy + u * sin(a) + v * cos(a),
            a * 180 / pi,
            scale,
        )
    art.append("</g>")
    y += h * scale + (2 if s.startswith("AND EVER") else 7)


head()
tower()
y += 64
for line, face, width, phase in zip(
    Path("excerpt.txt").read_text().splitlines()[-4:],
    [R, B, R, B],
    [995, 1100, 1020, 1110],
    [0, 0.08, 0.16, 0.24],
):
    swell(line, face, phase, width, 20, 98 if face == B else 43)
# The two inks switch only at complete runs.
navy = "#11384D"
red = "#C53E28"
H = int(y) + 65
save("lighthouse.svg", 1200, H)
master = (
    Path("lighthouse.svg")
    .read_text()
    .replace(f'width="1200" height="{H}"', f'width="16in" height="{H/75:.6f}in"')
)
Path("lighthouse.svg").write_text(master)
ink = red
for i, run in enumerate(art):
    if run.startswith("<g"):
        label = run.split('aria-label="')[1].split('"')[0]
        if label in ["LIFTS ITS MASSIVE MASONRY,", "I", "NOT ONE ALONE;", "Wading"]:
            ink = navy
        if label in ["The", "A PILLAR", "O", "BEAMS", "Like the"]:
            ink = red
        if label == "EVEN AT THIS DISTANCE I CAN SEE THE TIDES,":
            ink = navy
        art[i] = run.replace("<g ", f'<g fill="{ink}" ')
save("color.svg", 1200, H)
Path("color.svg").write_text(
    Path("color.svg")
    .read_text()
    .replace(f'width="1200" height="{H}"', f'width="16in" height="{H/75:.6f}in"')
)
cairosvg.svg2png(
    url="color.svg",
    write_to="proof.png",
    output_width=3600,
    output_height=3 * H,
    background_color="#FAF4E6",
)
audit("lighthouse.svg", "fonts", "excerpt.txt")
audit("color.svg", "fonts", "excerpt.txt")
