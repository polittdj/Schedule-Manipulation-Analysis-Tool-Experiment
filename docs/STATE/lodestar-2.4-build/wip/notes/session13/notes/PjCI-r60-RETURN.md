# PjCI-r60 RETURN - FIXED (test only; one file; no git writes)
W = wt/PjCI @33deb580 (import proven: schedule_forensics.__file__ = W/src). Only tests/web/test_onepager_deck_browser.py changed (+44/-14, uncommitted).
## Diff summary
- _FIT_JS now returns [cell, natural, textContent]; every consumer updated: _SHEETS' held and _HELD (via the string), read only by _held_alike (call sites: print test, name-cap test) -> _held_to_its_cell. No other reader of ["held"].
- New _UNCOVERED (U+2E80-9FFF, F900-FAFF, FF00-FFEF) + _covered(content). _held_to_its_cell: "length > 0" for EVERY text; the two held sub-checks ("held inside its cell", "unheld past its cell") only for covered texts. _held_alike logic UNTOUCHED (count, equality "held to two cells", for every text); docstrings say why, citing R-60. No assert deleted.
## QC-3 (a) - refutation by run (scratch/PjCI-r60/probe_a.py; both font sets; 10 ids, every shape, both sides)
- Exempt: NOTHING on the 3 latin name-cap ids and the 5 print-test ids. On compare-full-width-k1/k3: exactly texts 0-3 (測x12.., 験x12.., 'Prior 測測測測測測', 験x12..) on every shape, screen and sheet. Text 3 is the only held text there (cell 930; length 1265/1312 k1, 1226/1275 k3).
- Other non-ASCII texts (arrow U+2192, middle dot B7, en dash, quotes): 368 rows scanned, none held, none exempt. No fallback-drawn non-full-width text is held -> no STOP.
- Pristine latin/print ids hold 0 texts of 35..224 on both font sets (so M1 is what gives those checks teeth).
## (b) CI shape (scratch synth.py; text 0-3 = the four full-width texts): OLD _held_alike RED "held inside its cell" (879.3155, 930); NEW GREEN. Controls RED by name on the new check: latin text held inside its cell; latin unheld past its cell; length 0 on a full-width text ("not laid out"); two cells; count mismatch.
## Mutants (scratch copies of src: src_M1 squeeze `if (true)`, src_M2 `if (false)`, onepager.js + onepager_compare.js)
- M1: red 10/10 BY NAME "held inside its cell", both font sets, both call sites (5 print + 5 name-cap). Full-width ids die on covered text 11 (27.6/86 and 17.2/86 default; 32.6/86 and 20.4/86 ci3); latin ids at text 0 (887.2/930 etc.).
- M2: red only compare-full-width-k1/k3 (via _on_paper "texts run off the slide"), both font sets; the other 8 pass = EQUIVALENT (probe: 0 held on pristine, so M2's DOM == pristine's). Same as R-59.
## Gates
- Whole file: default fonts 58 passed (2m46s); CI fonts (fonts-ci3.conf) 58 passed (2m32s). After the last comment-only reflow the 10 call-site tests were re-run (10 passed). ruff check . clean; ruff format --check . 2154 files formatted. (mypy on the file not run: this machine's mypy trips on numpy under 3.13; CI's gate is `mypy src/`, not tests.)
## Notes for the lead
- UNVERIFIED: CI itself (Chrome 159 + runner fonts). The CI shape is covered by the synthetic probe only.
- Hangul (U+AC00-D7AF) is outside R-60's ranges; no test text uses it. Widen _UNCOVERED if a Korean name case is added.
- The cosmetic textLength stretch of a fallback-glyph title is RECORDED for stage F (R-60 (2)); UNVERIFIED on Edge/Windows. lead_ruling_needed: none.
