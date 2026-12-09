# PjCI-r60 notes (resume here)
W = wt/PjCI @33deb580, only tests/web/test_onepager_deck_browser.py editable. Scratch: scratch/PjCI-r60/.
## QC-3 — load-bearing assumptions of R-60 (as a TEST change), written BEFORE any edit
A1. "Texts whose glyphs the slide's face covers" can be decided from the text's code points (U+2E80-9FFF, F900-FAFF, FF00-FFEF = not covered).
    REFUTE by: printing, per param/side, every exempted text + every NON-exempt text carrying any non-ASCII code point and whether it is held. Any held, non-exempt text drawn by fallback (arrow, check, bullet) => STOP.
A2. The latin params (compare-latin-k1/k3, timeline-latin-k1) and the print-test params exempt NOTHING (so M1 stays red on them). REFUTE: print exemption counts.
A3. On full-width params the exempted texts are ONLY texts carrying a full-width name. REFUTE: print them.
A4. Exemption by content is the same on both sides (sheet/screen text i has the same content) so the shared `cells` logic needs only one rule. REFUTE: compare content lists.
A5. CI's failing shape (sheet [[930,879.3],[None,869.1],[None,936.9],[930,1320.5],...]) is RED on the unchanged check by "held inside its cell" and GREEN after, where the CI texts 0 and 3 are the full-width-bearing ones (title / ?) — derive from the k1 run which texts those are.
A6. M1 stays red by name on all 10 ids, both font sets, both call sites (via covered texts on full-width ids).
A7. M2 is equivalent where nothing is held (re-prove).
A8. Consumers of _FIT_JS/_HELD/_SHEETS.held in the file: (filled in below).
170:_FIT_JS = """(t) => { const cell = t.getAttribute('textLength');
235:}""".replace("__FIT__", _FIT_JS)
246:def _held_to_its_cell(texts: list[list[Any]], cells: list[float | None], at: object) -> None:
247:    """One slide's texts judged by THEIR OWN lengths (:data:`_FIT_JS`'s ``[cell, length]``): a
263:def _held_alike(sheet: list[list[Any]], screen: list[list[Any]], at: object) -> None:
281:    _held_to_its_cell(sheet, cells, (at, "sheet"))
282:    _held_to_its_cell(screen, cells, (at, "screen"))
1540:        held = page.evaluate(_HELD, p)
1583:    _held_alike(sheets[0]["held"], held, 0)
1719:        held = page.evaluate(_HELD, p)
1744:                _held_alike(sheet["held"], held, (shape, at))
## (a) RESULTS (probe scratch/PjCI-r60/probe_a.py, summaries summ*.py; both font sets; json in default/ and ci3/)
- Exempt (code points U+2E80-9FFF/F900-FAFF/FF00-FFEF): NOTHING in the 3 latin name-cap params and 5 print-test params, under both fonts.
- compare-full-width-k1/k3: exactly texts 0-3 (測x12.., 験x12.., 'Prior 測測測測測測', 験x12..) on every shape, both sides, both fonts. Text 3 is the held one (cell 930, natural 1265/1312 k1, 1226/1275 k3). Text 0 is the CI-failing title (CI cell 930 vs 879.3; here unheld 927.4 default).
- Non-ASCII non-exempt texts (arrows U+2192, middle dot B7, en dash 2013, quotes 201c/d): 368 rows scanned, ZERO held on either font set => no arrow/bullet fallback hold; no STOP.
- A4 (latin ones + print): held counts are 0 on every latin/print param (n/held in summaries) - see below.
## EDIT DONE in W (tests/web/test_onepager_deck_browser.py only): _FIT_JS returns [cell, natural, content]; new _UNCOVERED/_covered; _held_to_its_cell unpacks 3 and `continue`s the two held sub-checks for uncovered content; docstrings. _held_alike's logic untouched (docstring + R-60 sentence). Consumers of _FIT_JS: _SHEETS.held and _HELD only; their readers: _held_alike (2 call sites 1583 print test, 1744 name-cap). No other reader of ["held"].
- A5 PROVEN (scratch synth.py): CI shape OLD red "held inside its cell" (879.3, 930), NEW green; controls red by name (latin held-inside, latin unheld-past, length 0 on a full-width text, two cells, count). Hangul U+AC00 not in ruled ranges (note).
- Mutants: scratch/PjCI-r60/src_M1 (squeeze `if (true)`), src_M2 (`if (false)`) in onepager.js + onepager_compare.js.
- M1 red 10/10 by name 'held inside its cell' under default and ci3 (full-width ids via covered text idx 11); M2 red only compare-full-width-k1/k3 via _on_paper (both fonts), 8 others pass = equivalent (A probe: held=0 everywhere on those params pristine). Full-file runs: full_default.log / full_ci3.log.
