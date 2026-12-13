# The Lighthouse

Henry Wadsworth Longfellow, [The Lighthouse](https://www.hwlongfellow.org/poems_poem.php?pid=116), stanzas 1–6, from “The rocky ledge” through “silent welcomes and farewells.” The supplied excerpt.txt is the complete 179-word setting. The full poem remains in poem.txt. Capitalization and line breaks change in the setting.

Read down the roof, across the beam from left to right, down the tower and out across the four waves. The O of POINT is the lens. An asterisk lights it, a pair of slab I’s supports the roof and a turned exclamation mark forms the finial. The first trial placed POINT over THE inside the lantern. Enlarging the O gave the light a center and reunited THE with LIGHTHOUSE. I scaled back heavy commas to open the seams below TIDES and BRIGHT, and opened the tracking in WRATH and TWILIGHT.

## Printing

Use master.svg for the positive right-reading black image. It has no paper rectangle. Assume a 12 × 24 inch sheet of warm ivory uncoated stock. Relief spans approximately 10.87 × 22.32 inches. Keep the finial at the top when mirroring left to right for a relief plate. Confirm orientation with the plate maker.

For proof.png, use one split roll and one impression. Roll horizontally left to right as viewed on the print, with the roller axis vertical and roughly 24 inches of usable face including alignment room. Rotate the form if needed. Measure down from the sheet top.

| Inches | Intended roller load |
| --- | --- |
| 0–1.6 | Violet |
| 2.2 | Vermilion |
| 3.0–3.5 | Amber centered through POINT and its beams |
| 4.1 | Vermilion |
| 5.4 | Violet |
| 11.3–16 | Midnight blue |
| 21.7–24 | Deep teal |

Blend through intervening distances. Test compatible inks and their mixtures on the intended stock. Keep the lanes aligned and compare the first stable pull with later sheets. The digital proof simulates color only. The same mask from the master generates all three previews. In spread.png the amber moves 0.4 inch down and the lower transition broadens, warming the gallery while keeping the beams bright. If the roller lacks width or the blend drifts too far, use a single midnight blue as in single.png.

## Rebuild

Run in this directory with Python 3 and system Cairo installed.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python compose.py
python spacing.py master.svg
```

The composition uses the bundled static cuts of Righteous, Bevan and Anton. Licenses accompany the fonts. Change the phrase settings in compose.py when changing the manuscript. The last stanza reads directly from excerpt.txt. The outline and word audit runs during composition.

checks.txt records manuscript hashes and the digital tests. All 846 glyphs including four ornaments passed the original-outline and uniform-scale checks. Inkscape independently rendered the black master. The sampled contour check found 39 pairs within 2.5 units and no contacts. Its closest pair, R–A in WRATH, has approximately 0.24 mm of white at intended size. Check it, the T–W of TWILIGHT, the smallest counters in NIGHT and the beam punctuation on a physical pull. Press gain and ink strength remain untested.
