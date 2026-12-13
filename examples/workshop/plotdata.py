from measure import *
import base64, io
from collections import Counter

parts = {
    "Piano": (
        [311, 480, 636, 730],
        ["Opening", "Memory", "Middle verse", "Sing us a song", "Piano man"],
    ),
    "Camera": (
        [135, 197, 379, 445],
        ["Top controls", "Upper body", "Beside the lens", "Kodachrome", "Lower body"],
    ),
    "Sunrise": (
        [368, 474, 611, 707],
        ["Opening script", "Morning", "Dewfall", "Garden", "Closing lines"],
    ),
    "Submarine": (
        [398, 506, 638, 763, 899],
        [
            "Tower",
            "Upper deck",
            "Title",
            "Friends & chorus",
            "Spoken passage",
            "Closing echoes",
        ],
    ),
}
data = {}


def q(rs, i):
    vals = [x[i] for x in rs if x[i] != None]
    weights = [x[1] - x[0] for x in rs if x[i] != None]
    return (
        np.round(
            np.percentile(np.repeat(vals, weights), [10, 25, 50, 75, 90]), 2
        ).tolist()
        if vals
        else []
    )


for n in ["Submarine", "Piano", "Camera", "Sunrise", "A"]:
    key = "Submarine" if n == "A" else n
    im = read(key)
    boxes = areas[key]
    if n == "Submarine":
        boxes = [
            (x, z, t - 2 if t <= 504 else (t + 1 if t <= 636 else t + 2), b + 2)
            for x, z, t, b in boxes
        ]
        im = Image.open("open.png").convert("RGB")
    a, rs = measure(key, im, boxes)
    # Rejoin crossbars and portholes within a single title band.
    if key == "Submarine":
        new = []
        for row in rs:
            _, x, z, t, b, h, ink, *g = row
            if x in (728, 845, 922, 1027) and 506 <= t < 635:
                if new[-1][3] >= 506 and new[-1][1] == x:
                    continue
                y = 510 if n == "Submarine" else 509
                last = new[-1]
                gap = y - last[4]
                cover = np.mean(np.asarray(im)[y : y + 123, x:z, 0] > 135)
                row = [
                    key,
                    x,
                    z,
                    y,
                    y + 123,
                    123,
                    cover,
                    gap,
                    2 * gap / (123 + last[5]),
                ]
            rsame = new and new[-1][1] == x
            if rsame and len(row) > 7:
                row[7] = t - new[-1][4]
                row[8] = 2 * row[7] / (h + new[-1][5])
            if rsame and len(row) > 7:
                row[7] = row[3] - new[-1][4]
                row[8] = 2 * row[7] / (row[5] + new[-1][5])
            new.append(row)
        rs = new
    # Omit samples across a vertical connector, rules and the curved lettering at the lens.
    if key == "Piano":
        rs = [r for r in rs if r[1] != 875]
        for r in rs:
            if r[1] == 588 and r[3] in (264, 319):
                del r[7:]
    if key == "Camera":
        rs = [r for r in rs if not (r[1] == 1072 and 240 <= r[3] < 334)]
        for r in rs:
            if r[1] == 1072 and 333 <= r[3] < 350:
                del r[7:]
    a["p50"] = np.median(np.repeat([r[5] for r in rs], [r[2] - r[1] for r in rs]))
    edges, labels = parts[key]
    out = []
    for row in rs:
        _, x, z, t, b, h, ink, *g = row
        if g:
            assert out[-1][0] == x
            before = out[-1][3] - out[-1][2]
        out.append(
            [
                int(x),
                int(z),
                t,
                b,
                int(np.searchsorted(edges, (t + b) / 2)),
                round(g[1] * 100, 2) if g else None,
                round(ink * 100, 1),
                round(h / a["p50"], 3),
                round(max(h, before) / min(h, before), 3) if g else None,
                g[0] if g else None,
            ]
        )
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=90)
    data[n] = dict(
        rows=out,
        labels=labels,
        photo="data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode(),
        width=im.width,
        height=im.height,
    )
    for j, k in enumerate(["ALL"] + labels):
        r = [row for row in out if not j or row[4] == j - 1]
        print(n, k, len(r), *[q(r, i) for i in range(5, 9)])
with open("observations.csv", "w") as f:
    w = csv.writer(f)
    w.writerow(
        "print part x0 x1 y0 y1 gap_percent ink_percent height_over_median adjacent_height_ratio gap_pixels".split()
    )
    for n, d in data.items():
        for r in d["rows"]:
            w.writerow([n, d["labels"][r[4]], *r[:4], *r[5:]])
Path("data.json").write_text(json.dumps(data))
