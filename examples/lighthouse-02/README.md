# The Lighthouse

A typographic setting of the first six stanzas of [Henry Wadsworth Longfellow’s “The Lighthouse”](https://www.hwlongfellow.org/poems_poem.php?pid=116). The supplied excerpt.txt contains 24 lines, from “The rocky ledge” through “welcomes and farewells.” All 179 words match the opening of the preserved poem.txt in order. The setting changes case and line breaks.

Begin at the finial and read the roof downward. Read across the lantern from “A pillar” to “day.” Both beams widen away from the lantern. The two tall I’s frame a Righteous O ringed with twelve em dashes. A bullet and a third I cap the roof. Follow the taper down through the two red bands, then read each wave from left to right.

## Files

- proof.png shows the intended ink colors on simulated warm paper at 3600 × 5052 pixels.
- color.svg has outlined paths on transparent stock. The RGB fills suggest vermilion (#C53E28) and deep blue (#11384D).
- lighthouse.svg is the positive, right-reading black master. Both vectors measure 16 × 22.453 inches.
- compose.py holds the phrase breaks, tracking, optical punctuation adjustments, nested stacks, wave curves and color assignments. The four static font files and license texts are in fonts/. The typesetting and audit helpers come from the letterpress workshop.

## Rebuild

Use Python 3.14 and system Cairo. Run in this directory.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python compose.py > verification.txt
python spacing.py lighthouse.svg >> verification.txt
```

The build verifies original font paths, glyph order, uniform scaling and the case-insensitive excerpt in both vectors. The separate spacing scan lists the closest pairs within a 2.5-unit search radius and excludes intentional joins within Lobster runs. The final scan found no unintended contact. CairoSVG and Inkscape were used to compare renders.

## Proofing notes

An early group of concentric rings looked like a target. The open O with separate rays leaves a bright core. Smaller commas let neighboring capitals align more closely, especially beside “SHAPE” and “WAVE.” Giving the four wave lines a common wavelength removed crossings at the ends. Extra tracking opened the W and E in “SWELLS.”

These files are digital proofs. Choose spot inks and prepare separations with the printer. Check registration, ink gain, fine counters and the tight pairs in “WRATH” and “SWELLS” on the intended stock before printing an edition.
