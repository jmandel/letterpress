"""A two-level phrase. Run from a fresh project directory containing fonts/."""

from pathlib import Path
from typeset import art, word, chain, stack, save
from check_type import audit

art.clear()
small = stack(word("OUT", "Bevan"), word("TO", "Anton"), g=0.06)
ratio, draw = chain(small, word("SEA", "Bevan"), g=0.10)
draw(430, 130, 770 / ratio)
save("test.svg", 860, 260)
Path("phrase.txt").write_text("OUT TO SEA\n")
audit("test.svg", "fonts", "phrase.txt")
