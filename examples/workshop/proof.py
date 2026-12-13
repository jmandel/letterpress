from pathlib import Path
from xml.etree import ElementTree as ET
import re, cairosvg, numpy as np
from PIL import Image

ET.register_namespace("", "http://www.w3.org/2000/svg")


def move(i):
    if i < 25 or 73 <= i <= 78:
        return -2
    if i < 34 or 79 <= i <= 82:
        return 1
    if i < 45:
        return 2
    if i < 73:
        return 2
    return 0


def out():
    for source, dest in [("sub", "open"), ("plate", "open-black")]:
        root = ET.parse("" + source + ".svg")
        for i, g in enumerate(root.getroot()[0]):
            for p in g:
                tr = p.get("transform")
                x, y = re.search(r"translate\(([^ ]+) ([^)]+)\)", tr).groups()
                p.set("transform", tr.replace(f"{x} {y}", f"{x} {float(y)+move(i)}", 1))
        root.write(dest + ".svg")
        if source == "sub":
            cairosvg.svg2png(
                url=dest + ".svg",
                write_to="open.png",
                output_width=1920,
                output_height=1248,
                background_color="#102f46",
            )
        else:
            cairosvg.svg2pdf(url=dest + ".svg", write_to=dest + ".pdf")


if __name__ == "__main__":
    out()
