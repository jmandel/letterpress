# The Lighthouse • Henry Wadsworth Longfellow

This setting uses the first six stanzas, 24 lines and 179 words, of [The Lighthouse](https://www.hwlongfellow.org/poems_poem.php?pid=116). The supplied full poem remains intact in `poem.txt`. Its opening matches `excerpt.txt`, the manuscript for this print. The lettering changes case and line breaks while retaining punctuation and reading order.

Read down from the finial. The opening ledge spreads into the eaves. The script “The” shines between the uprights, with LIGHTHOUSE carrying the gallery underneath. Read each smaller stack together, especially “forth / the sudden” and “radiance / of its.” The last four lines roll in parallel as the ships bow.

## One impression

Use `master.svg`, a right-reading positive black block, 16 × 27 inches. Confirm reversal for the plate with the printer. The 3200 × 5400 pixel `proof.png` uses the same block as its coverage mask and simulates warm ivory stock. Start with a solid midnight blue pull.

For the color trial, roll horizontally as seen in the proof with a vertical roller axis. Allow about 26 inches of usable face for 24.4 inches of relief plus alignment space. Hand-blend compatible inks on the slab. From the top down, load plum, vermilion, amber, vermilion, deep purple, midnight blue and teal. Center amber 4.62 inches down the page, with a half-inch core blending toward reds at 3.6 and 6 inches. Let purple take over around 9 inches, blue at 20 inches and teal by 24 inches. Compare draws of the mixtures on stock. In a digital trial, widening the top blend by 22% and lowering it 0.45 inches warmed the gallery but kept the beacon distinct. If the roller is too short or the bands mix away, stay with midnight blue.

## Rebuild

With Python and the system Cairo library available, run from this folder.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python compose.py
python spacing.py master.svg
```

Edit the rows in `compose.py` together with any manuscript change. The wave lines come directly from the excerpt. The static Anton, Bevan, Lobster and Righteous regular fonts and licenses are in `fonts/`. The letterpress workshop supplied the typesetting and verification helpers.

The opening study crowded the gallery with steeper rays and made “speechless” too small. Shallower rays, a full line for “A speechless wrath,” and substituting the article for a separate lens resolved these issues. The final black SVG was also checked in librsvg. Rebuilding reproduced both files byte for byte.

See `checks.txt` for the outline and spacing results. The 873 glyphs include the finial, uprights and em dash rays. The closest flagged gap outside intentional script joins is about 0.32 mm at this size. Check the small slab serifs in EVEN, the condensed capitals and the Lobster joins on press. This is a digital color intention. Ink gain, blend stability and impression remain untested.
