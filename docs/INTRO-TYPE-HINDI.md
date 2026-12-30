# Hindi introType regression and reproduction

## Scope

Fix one defect in effect 4 (introType): individual Unicode code points were
placed into separate flex elements, which detached Hindi combining marks and
conjuncts. The effect now uses grapheme clusters after NFC normalization and
schedules reveal times based on those clusters. English ASCII reveal timing
stays the same. Other effects, font sizing, captions, layouts, and validation
were not changed.

## Reproduce

From a regular clone of the assessment branch (not a shallow clone), run:

```sh
python3 reels.py kiem
python3 reels.py cai
python3 -m unittest discover -s tests
python3 tools/repro-intro-type-graphemes.py --case all
```

Use a recent Chromium with Indic grapheme segmentation and an installed
Devanagari-capable font (for example, Noto Sans Devanagari). The reproduction
script uses the renderer and browser installed by the kit. The example
titles are fictional and the footage is the bundled silent CC0 rice-cooker
clip. No external content is downloaded by the reproduction script.

The generated files are under `lam-viec/grapheme-evidence/` (not tracked).
For each case the script builds before and after compositions using the
original and fixed JavaScript, then seeks the actual GSAP timeline and both
video elements to exactly 1.900 seconds in Chromium. It saves an unedited
PNG and JSON showing the glyphs and source-video timestamps. Set
`--case original` or `--case coverage` to run only that case. Optionally
add `--render` to also export the compositions through Hyperframes.

If you need a browser other than the kit's chosen browser, set
`HYPERFRAMES_BROWSER_PATH`. If it requires specific launch flags,
`REELS_REPRO_CHROMIUM_ARGS` accepts a JSON array; the default is normal
file access. No browser security flags are changed by the helper.

## Expected evidence

- Original Hindi: स्वादिष्ट चावल / 250 ग्राम | Demo
- Original English: Delicious rice / 250 g | Demo
- Coverage Hindi: आनंद रसोई / पारंपरिक चावल ५०० g
- Coverage English: Anand Kitchen / Traditional rice 500 g

The second case exercises a fictional name, a longer Hindi word, Devanagari
numerals, and an English unit. Before the fix, vowel signs can appear on
dotted circles and glyph clusters are disconnected. After it, the words
are readable. The matched English screenshots should be identical.

The regression tests execute the actual preset with a minimal DOM/timeline
double; they cover Hindi conjuncts and vowel marks, Hindi names and mixed
units, nukta, Latin timing, normalization and joined emoji. Visual rendering
is separately verified by the reproduction helper.

AI assistance: ChatGPT helped diagnose and implement the change, test it,
and write the reproduction helper and instructions. The applicant is
responsible for reviewing the results.
