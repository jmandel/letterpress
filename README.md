# Letterpress

**All original letterpress artwork by [Carrie Niziolek (@carrien)](https://github.com/carrien).** Carrie composed *Piano Man*, *Morning Has Broken* and *Kodachrome* by hand in Illustrator for letterpress printing.

[Visit the gallery](https://joshuamandel.com/letterpress/) · [Read the skill](https://joshuamandel.com/letterpress/skills/letterpress/SKILL.html) · [Compare the four lighthouses](https://joshuamandel.com/letterpress/lighthouse-progression.html)

Inspired by Carrie’s prints, this project explores how a coding agent can compose readable pictures with real font outlines, uniform scaling, rotation and optical adjustments.

![Kodachrome by Carrie Niziolek, a hand-composed camera made of type](assets/camera.jpg)

## Install the skill

[Download the skill ZIP](https://joshuamandel.com/letterpress/letterpress.zip) and extract the letterpress folder into ~/.agents/skills/. Alternatively, from a clone of this repository, install a local link.

```sh
mkdir -p ~/.agents/skills
ln -s "$PWD/skills/letterpress" ~/.agents/skills/letterpress
```

The HTML handbook is self-contained. To read it as text or extract the workshop, run these commands from the repository root.

```sh
python skills/letterpress/scripts/read.py --list
python skills/letterpress/scripts/read.py
python skills/letterpress/scripts/read.py --extract workshop.zip --out ./downloads
```

## Try a setting

The [workshop](examples/workshop) includes the original print photographs, fonts and their licenses, a small typesetting example and the Yellow Submarine study. Use Python 3 and system Cairo.

```sh
cd examples/workshop
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python example.py
python spacing.py test.svg
```

See the handbook for the full composition workflow. The [distribution explorer](https://joshuamandel.com/letterpress/examples/workshop/distributions.html) and [inking explorer](https://joshuamandel.com/letterpress/examples/workshop/inking.html) open directly in a browser.

## Independent trials

Each agent set the first six stanzas of [Longfellow’s The Lighthouse](https://www.hwlongfellow.org/poems_poem.php?pid=116). The trials stay outside the skill so new agents can start without seeing earlier solutions. Each directory contains its own reproduction notes, font licenses, proof, vector master and source code.

[01 Words as light](examples/lighthouse) · [02 Ink on the block](examples/lighthouse-02) · [03 The extra letters](examples/lighthouse-03) · [04 The reading test](examples/lighthouse-04)

The generated proofs simulate ink on paper. Ink gain, blends and impression still require physical tests. Song texts and fonts remain subject to their respective rights.

## Publishing

GitHub Pages serves the repository root on main. The gallery and report are static HTML. When updating the installable skill, regenerate its archive from the root with `(cd skills && zip -qr -FS ../letterpress.zip letterpress -x '*/__pycache__/*')`.
