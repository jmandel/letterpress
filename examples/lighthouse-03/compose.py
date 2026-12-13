from typeset import *
import cairosvg
from PIL import Image, ImageColor
from io import BytesIO
from check_type import audit

A, B, R = "Anton", "Bevan", "Righteous"
W = 1800
C = W / 2
y = 122


def mark(s, f, x, y, h, a=0):
    settype(s, f, x, y, h=h, a=a, ornament=True)


def box(s, f=A, tr=35):
    if s in ("NIGHT,", "SEE THE", "OF CLOUD BY DAY."):
        tr = 63
    if s == "A SPEECHLESS WRATH,":
        tr = 73
    if s == "TWILIGHT":
        tr = 100
    w, h, items = shape(s, f, tr)
    ht = shape(s.rstrip(",;"), f, tr)[1]

    def draw(x, y, t):
        art.append(f'<g aria-label="{s}">')
        for k, dx, z in items:
            scale = t / ht
            if k == "comma" and f == B:
                scale *= 0.77
                if s in ("BRIGHT,", "TIDES,"):
                    scale *= 0.85
            place(
                f, k, x + (dx - w / 2) * t / ht, y + t / 2 + (z - ht) * scale, 0, scale
            )
        art.append("</g>")

    return w / ht, draw


def row(w, s, f=A, g=7, tr=35):
    global y
    r, d = box(s, f, tr) if isinstance(s, str) else s
    d(C, y + w / r / 2, w / r)
    y += w / r + g


def ray(s, f, left, right, y, reverse=False):
    w, h, items = shape(s, f, 47)
    H = shape("M", f)[1]
    steps = []
    for i, (k, x, z) in enumerate(items):
        factor = 1.71 - 1.22 * x / w if reverse else 0.49 + 1.22 * x / w
        span = items[i + 1][1] - x if i + 1 < len(items) else w - x
        steps.append((factor, span))
    scale = (right - left) / sum(a * b for a, b in steps)
    art.append(f'<g aria-label="{s}">')
    for (k, x, z), (a, b) in zip(items, steps):
        place(f, k, left, y + (z - H * 0.5) * scale * a, 0, scale * a)
        left += scale * a * b
    art.append("</g>")


mark("!", R, C, y + 33, 66, 180)
y += 73
row(124, "THE", B)
row(232, "ROCKY", B)
row(364, "LEDGE RUNS", B)
row(574, "FAR INTO THE SEA,", A, tr=82)
y += 8
ray("AND ON ITS OUTER", R, 85, 611, y + 75, True)
mark("I", B, 664, y + 75, 150)
w, h, letters = shape("POINT,", R)
art.append('<g aria-label="POINT,">')
for (k, x, z), offset, height in zip(
    letters, [-179, -109, 44, 65, 124, 168], [77, 144, 69, 69, 69, 69]
):
    pen = BoundsPen(font(R)[0])
    font(R)[0][k].draw(pen)
    r = height / shape("O", R)[1]
    place(
        R,
        k,
        C + offset - pen.bounds[0] * r,
        y + 75 + (z - shape("O", R)[1] / 2) * r,
        0,
        r,
    )
art.append("</g>")
mark("*", R, C - 37, y + 75, 68)
ray("SOME MILES AWAY,", R, 1189, 1715, y + 75)
mark("I", B, 1136, y + 75, 150)
y += 166
row(680, "THE LIGHTHOUSE", A, tr=30)
row(531, "LIFTS ITS MASSIVE", B)
row(440, "MASONRY,", B)
y += 7


def pair(a, b, f=A, g=0.05):
    return stack(box(a, f), box(b, f), g=g)


def join(*args):
    return chain(*args, g=0.15)


