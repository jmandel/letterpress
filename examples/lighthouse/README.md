# The Lighthouse

An excerpt from [Henry Wadsworth Longfellow’s poem](https://www.hwlongfellow.org/poems_poem.php?pid=116). The setting uses stanzas 1–6, ending with “They wave their silent welcomes and farewells.” The supplied complete poem remains in poem.txt and the selected 179 words are in excerpt.txt.

Begin at the finial and read down through LIGHTHOUSE. Read the orange beams left to right across the sun, then descend the tower. Read each short stack from top to bottom before the larger word to its right. The final quatrain follows four waves.

## Artwork

- proof.png shows the two colors on simulated cream paper at 3200 × 4800 pixels.
- color.svg contains navy and vermilion paths on a transparent page. These RGB colors show the intended print appearance.
- lighthouse.svg is the right-reading, positive black master. Both outlined SVGs measure 16 × 24 inches.

The inverted exclamation point, four capital I posts and a sun are the six ornaments. The beams taper by scaling successive letters uniformly. Connected Lobster words remain on straight baselines. Smaller Bevan commas and a slight lift after SHAPE and SANDS leave room for the following row. The vertical spacing of the waves follows capital heights.

## Rebuild

Run these commands here with Python 3 and system Cairo available.

    python -m venv .venv
    . .venv/bin/activate
    python -m pip install -r requirements.txt
    python compose.py > verification.txt
    python spacing.py lighthouse.svg >> verification.txt

Edit the phrases in compose.py along with the corresponding text in excerpt.txt to change the setting. The final stanza is read directly from excerpt.txt. The exact static fonts and their licenses are in fonts/. The letterpress workshop supplied the typesetting and verification helpers.

Both SVGs passed the case-insensitive text and outline audit. The spacing check sampled the black master, which shares geometry with the color art. It excludes intended joins within Lobster runs. Inkscape provided an independent rendering check against CairoSVG. Before making plates, test ink gain and the smallest spaces on the intended paper and agree on inks and separations with the printer.
