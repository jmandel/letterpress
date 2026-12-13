from pathlib import Path
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from scipy.signal import find_peaks
import numpy as np
import re, xml.etree.ElementTree as ET
import csv, json

# Vertical slices across uninterrupted bodies of type. (left,right,top,bottom)
areas = {
    "Piano": [
        (165, 207, 220, 729),
        (211, 292, 102, 1075),
        (300, 446, 103, 1062),
        (450, 578, 110, 1053),
        (588, 708, 115, 1048),
        (714, 766, 117, 1042),
        (770, 818, 190, 1036),
        (825, 869, 321, 1032),
        (875, 906, 420, 1031),
        (913, 971, 482, 1030),
        (981, 1040, 530, 1026),
        (1046, 1090, 584, 1025),
        (1098, 1125, 717, 1022),
    ],
    "Camera": [
        (220, 324, 137, 578),
        (329, 508, 76, 576),
        (512, 576, 75, 576),
        (579, 594, 137, 576),
        (677, 908, 105, 193),
        (955, 1054, 91, 194),
        (1026, 1119, 137, 442),
        (1028, 1117, 446, 575),
    ],
    "Sunrise": [
        (454, 519, 372, 702),
        (524, 580, 280, 835),
        (584, 694, 205, 837),
        (710, 842, 203, 840),
        (854, 914, 204, 840),
        (930, 1063, 204, 844),
        (1078, 1210, 244, 840),
        (1214, 1268, 282, 790),
    ],
    "Submarine": [
        (266, 298, 718, 758),
        (305, 372, 642, 817),
        (391, 525, 508, 896),
        (544, 630, 454, 930),
        (643, 714, 454, 964),
        (728, 820, 404, 996),
        (845, 891, 404, 1043),
        (922, 1132, 241, 1043),
        (1138, 1338, 241, 1042),
        (1342, 1444, 403, 1036),
        (1455, 1525, 404, 989),
        (1534, 1625, 454, 963),
        (1646, 1695, 508, 928),
        (1708, 1746, 508, 894),
        (1756, 1797, 642, 815),
    ],
}


def read(name):
    if name == "Submarine":
        return Image.open("proof.png").convert("RGB")
    return Image.open(
        Path(
            "photos",
            {"Piano": "piano.jpg", "Camera": "camera.jpg", "Sunrise": "detail.jpg"}[
                name
            ],
        )
    ).convert("RGB")


def darkness(im, name):
    rgb = np.array(im, dtype=float)
    # Normalize local ink and paper via green for black, coolest channel for coloured inks
    raw = rgb[:, :, 1] if name == "Piano" else rgb.min(axis=2)
    if name == "Submarine":
        raw = -rgb[:, :, 0]
    return raw


def measure(name, im, boxes, level=0.5, window=60, edge=0.12):
    raw = darkness(im, name)
    runs = []
    gaps = []
    dens = []
    rows = []
    overlay = im.copy()
    d = ImageDraw.Draw(overlay)
    for l, r, t, b in boxes:
        if b - t < 85:
            continue
        for x, z in zip(
            (xs := np.linspace(l, r, max(1, round((r - l) / window)) + 1).astype(int)),
            xs[1:],
        ):
            grid = raw[t:b, x:z]
            light = nd.maximum_filter1d(np.percentile(grid, 96, axis=1), 81)
            dark = nd.minimum_filter1d(np.percentile(grid, 4, axis=1), 81)
            norm = np.clip(
                (light[:, None] - grid) / np.maximum(1, (light - dark)[:, None]), 0, 1
            )
            mask = norm > level
            ink = mask.mean(1)
            filled = nd.binary_closing(ink > edge, structure=np.ones(3), border_value=1)
            blocks = [
                (a.start, a.stop)
                for a, in nd.find_objects(nd.label(filled)[0])
                if a.stop - a.start >= 10
            ]
            if not blocks:
                continue
            top = blocks[0][0]
            bot = blocks[-1][1]
            dens.append([mask[top:bot].sum(), mask[top:bot].size])
            d.rectangle((x, t + top, z - 1, t + bot - 1), outline="#ff327e", width=1)
            last = None
            for i, j in blocks:
                h = j - i
                d.line((x, t + i, z - 1, t + i), fill="#00efff")
                d.line((x, t + j - 1, z - 1, t + j - 1), fill="#00efff")
                row = [name, x, z, t + i, t + j, h, round(ink[i:j].mean(), 3)]
                if last:
                    prev, ph = last
                    gap = i - prev
                    gaps.append([2 * gap / (h + ph), z - x, gap, h, ph])
                    row += [gap, round(2 * gap / (h + ph), 4)]
                runs.append([h, z - x, mask[i:j].sum()])
                rows.append(row)
                last = j, h
    if __name__ == "__main__" and (level, window, edge) == (0.5, 60, 0.12):
        overlay.save(name + ".png")
    runs = np.array(runs)
    gaps = np.array(gaps)
    dens = np.array(dens).sum(0)
    q = np.percentile(np.repeat(runs[:, 0], runs[:, 1]), [10, 50, 90])
    u = np.percentile(np.repeat(gaps[:, 0], gaps[:, 1].astype(int)), [25, 50, 75])
    return (
        dict(
            density=100 * dens[0] / dens[1],
            face=100 * runs[:, 2].sum() / (runs[:, 0] * runs[:, 1]).sum(),
            p10=q[0],
            p50=q[1],
            p90=q[2],
            size=q[2] / q[0],
            g25=u[0] * 100,
            gap=u[1] * 100,
            g75=u[2] * 100,
            n=len(gaps),
        ),
        rows,
    )


if __name__ == "__main__":
    data = []
    stats = {}
    for name, boxes in areas.items():
        im = read(name)
        a, b = measure(name, im, boxes)
        stats[name] = a
        data.extend(b)
        print(name, {k: round(v, 2) for k, v in a.items()})
        for par in [
            (0.4,),
            (0.6,),
            (0.5, 45),
            (0.5, 80),
            (0.5, 60, 0.08),
            (0.5, 60, 0.18),
        ]:
            m, _ = measure(name, im, boxes, *par)
            print(*[round(m[k], 2) for k in ["density", "size", "gap"]], end=" | ")
        print()
    with open("bands.csv", "w") as f:
        writer = csv.writer(f)
        writer.writerow(
            "work x0 x1 y0 y1 height coverage gap_above gap_over_mean_height".split()
        )
        writer.writerows(data)
