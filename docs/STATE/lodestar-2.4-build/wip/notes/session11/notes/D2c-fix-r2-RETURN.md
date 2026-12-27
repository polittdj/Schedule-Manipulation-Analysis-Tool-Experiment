# D2c-fix-r2 RETURN — FIXED (test-only; src untouched). $B/wt/D2c @ e3c2e81

RE-RUN FIRST: X11 `154 passed in 9.40s`, X5 `154 passed in 8.98s` — both survived, as v2-r1 said.

BUILT (in tests/reports/test_onepager_progress_exports.py only):
- `test_the_slack_legend_glyph_sits_in_its_cell_at_the_legend_size[pptx|pdf][SLK|TL-hand]`. It asserts legend_pt == 6.5. Deck: `sz` ["650"], `algn` ctr, box (e.x, e.y-6, e.x+10, e.y+1). PDF (full-match of the block): `100 Tz`, `6.5 Tf`, Tm x = e.x + 0.48575 and y = 540 - e.y + 0.16, both worked by hand. Typed AFM D 722 + S 667: DS = 9.0285 pt, no squeeze; baseline cy + 2.34. SLK prints 108.486 / 19.16. TL-hand re-kinds TL's `today` entry, since no Timeline layout lists slack (sole producer onepager_compare.py:1842).
- X4 re-examined. The SHIPPED slide cannot put both runs on one label, because of `LABEL_VARIANCE = False` and `_label_for`'s `return label, delta if LABEL_VARIANCE else "", badge`, together with `slack="" if risky else slack_run(r, doc)`. But the flag is one constant, and the suite already flips it (test_onepager_compare.py:414, test_onepager_links.py:1264). With the flag ON, row 4 carries both. New `test_a_label_with_a_delta_and_a_slack_run_paints_the_delta_first[pptx|pdf][VAR|VARNEG]`: hand deltas `+3 cal d` (3/6 to 3/9) and `−2 cal d` (3/6 to 3/4), then `DS 0.00 d (target)`. Checked per character: delta in B3261E / 1E7B34, slack in 5B6675, all bold.

RED/GREEN: HEAD src `8 failed, 154 deselected`; build `162 passed in 8.97s`.
MUTANTS (scratch/D2c-fix-r2/m), each red by name, all others passing: X11 and X5 red glyph[pdf-SLK|pdf-TL-hand]. X4 red delta_first[pptx-VAR|VARNEG]. Mine: X4p (the PDF twin) red delta_first[pdf-*]; Y1 (Timeline deck at 5.0 pt) red glyph[pptx-TL-hand]; Y2 (Compare deck) red glyph[pptx-SLK].
GATE: ruff and format clean; mypy "no issues in 195"; bandit 0. Tripwire `22 passed`. No pin moved. No REBUILD needed for this change, since only a test changed (the D2c src still needs it).
UNVERIFIED: none new. The by-hand glyph numbers are NUMBERS for stage E.