row(358, join(box("A PILLAR"), up("OF", A)))
row(362, join(box("FIRE", B), pair("BY", "NIGHT,")))
row(372, "OF CLOUD BY DAY.", B)
row(378, "EVEN AT THIS DISTANCE")
row(386, join(pair("I CAN", "SEE THE"), box("TIDES,", B)), g=18)
row(398, "UPHEAVING, BREAK")
row(405, "UNHEARD ALONG ITS BASE,")
row(416, "A SPEECHLESS WRATH,", B)
row(425, "THAT RISES AND SUBSIDES")
row(433, "IN THE WHITE LIP AND")
row(441, "TREMOR OF THE FACE.", B)
row(449, "AND AS THE EVENING")
row(460, "DARKENS, LO! HOW")
row(476, "BRIGHT,", B, g=18)
row(488, "THROUGH THE DEEP")
row(
    496,
    join(box("PURPLE", B), pair("OF THE", "TWILIGHT", g=0.06), box("AIR,", A)),
    g=11,
)
row(508, join(box("BEAMS"), pair("FORTH", "THE SUDDEN")))
row(524, "RADIANCE", B)
row(536, join(pair("OF", "ITS"), box("LIGHT", B)))
row(554, "WITH STRANGE, UNEARTHLY")
row(562, "SPLENDOR IN THE GLARE!", B)
row(573, "NOT ONE ALONE; FROM EACH")
row(585, "PROJECTING CAPE", B)
row(596, "AND PERILOUS REEF ALONG")
row(610, "THE OCEAN'S VERGE,", g=16)
row(620, "STARTS INTO LIFE A DIM,")
row(634, "GIGANTIC SHAPE,", B, g=16)
row(650, join(pair("HOLDING", "ITS"), box("LANTERN")))
row(664, "O'ER THE RESTLESS SURGE.", B)
row(690, "LIKE THE GREAT GIANT")
row(788, "CHRISTOPHER", B)
row(908, "IT STANDS UPON THE BRINK")
row(1140, "OF THE TEMPESTUOUS WAVE,", B, g=14)
row(1344, "WADING FAR OUT AMONG THE ROCKS AND SANDS,", g=14)
row(1590, "THE NIGHT-O'ERTAKEN MARINER TO SAVE.", B)


def wave(s, n, tr, cy, width=1630, amplitude=22):
    w, h, items = shape(s, n, tr)
    t = np.linspace(0, 1, 5000)
    xx = C + width * (t - 0.5)
    yy = cy + amplitude * np.cos(4 * pi * t)
    dist = np.r_[0, np.hypot(np.diff(xx), np.diff(yy)).cumsum()]
    angle = np.arctan2(np.gradient(yy), np.gradient(xx))
    scale = dist[-1] / w
    art.append(f'<g aria-label="{s}">')
    for k, dx, dy in items:
        pen = BoundsPen(font(n)[0])
        font(n)[0][k].draw(pen)
        mid = (pen.bounds[0] + pen.bounds[2]) / 2
        x, b, a = [np.interp((dx + mid) * scale, dist, v) for v in (xx, yy, angle)]
        u, v = -mid * scale, (dy - h / 2) * scale
        place(
            n,
            k,
            x + u * cos(a) - v * sin(a),
            b + u * sin(a) + v * cos(a),
            a * 180 / pi,
            scale,
        )
    art.append("</g>")
    return scale * h


y += 85
for s in Path("excerpt.txt").read_text().splitlines()[-4:]:
    h = wave(s.strip().upper(), R, 50 if "JOYFUL" in s else 30, y)
    y += 69 if "Bending" in s else 65
H = 3600
save("master.svg", W, H)
master = Path("master.svg")
master.write_text(
    master.read_text().replace(
        'width="1800" height="3600"', 'width="12in" height="24in"'
    )
)
audit(master, "fonts", "excerpt.txt")
# Simulated horizontal roll. The same alpha carries the single ink and both blends.
render = cairosvg.svg2png(url=str(master), output_width=3600, output_height=7200)
alpha = Image.open(BytesIO(render)).getchannel("A")
print("Relief at 300 pixels/inch", alpha.getbbox())
paper = "#fff7e5"


def print_proof(file, stops, width):
    colors = [ImageColor.getrgb(c) for p, c in stops]
    face = np.stack(
        [
            np.interp(np.arange(2 * H) / 2, [p for p, c in stops], channel)
            for channel in zip(*colors)
        ],
        axis=-1,
    )
    img = Image.fromarray(face.astype("uint8")[:, None, :]).resize(
        alpha.size, Image.Resampling.NEAREST
    )
    sheet = Image.new("RGB", alpha.size, paper)
    sheet.paste(img, mask=alpha)
    if width != 3600:
        sheet = sheet.resize((width, 2 * width), Image.Resampling.LANCZOS)
    sheet.save(file, dpi=(width / 12, width / 12))


print_proof("single.png", [(0, "#122742")], 1200)
for shift in (0, 60):
    print_proof(
        "spread.png" if shift else "proof.png",
        [
            (240, "#28224c"),
            (335 + shift, "#ac3635"),
            (455 + shift, "#da690a"),
            (528 + shift, "#da690a"),
            (613 + shift * 2, "#a43031"),
            (804 + shift * 2, "#302356"),
            (1700, "#101d3d"),
            (2400, "#101d3d"),
            (3250, "#006771"),
        ],
        1200 if shift else 3600,
    )
