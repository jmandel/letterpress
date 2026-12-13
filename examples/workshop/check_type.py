"""Audit a single-layer, outlined SVG from the letterpress workflow."""

from pathlib import Path
import argparse
from difflib import unified_diff
import re
import math
from xml.etree import ElementTree as ET
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def audit(svg, fonts, manuscript, omit=()):
    root = ET.parse(svg).getroot()
    require(
        len(root) == 1 and "transform" not in root.attrib, "Expected a single layer"
    )
    layer = root[0]
    require(
        re.fullmatch(
            r"translate\([-.0-9 ]+\)", layer.get("transform", "translate(0 0)")
        ),
        "Layer must only translate",
    )
    font_cache = {}
    words = []
    count = 0
    warnings = []
    for index, group in enumerate(layer, 1):
        text = group.get("aria-label")
        require(
            text and len(group) and "transform" not in group.attrib,
            "Expected labeled run",
        )
        name = group[0].get("data-font")
        if name not in font_cache:
            file = Path(fonts, name + "-Regular.ttf")
            font_cache[name] = TTFont(file).getGlyphSet(), hb.Font(
                hb.Face(file.read_bytes())
            )
        glyphs, face = font_cache[name]
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(face, buf)
        expected = []
        for info in buf.glyph_infos:
            require(info.codepoint, "Missing glyph in " + text)
            key = glyphs.font.getGlyphName(info.codepoint)
            box = BoundsPen(glyphs)
            glyphs[key].draw(box)
            if box.bounds:
                expected.append(key)
        require(
            expected == [p.get("data-key") for p in group],
            "Glyph sequence differs in " + text,
        )
        for el in group:
            key = el.get("data-key")
            pen = SVGPathPen(glyphs)
            glyphs[key].draw(pen)
            require(
                el.get("data-font") == name and pen.getCommands() == el.get("d"),
                "Outline mismatch in " + text,
            )
            m = re.fullmatch(
                r"translate\(([^ ]+) ([^)]+)\) rotate\(([^)]+)\) scale\(([^ ]+) ([^)]+)\)",
                el.get("transform", ""),
            )
            require(m, "Unexpected transform in " + text)
            x, y, a, s, t = map(float, m.groups())
            require(
                all(map(math.isfinite, (x, y, a, s, t))) and s > 0 and s == -t,
                "Nonuniform scale in " + text,
            )
            count += 1
        if group.get("data-role") != "ornament":
            words.extend(text.upper().split())
        elif any(ch.isalpha() for ch in text):
            warnings.append((index, text, name))
    lines = Path(manuscript).read_text().upper().splitlines()
    require(all(0 < i <= len(lines) for i in omit), "Omission outside manuscript")
    target = " ".join(s for i, s in enumerate(lines, 1) if i not in omit).split()
    require(
        words == target,
        "\n".join(
            unified_diff(
                target, words, fromfile="manuscript", tofile="SVG", lineterm=""
            )
        ),
    )
    if warnings:
        print("Visual review needed for alphabetic ornaments excluded from the word count.")
        for index, label, face in warnings:
            print(f"  Run {index}  {label!r}  ({face})")
        print("Remove or replace any mark a reader could take for an extra letter.")
    print(
        svg,
        count,
        "original glyphs,",
        len(words),
        "words in source order. Omitted lines",
        sorted(omit),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("svg")
    p.add_argument("manuscript")
    p.add_argument("--fonts", default="fonts")
    p.add_argument("--omit", nargs="*", type=int, default=[])
    args = p.parse_args()
    audit(args.svg, args.fonts, args.manuscript, args.omit)
