"""Read the handbook without loading binary assets into the agent's context."""

import argparse
import base64
from html.parser import HTMLParser
import json
from pathlib import Path
import re

base = Path(__file__).resolve().parents[1]
book = (base / "SKILL.html").read_text()
body, payload = book.split('<script id="archive" type="application/json">', 1)
assets = json.loads(payload.split("</script>", 1)[0])
chapters = dict(re.findall(r'<article id="([a-z-]+)">(.*?)</article>', body, re.S))


class Text(HTMLParser):
    def __init__(self):
        super().__init__()
        self.code = False

    def handle_data(self, s):
        print(s if self.code else re.sub(r"\s+", " ", s), end="")

    def handle_starttag(self, tag, attrs):
        if tag == "pre":
            self.code = True
        if tag == "img":
            print(
                "\n[Image",
                dict(attrs).get("data-asset"),
                "]",
                dict(attrs).get("alt", ""),
            )
        if tag in ("h2", "h3", "p", "li", "pre", "tr", "summary", "figcaption"):
            print()
        if tag in ("th", "td"):
            print(" | ", end="")

    def handle_endtag(self, tag):
        if tag == "pre":
            self.code = False
        if tag in ("p", "li", "h2", "h3", "pre", "summary", "figcaption"):
            print()


ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument("chapter", nargs="?", choices=list(chapters))
ap.add_argument("--list", action="store_true")
ap.add_argument("--extract", nargs="+", choices=assets)
ap.add_argument("--out", type=Path)
a = ap.parse_args()
if a.list:
    print("Chapters", *chapters)
    print("Assets", *assets, sep="\n")
elif a.extract:
    if not a.out:
        ap.error("Choose an output directory with --out")
    a.out.mkdir(exist_ok=True, parents=True)
    for key in a.extract:
        p = a.out / Path(key).name
        data = base64.b64decode(assets[key][1], validate=True)
        if not p.exists():
            p.write_bytes(data)
        elif p.read_bytes() != data:
            raise SystemExit(f"File already exists with different content {p}")
        print(p)
else:
    t = Text()
    for name, s in chapters.items():
        if not a.chapter or a.chapter == name:
            print("\n#", name)
            t.feed(s)
