# D2c-fix-r2v notes (fixer of D2c-r2v's 3 defects). Worktree $B/wt/D2c @ e3c2e81 (rev-parse checked).
## Done
- read _COMMON-R2 (A177 block), LEAD-RULINGS-A176, -A177, brief D2c.md whole, D2c-r2v-RETURN.md.
- worktree status: M pdf.py, M pptx.py, ?? tests/reports/test_onepager_progress_exports.py (1097 lines).
## In progress
- set up scratch base copy; re-run L14, L13, N3, L10 against the CURRENT test file.
- scratch base = cp -r of wt src tests pyproject.toml -> $S=$B/scratch/D2c-fix-r2v/base; import printed
  `.../scratch/D2c-fix-r2v/base/src/schedule_forensics/__init__.py`; test file `diff -q` same as the worktree's.
- RE-RUN of r2v's defects (probes/mut.py, my runner) against the CURRENT test file, uptime load 2.2-2.8:
  L14 `162 passed in 9.61s`, L13 `162 passed in 9.21s`, N3 `162 passed in 9.51s`, L10 `162 passed in 9.25s`,
  plus my twins N3p (pdf `px < x1 - 0.5`) `162 passed in 9.96s`, L10p (pptx legend part line=_WHITE) `162 passed in 9.69s`.
  => defects 1, 2, 3 all REAL (none refuted).
## Plan (QC-3)
- D1: legend test asserts pptx box prst == roundRect; PDF box path = roundRect path (4 `c`, no `re`, moveto x + r by hand).
- D3: PDF legend part: no `RG`, op ends ` f Q`; pptx part `<a:ln><a:noFill/>` (new "line" key in _deck_shapes).
- D2: a REAL layout witness (no hand Placed): one long bar 2020-01-01..2026-03-27 so a day is < 1 pt; Stop the day before
  Finish -> k = days - 1 -> progress_x within 0.5 pt of x1; added to SPAN_IDS as "LONG".
## Built (tests/reports/test_onepager_progress_exports.py ONLY; src untouched)
- `_outline(ln)` + `_deck_shapes` key "line" (None / "none" for a:noFill / stroke colour).
- D1+D3 in `test_the_legend_paints_progress_and_slack_with_their_own_glyphs`: pptx box prst roundRect, part custom with
  line "none"; PDF box verbs m l c l c l c l c h f, moveto (x + 0.83335, 540 - (cy - 2.5)) by hand (r = 5 x 0.16667),
  part's first line no ` RG `, `_after_state(part) == _after_state(box)` (same rounded path, `f` only).
- D2: fixture `_long()` "LONG" (2020-01-01 08:00 .. 2026-03-27 17:00, 99 %, Stop 3/26 17:00): days 2277, num 196678800,
  den 196765200, share x days 2276.0002 -> k 2276 -> 0.999561; layout x1 - progress_x = 0.36445 (printed). In SPAN_IDS
  (span + mark tests) and the PDF restroke test; mark test asserts start/finish/part literals and 0 < x1 - px < 0.5.
## Red/green
- HEAD src + new test (scratch/head): `155 failed, 12 passed in 8.72s` (5 LONG cases more than r2v's 150).
- mutants (probes/mut.py, mut-after.out): L14 `3 failed, 164 passed` legend[pptx-TL|CMP|SLK] (line 972 prst);
  L13 `3 failed` legend[pdf-*] (`... 10 5 re f Q`); N3 `1 failed` mark[pptx-LONG]; N3p `2 failed` mark[pdf-LONG] +
  restroke[LONG]; L10 `3 failed` legend[pdf-*] (`... h B Q`); L10p `3 failed` legend[pptx-*] (line 'FFFFFF').
- worktree: `167 passed in 8.76s`; tripwire `22 passed in 2.14s`; ruff "All checks passed!"; format "1851 files already
  formatted"; mypy src "no issues found in 195"; bandit exit 0. (uptime load 1.0-2.3)
