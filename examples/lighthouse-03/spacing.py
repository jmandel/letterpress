from xml.etree import ElementTree as ET
from math import cos, sin, radians
from functools import cache
from pathlib import Path
from fontTools.ttLib import TTFont
import numpy as np
import sys


@cache
def font(n):
    return TTFont(Path("fonts", n + "-Regular.ttf")).getGlyphSet()


from fontTools.pens.basePen import BasePen
from shapely.geometry import Polygon
from shapely.affinity import affine_transform
from shapely import STRtree
import re


class Outline(BasePen):
    def _moveTo(self, p):
        self.ps = [p]

    def _lineTo(self, p):
        self.ps.append(p)

    def _qCurveToOne(self, b, c):
        a = self.ps[-1]
        for t in np.linspace(0, 1, 17)[1:]:
            self.ps.append(
                tuple(
                    (1 - t) ** 2 * x + 2 * t * (1 - t) * y + t * t * z
                    for x, y, z in zip(a, b, c)
                )
            )

    def _curveToOne(self, b, c, d):
        a = self.ps[-1]
        for t in np.linspace(0, 1, 25)[1:]:
            self.ps.append(
                tuple(
                    (1 - t) ** 3 * x
                    + 3 * t * (1 - t) ** 2 * y
                    + 3 * t * t * (1 - t) * z
                    + t**3 * w
                    for x, y, z, w in zip(a, b, c, d)
                )
            )

    def _closePath(self):
        if len(self.ps) > 2:
            self.geometry = self.geometry.symmetric_difference(
                Polygon(self.ps).buffer(0)
            )


@cache
def outline(n, k):
    g = font(n)
    p = Outline(g)
    p.geometry = Polygon()
    g[k].draw(p)
    return p.geometry


sh = []
names = []
groups = []
root = ET.parse(sys.argv[1] if len(sys.argv) > 1 else "sub.svg").getroot()
for idx, group in enumerate(root[0]):
    for p in group:
        groups.append(idx)
        x, y, a, s, t = map(
            float, re.findall(r"[-+]?[0-9.]+(?:e[-+]?\d+)?", p.get("transform"))
        )
        c, b = cos(radians(a)), sin(radians(a))
        sh.append(
            affine_transform(
                outline(p.get("data-font"), p.get("data-key")),
                [s * c, -t * b, s * b, t * c, x, y],
            )
        )
        names.append(p.get("data-key"))
tree = STRtree(sh)
pairs = [
    (
        sh[i].distance(sh[j]),
        int(i),
        names[i],
        names[j],
        tuple(round(v) for v in sh[i].bounds[:2]),
    )
    for i, j in tree.query(sh, predicate="dwithin", distance=2.5).T
    if i < j
    and not (
        groups[i] == groups[j]
        and sh[i].intersects(sh[j])
        and root[0][groups[i]][0].get("data-font") == "Lobster"
    )
]
print(len(pairs), "close;", sum(1 for d, *_ in pairs if d == 0), "touch")
for row in sorted(pairs)[:20]:
    print(row)
