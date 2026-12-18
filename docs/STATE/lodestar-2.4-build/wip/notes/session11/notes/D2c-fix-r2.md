# D2c-fix-r2 notes (fixer for D2c-v2-r1's defect 1; X4 re-exam)
- started. wt/D2c HEAD e3c2e81 (rev-parse printed), status: M pdf.py, M pptx.py, ?? test_onepager_progress_exports.py.
- v2-r1 base (scratch/D2c-v2-r1/base) == wt/D2c for pdf.py, pptx.py, the test file (cmp: same x3).
- X11 = pdf.py:1038 `x,` -> `x + 40,`; X5 = pdf.py:1043 `pt,` -> `5.0,`; X4 = pptx.py:1976 runs.append -> runs.insert(0,...).
- RE-RUN: X11 '154 passed in 9.40s'; X5 '154 passed in 8.98s' (both SURVIVE, as v2-r1 said).
- PROBE probes/glyph.py on the build (import wt/D2c): afm bold D 722 S 667. SLK legend_pt 6.5 e.x 108.0 e.y 521.0:
  PDF `BT 100 Tz 1 0 0 1 108.486 19.16 Tm 0.357 0.4 0.459 rg /F2 6.5 Tf (DS) Tj ET`; deck `sz="650"`, off y 6540500 (=515 pt = e.y-6).
  TL + a HAND slack legend entry (the today entry re-kinded; the Timeline layout never lists slack: the only producer is
  onepager_compare.py:1842 `("slack", slack_legend(...))`): e.x 457.04 e.y 510.0 -> `457.526 30.16 Tm`, `6.5 Tf`, sz 650.
  BY HAND: w = (722+667)/1000*6.5 = 9.0285 < 10 (no Tz); Tm x = e.x + (10-9.0285)/2 = e.x + 0.48575 (108.48575 -> _n 108.486);
  baseline = (cy-3.5) + 3.5 - 7.8/2 + 3.9 + 6.5*0.36 = cy + 2.34, cy = e.y-2.5 -> PDF y = 540 - e.y + 0.16 (19.16 / 30.16). Agrees.
- X4 RE-EXAM (probes/both.py): SHIPPED product cannot put both on one label:
  onepager_compare.py `LABEL_VARIANCE = False` (flag F1, ADR-0545) + `_label_for` `return label, delta if LABEL_VARIANCE else "", badge`
  (a non-risk row's delta is blank) + PlacedCompare `slack="" if risky else slack_run(r, doc)` (a risk row, whose impact rides in
  delta/impact, has no slack). BUT the flag is ONE constant the suite flips (test_onepager_compare.py:414
  `monkeypatch.setattr(oc, "LABEL_VARIANCE", True)`; test_onepager_links.py:1264 builds "with the flag ON" because "the run is still
  a path of the painter"). With it on: SLK row 4 `('4','slipped','+3 cal d','DS 0.00 d (target)')`, NEG row 4
  `('4','pulled in','−2 cal d','DS 0.00 d (target)')`. -> add VAR / VARNEG cases (flag on) to the slack-run test: pins the order.
- BUILT (test file only, wt/D2c/tests/reports/test_onepager_progress_exports.py; src untouched):
  * `test_the_slack_legend_glyph_sits_in_its_cell_at_the_legend_size[pptx|pdf][SLK|TL-hand]` (+ `DS_AFM`, `_tl_slack()` hand entry):
    lay.legend_pt == 6.5; deck sz ["650"], algn ["ctr"], box (e.x, e.y-6, e.x+10, e.y+1); PDF fullmatch of the block:
    `100 Tz`, `6.5 Tf`, Tm x = e.x + 0.48575 (abs 6e-4), y = 540 - e.y + 0.16.
  * `test_a_label_with_a_delta_and_a_slack_run_paints_the_delta_first[pptx|pdf][VAR|VARNEG]` (LABEL_VARIANCE monkeypatched True,
    as test_onepager_compare/links do): row 4 only carries both; line ends " <delta> DS 0.00 d (target)"; per character the
    delta in B3261E / 1E7B34 bold, the slack run in 5B6675 bold.
- RED on HEAD src (scratch/D2c-fix-r2/head): `8 failed, 154 deselected in 1.14s` (all 8 new ids).
- GREEN on wt: `162 passed in 8.97s` (154 + 8).
- MUTANTS (scratch/D2c-fix-r2/m, mut.py, out mutants.out): X11 -> 2 failed glyph[pdf-SLK|pdf-TL-hand]; X5 -> same 2;
  X4 (pptx) -> 2 failed delta_first[pptx-VAR|pptx-VARNEG]; X4p (pdf twin, own) -> delta_first[pdf-VAR|pdf-VARNEG];
  Y1 (own: Timeline deck glyph lp->5.0) -> glyph[pptx-TL-hand]; Y2 (own: Compare deck glyph lp->5.0) -> glyph[pptx-SLK].
  Each "160/161 passed" otherwise.
- ruff check / format --check on the file: clean.
- GATE (wt): ruff check . "All checks passed!"; ruff format --check . "1851 files already formatted"; mypy src/ "Success: no issues
  found in 195 source files"; bandit exit 0. Tripwire test_record_2_2 "22 passed in 2.66s". src untouched by me (pdf/pptx = v2-r1 base).
- No timing claim made (no uptime pair needed beyond the first print).
- DONE: RETURN written.
