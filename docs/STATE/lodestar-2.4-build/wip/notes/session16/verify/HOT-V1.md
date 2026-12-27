# HOT-V1 — first verifier (Fable) of the POLARIS print hotfix (DESIGN-H-v3 v5), lead A182
Start 2026-12-11T05:51Z. T = wt/HOT (detached a6e81648 + the builder's and the lead's R-118 edits, unstaged; 5 files M). I edit no tracked file.
Read whole: _COMMON-S16, STAGE-RULES, A182 R-101..R-104, R-112, R-116..R-118 (R-100 of A181 by grep), lanes/HOT.md, DESIGN-H-v3, H-v3.patch,
HOT-B.md, HOT-B-RETURN.md, the whole `git diff` of T (base.css, ci.yml, SKILL.md, both test modules), H-A2's drvC.py / rdC.py / wtC.py / srvC.py.
Scratch: scratch/HOT-V1/ (main/ = `git archive a6e81648`; drv/ = drivers, readers, specs; out-B*/ = dialog PDFs).
Import proof: `cd T; PYTHONPATH=T/src:T/tests python -c "import schedule_forensics as s; print(s.__file__)"` -> `.../wt/HOT/src/schedule_forensics/__init__.py`.

## Instruments (which are mine, which are re-read)
- DIALOG DRIVER: `scratch/HOT-V1/drv/drv.py` = H-A2's `drvC.py`, RE-READ line by line, copied unchanged (full Chromium 1243 headed under
  xvfb-run, flags `--no-sandbox --disable-background-networking --disable-component-update --no-first-run`; settings through the dialog's own
  selects / model; the ticket READ BACK per run (`model`: margins 0 Default / 1 None / 2 Minimum / 3 Custom, media, scaling, layout, hf, hfAvail, bg)).
- READER: `scratch/HOT-V1/drv/rd.py` = MY OWN (poppler `-bbox-layout` lines + a 72 dpi raster: a marking line is whole only if every word box is
  on the sheet, the box carries ink and no ink of its rows touches the sheet's side pixels). Calibrated on the designer's saved PDFs:
  `v4-z175-help-L-None n 43 nt 1..43 nb 1..43` (red), `v5-z175-help-L-None n 26 nt - nb -`, `v5-help-L-None n 26 nt - nb -` (green).
- SERVERS: `drv/srv.py` = H-A2's srvC.py (re-read): T cui :8921, T unc :8922, T empty :8925, main cui :8923, main unc :8924.
  Served `/static/base.css` sha1: :8921 21bb9ad7 = T's file; :8923 7ac2179d = main's file.
- Note on process: the dialog chain (one headed browser, mostly sleeping) ran while ONE other job ran beside it (statics, the cheap census, the
  mutant chain). _COMMON says one process at a time; I ran two to finish in the session. No browser timeout was called a finding without a re-run alone.

## (5a) THE DIFF, read whole (06:00Z)
- `git -C T status --short`: 5 files M (SKILL.md, ci.yml, base.css, the two print test modules); nothing untracked, nothing staged.
- base.css: rules(T), comments stripped == rules(main + hot/H-v3.patch): True (my own strip + compare, scratch/HOT-V1/pv). 37 added lines,
  0 removed; my enclosing-at-rule walk: `added outside @media print: []`. No `sf-print` word in an added comment of the R-56 block.
- tests: `git diff -- tests | grep '^-[^-]'` = 2 lines only: `_Sheet(height=…)` (now also sets width) and `_open`'s docstring first line.
  No existing assert removed or changed. Pins moved: none.
- ci.yml: one new job `print-marking` (install steps textually the same as `browser`'s), `check.needs` + `print-marking`. SKILL.md §8: the lead's R-118 edit.

## (7a) STATICS on T (06:01Z, caches off so T is not written)
`ruff check . --no-cache` All checks passed · `ruff format --check .` 1486 files already formatted · `mypy src/ --cache-dir=/dev/null`
Success: no issues found in 190 source files · `bandit -q -r src` rc 0. `git status --short` after: the same 5 M.

## (1) REAL DIALOG — RED ON MAIN (batch B2, 05:56Z-05:59Z; ticket read back in [..]; my reader)
- `M-help-Letter-None [None/Letter/sc100/port/hf0x/bg0] n 23 nt 1..23 nb 1..23` (my reader also calls sheet 1 unmarked: its in-flow bar is
  overprinted by the off-paper margin-box line and poppler reads the two as one garbled line; rdC said 2..23. Sheets 2..22 carry no marking at all.)
- `M-help-Letter-MinHfOff [Minimum/…/hf0] n 23 nt 1..23 nb 1..23` · `M-help-Letter-Custom4 [Custom/…/cm4] n 23 nt 2..23 nb 1..23`
- `M-help-A5-None n 40 nt 1..40 nb 1..40` · `M-help-Legal-None-land n 22 nt 1..22 nb 1..22` · `M-z175-help-Letter-None n 35 nt 1..35 nb 1..35`
- `M-z09-help-A5-None n 37 nt 1..37` · `MU-help-Letter-None (UNCLASSIFIED) n 23 nt 1..23 nb 1..23`
- `M-help-Letter-MinHfOn [Minimum/…/hf1] n 24 nt 2..24 nb -` (NEW to the record: on main "Minimum + Headers and footers" loses the TOP marking on sheets 2..24)
- controls: `M-help-Letter-Default n 32 nt - nb -` (8.0 pt boxes), `M-z175-…-Default n 62 nt - nb -`, `M-z09-…-Default n 29` (boxes 7.2 pt).
THE DEFECT IS RED ON MAIN in the real dialog at None, Minimum (hf off AND on), Custom 4, four papers, landscape, Size 90/175 %, CUI and UNCLASSIFIED.

## (1) REAL DIALOG — THE BUILT TREE (batch B1, 44 runs, 05:59Z-06:11Z): every run `nt - nb - under 0 other False`
/help, ticket read back per run. Sheets n; bar = the fixed bar's font size in pt (top/bottom equal):
| paper | Default | None | Minimum hf off | Minimum hf ON | Custom 4 |
| Letter | 37, 10.65 | 26, 12.24 | 26, 12.24 | 27, 12.24 | 26, 12.08 |
| A4 | 35, 10.3 | 24, 11.89 | 24, 11.89 | 25, 11.89 | 24, 11.74 |
| A5 | 51, (box 8.0) | 45, 8.39 | 44, 8.39 | 49, 8.39 | 47, 8.22 |
| Legal | 26, 10.65 | 20, 12.24 | 20, 12.24 | 21, 12.24 | 20, 12.08 |
Landscape: Letter None 45 (15.84 pt), Letter Default 52, A5 None 55, Legal Minimum-hf-on 32 (20.16 pt). Size 90 %: Letter None 26, Default 37,
A5 None 45, Min-hf-on 27, Custom 4 26. Size 175 %: Letter None 26, Default 37, A5 None 45, Min-hf-on 27, Custom 4 26, A5 landscape None 55 —
each EQUAL to its Size-100 % run in sheets and bar size. UNCLASSIFIED (:8922): Letter None 26, Default 37, Min-hf-on 27, A4 Custom 4 24,
A5 None at 175 % 45 — `other False` (no CUI line on any sheet). Dialog Scale 50 %: Letter None 9 sheets, bar 12.24 pt.
At Default / Min-hf-on the margin boxes print too (edge counts (2,2) / (1,2)): the marking twice per edge (Q1).

## (3) THE GUARD (ADR-0566) in the real dialog on T (batch B3, 15 runs, 06:12Z-06:16Z) — HOLDS
My guarded reader (`drv/anag.py`): ONE sheet in every run; the two bars WHOLE; the notice (16 words, the same sha `57a196d4` in all 15) between
them; `under []`; `other False`.
- non-Chromium simulation (userAgentData deleted; `marks=False`), Margins None: portrait Size 100 % bars `(57.5..78.4) / (190.2..211.1)` 12.2 pt,
  Size 175 % THE SAME; landscape `(74.0..101.0) / (195.5..222.5)` 15.8 pt at 100 % and 175 %. Scripting off (Ctrl+P by XTEST): the same boxes.
- Margins Default: the same plus the two 8.0 pt margin boxes (four whole marking lines), portrait and landscape, 100 %, 175 %, scripting off.
- One-Pager on A5 at None, 175 %: bars 8.4 pt whole. UNCLASSIFIED at 175 % None: bars whole, no CUI line. Minimum + hf on, landscape, 175 %: bars whole.
- main, guarded, None, Size 175 % (`M-g-z175-help-Letter-None`): bottom bar whole (14.4 pt); the TOP bar is overprinted by the off-paper margin-box
  line (poppler reads one garbled line). Not judged (main), recorded.
- At None every sheet of T (guarded and lifted) still carries ADR-0565's top margin-box line CUT by the paper's top edge (y -3.2..10.4: `off` in
  my lines) beside the whole bar: pre-existing on main (there it was the only marking). NOTE N4.

## (4c) CI — read, and mutated (06:03Z)
- `print-marking`: checkout / setup-python 3.11 / `pip install -e '.[dev,browser]'` / `playwright install --with-deps chromium` = the `browser`
  job's steps word for word; one pytest line naming exactly the two modules; `set -o pipefail`; a skip fails. `check.needs` names it.
- `check` has NO `if:`; when `print-marking` fails GitHub SKIPS `check` (it does not fail it) — the same for every job in `needs` (pre-existing;
  R-101 records exactly that for a cancelled lodestar leg). Whether a skipped `check` blocks a merge is branch protection's answer: UNVERIFIED here. NOTE N1.
- CI MUTANTS (copies `scratch/HOT-V1/mut/ci*`, made by `mut/mk_ci.sh <name>`; run: tst audit, workflow_action_pins, browser_resolver, parity_tolerance_ledger):
  - `ciNeeds` (`print-marking` taken OUT of `check.needs`): 3 passed 2 skipped 7 xfailed · 8 passed · 5 passed · 7 passed — SURVIVES.
  - `ciOneModule` (the job runs only the guard module): all green — SURVIVES.   - `ciNoSkipFail` (the skip-is-failure block removed): all green — SURVIVES.
  - `ciSkillNeeds` (SKILL.md's "check needs … print-marking" sentence reverted): all green — SURVIVES (text only).
  - control (the copies CAN go red): SKILL.md "twelve" -> "eleven" in a copy: `FAILED …::test_a0923_tst_004…`, `1 failed, 2 passed, 2 skipped, 7 xfailed`
    (2 skips = the copy has no .git; on T itself `3 passed, 9 xfailed`).
  => TEETH T1: nothing pins that the LAW 1 witness job is in `check.needs`, runs both modules, or fails on a skip (no job in `needs` is pinned: pre-existing class).

## FINDING P1 (PRODUCT, LAW 1) — a chart in FULLSCREEN prints EVERY sheet UNMARKED at Margins None / Minimum on the built tree (06:27Z-06:33Z)
- Where it came from: R-104's line is "EVERY physical sheet of every POLARIS page"; the design's census (and W1-W11) print pages AT REST. Every data
  visual carries the chart frame's "⤢ Full screen" control (`static/chartframe.js` `requestFs(wrap)`: the Fullscreen API -> the TOP LAYER;
  the `.cf-max` class is only its fallback). The top layer paints above every z-index, the bars' 2147483000 included.
- REAL DIALOG (driver `drv/drv2.py` = drv.py + a click before printing; specs `runs-FS.json`, `runs-FS2.json`; ticket read back):
  - `T-fs-analysis-None [None/Letter/sc100/port/hf0x/bg0] fs True n 12 nt 1..12 nb 1..12` — 12 of 12 sheets carry NO visible marking
    (the bars' text is in the PDF, their boxes rasterise with 0.0 dark pixels: painted over). Rendered and LOOKED AT: `scratch/HOT-V1/fs-dialog.png`
    (sheets 1 and 2: the DCMA-14 check table and "Baseline compliance (activities)", nothing at either edge).
  - `T-fs-key-analysis-None` — the same with a real Ctrl+P key press (XTEST) instead of `window.print()`: `n 12 nt 1..12 nb 1..12`.
    Control, same key press, no fullscreen: `T-nofs-key-analysis-None n 12 nt - nb -`.
  - `T-fs-analysis-None-bg` (Background graphics ON): every sheet all dark, no marking. `T-fs-analysis-MinHfOn [Minimum/hf1]`: top unmarked on 12 of 12.
  - `T-fs-analysis-Default n 13 nt - nb -` (the margin boxes are outside the page area: Default is NOT affected).
  - main: `M-fs-analysis-None n 11 nt 1..11 nb 1..11`, `M-fs-analysis-Default n 10 nt - nb -`: NOT a regression — the same LAW 1 hole the hotfix exists to close, left open in this state.
- Cheap route agrees (`drv/ovl.py`, headless, margin 0 injected): `T /analysis/TP5… fullscreen bg0 {'fs': True} n 12 nt 1..12 nb 1..12`; rest state `n 12 nt - nb -`.
- The `.cf-max` FALLBACK state (class set by hand) is marked on every sheet (`n 12 nt - nb -`; the bars' z-index holds it) with the frame's first
  line under the top bar on every sheet (`under 84: Interactive analysis DCMA-14 checks …`): a covered line of an overlay, NOTE N5.
- Caveat, stated: measured in Chromium 158 headed under Xvfb (no window manager); `document.fullscreenElement` was set at print time (`fs True`).
- No witness can see it: W1-W11 never put an element in fullscreen.

## (4b) MUTANTS — file-level copies (06:05Z-06:40Z). Maker `scratch/HOT-V1/mut/mk_css.py <name>` (every anchor asserted once), runner `mut/runmut.sh`
(a hard-linked copy of T's tracked src + tests; import proven under the copy; both modules' WITNESSES `-k "not mutation"`; logs `mut/<name>.{cui,guard}.log`).
Control `ctl0` (no change): `cui: 49 passed, 23 deselected in 105.85s | guard: 6 passed, 116 deselected`.
THE DESIGN'S TEN, re-created from their descriptions — each RED BY NAME:
| twin | red | the named witness says |
| mR | cui 30 | W1 `[/help-Letter-0]` "sheet 1 of 23: 1 line(s) under the top marking" |
| mClone | cui 30 | W1 "sheet 2 of 23: 2 line(s) under the top marking" (sheet 1 clean) |
| mPx | cui 15 | W1 / W3[0.5] "sheet 1 of 26: the top marking is 6.7 pt" |
| mFix | cui 30 | W1 "sheet … of 26: no marking wholly on the sheet at the top / bottom" |
| mInset | cui 30 | W1 "the top marking is 2.4 pt from the paper's edge" |
| mH | cui 22 | W1 `["sheet 1 of 26: 1 line(s) under the bottom marking: ['◉ telemetry']"]` |
| mInk | cui 34, guard 6 | "the top marking is illegible: ink (1.00, 1.00, 1.00) … 1.0:1" |
| mImp | cui 1 | ONLY W9 `test_a_type_only_page_rule_cannot_put_the_bars_back_in_the_flow` |
| mZ | cui 2, guard 2 | ONLY W10 `[1.75-Letter]`, `[1.75-A5]` "sheet 1 of 43: no marking wholly…" and W11 portrait + landscape "0 whole marking bar(s) on the sheet, not two" |
| mG | guard 1 of 103 | ONLY W8 `[paged-deck-landscape]` "the notice prints under the top bar" |
MINE (19 more), first TRIAGED through the modules' own checks (`mut/tri.py`: `_edge_faults` on 9 cases + `_guarded_edge_faults` on 8; `mut/tri.log`):
- RED: vZsoft (Z without !important) and vZbody (Z on body): W10 kind `A5-175: missing 164` + W11; vTop `under 26`; vBot `missing 26`;
  vBg `ink 52` (2.0:1) and vColor `ink 52` (1.0:1) + the guard; vGpos (guard: notice under the top bar); vRtop (padding-top 5vw) `under 25`;
  vHsoft (`#sysmonDock{display:none}` without !important) `under 1`; vFont34 (3.4vw) `missing 52`; vInset1 (1vw) `inset 52`.
- CLEAN in triage: vZidx, vRbot, vRbot6, vRtop6, vLR, vNowrap, vGmargin, vRoomPaged -> behaviour measured on paper with MY reader (`mut/beh.py`):
  - **vZidx** (the bars' `z-index:2147483000` dropped): with a chart maximised by the `.cf-max` fallback class EVERY sheet is unmarked
    (`vZidx chart maximised (.cf-max) bg0: n 12 nt 1..12 nb 1..12`; T: `n 12 nt - nb -`). SURVIVOR CANDIDATE on a LAW 1 property.
  - **vRbot** (padding-bottom 7vw -> 5vw): `/help Letter None: under 3 on sheets 10 ['summary', 'is', 'cited.']` — a content line partly under the
    bottom bar's white ground; the module's under-check (baseline within one em) says clean.
  - vRbot6 / vRtop6 (5.9vw): `under 0` — no measurable change here (equivalent on the measured page).
  - vLR (left/right dropped): the bar sits at x 6.1..363.9 instead of centred 126.2..484.0, whole: cosmetic.
  - vNowrap: identical lines (equivalent at every measured Size, since Z holds the print at 100 %).
  - vGmargin (rule G's margin dropped): guarded bars at 41.7 / 174.5 pt instead of 57.5 / 190.2 (portrait), whole, not at the edge: cosmetic.
  - vRoomPaged (`body:not(.op-paged)` -> `body`): no `op-paged` page on main: only #738 can see it (see the merge-ahead).
  Whole-module runs of vZidx, vRbot, vGmargin, vLR, vNowrap: see "(4b) survivors" below.

## (1) CENSUS — every page in the real dialog at Margins None on T (batch B4, 43 runs, 06:16Z-06:28Z)
Population: my own listing of T's GET routes (111) -> the 35 HTML pages (`/sra/ssi/save` is a form target, the rest are /api, /export, /download,
/healthz, /openapi.json) + `/analysis/NOPE` = 36, loaded state (:8921); 4 in the empty state (:8925); 3 UNCLASSIFIED (:8922).
- 42 of 43: `nt - nb - under 0 other False`, bar 12.23-12.24 pt, inset 14.2-15.1 pt, sheets 1..26 (/help 26, /sra 22, /standards 13, /analysis 12, /performance 12).
- 1 driver error: `TE-c-root-None ERROR RuntimeError('Print preview failed')` (the empty home page). The same error hit MAIN's home page at Default
  (`M-d-root-Default`, batch B5): the dialog's own preview failing under load, not T. Re-run alone in batch B8 (below).
- NO content word lost against main at Default, real dialog (B5 pairs + B1/B2, `drv/wd.py`): /analysis, /card, /wbs, /groups, /path, /trend, /compare,
  /workbench, /settings, /driving-path, /help: `words of main not in T 0 … LETTERS of main not in T 0` on all 11 (the telemetry dock's words, hidden by rule H, set aside).
  /help at Size 175 % and 90 % at Default: the same 4551 words as main at 100 %.

## (2) RULE Z ATTACKED (06:02Z-06:45Z)
Cheap census `drv/zc.py` (headless shell, plain page.pdf on Letter = the CSS's own @page margin; 36 pages x Size 100 / 90 / 175 % x T and main; `zc.log`; PDFs `out-zc/`):
- Marking: T at every Size on every page `nt - nb - under 0`, bar 10.64-10.65 pt: Z holds on all 36 pages (not only /help).
- T at 100 % vs main at 100 %: letters of main missing from T = only the dock's (CPU / GPU / RAM / DISK / telemetry: rule H) on every page. /sra is deterministic (same html md5 twice).
- **What the print now LOSES that the screen's Size used to give — FINDING Z1:** `/standards` on main at Size 90 % prints the DCMA-14 table's
  last column ("NASA library ('Bible') extracted formula, …" x17: `pdftotext | grep -c extracted` -> main@90 % **17**, main@100 % **0**, T at
  100 / 90 / 175 % **0**; 923 letters of main@90 % missing from T@90 %). At 100 % that column is CUT at the paper's right edge on main and on T
  alike (pre-existing); Size 90 % was a way to get it on paper, and rule Z takes that way away. R-116 Q9's reason ("the 100 % print is the only one
  that keeps … every word of content") is REFUTED for this page at 90 %. Real-dialog confirmation and whether the dialog's own Scale 90 brings it back: batch B6 (below).
- **What it KEEPS from the screen's Size — FINDING Z2 (the design named one page):** the timeline headers are drawn by script for the SCREEN's
  width, so at Size 175 % T's print carries fewer tick labels than the 100 % print: /analysis 67 letters (`Jun 8, Jul 8, Qtr 2, June 2, July 2`),
  /path and /driving-path 23 each (`Feb 3, Qtr 1, Jan 1, February 1`). base.css's comment "The print is the 100 % print at every Size" is not exact (TEXT X1).
- Everything else at 175 % and 90 %: T's letters = main@100 %'s, but for the one-shot flash on `/` and /onepager (first GET of a fresh server) and the dock.
- Looked at (`zv-onepager.png`, `zv-path.png`): T's sheet 1 at Size 100 / 175 / 90 % is the same picture; /path's table moves whole to sheet 2 on T (the bars' room), no word lost.
- REAL DIALOG at Size 175 % on other pages (B5): `T-z175-root-None n 5`, `T-z175-analysis…-None n 12`, `-Default n 13`, `T-z175-path-None n 2`,
  `T-z175-workbench-None n 2`, `T-z175-onepager-None/Default n 6` — all `nt - nb - under 0`. Content vs the 100 % print (`wd.py`): /analysis
  `LETTERS … not in T 68` (Jun 8, Jul 6, Qtr 2, June 2: tick labels), /path 22 (Feb, Mar, Qtr, February), /workbench 0. Z2 CONFIRMED in the dialog.
  T at 175 % vs MAIN at 175 % (Default, /analysis): letters of main not in T: 1; main prints 27 sheets, T 13.
- **Z1 in the REAL DIALOG (batch B6, /standards, Letter, Default):** `pdftotext | grep -c extracted`: main Size 100 % **0** · main Size 90 % **10** ·
  main dialog-Scale 90 **10** · T Size 100 % **0** · **T Size 90 % 0** · T dialog-Scale 90 **10**. So: the operator's Size 90 % print of /standards
  loses 10 rows of its "Source" column on T; the dialog's own Scale 90 gives exactly them back (Q9's "the dialog's own Scale still works": HOLDS, measured).
  (At None the column fits at 100 %: `T-std-None-z09` 17.) Marking on all eight /standards runs: `nt - nb - under 0`.
- More papers at None on T: `T-help-Tabloid-None n 19` bar 15.84 pt, `T-help-A3-None n 17` bar 16.83 pt, both `nt - nb - under 0`.
  Background graphics ON at None: daylight `n 26`, apollo `n 26`, both marked; console and jarvis hit `Print preview failed` / `no PDF written`
  (driver errors under load): re-run alone in B8 / B9.

## (4b) survivors — WHOLE witness sets of both modules in a file-level copy (06:38Z-06:45Z)
- `vZidx | cui: 49 passed, 23 deselected in 142.54s | guard: 103 passed, 19 deselected in 132.00s` — SURVIVES. No test names `2147483000`,
  `cf-max` printing or fullscreen printing (`grep -rn` over tests/: only screen tests of the control). => TEETH T2 (LAW 1): the bars' stacking order is unpinned;
  without it a maximised chart (`.cf-max`) prints every sheet unmarked (measured above).
- `vRbot | cui: 49 passed … | guard: 103 passed …` — SURVIVES. => TEETH T3: W2's under-check sees a line only when its BASELINE is within one em of the
  bar's; the bottom bar's ground starts ~1.2 em above its baseline, so a line ending just above it is covered and not counted (measured: 3 words on sheet 10 of /help).
- vGmargin / vLR / vNowrap / vRbot6 / vRtop6: triage-clean and cosmetic or equivalent on paper (above): NOT run through the whole modules (chain stopped to save the machine). NOTE N6.

## (6) THE TRIAL MERGE into #738's head (06:01Z; printed 06:42Z-06:50Z)
- #738's head: `git -C /home/user/wt/b738 rev-parse HEAD` = 4017fda6 (clean tree). Scratch clone `scratch/HOT-V1/mt` (`git clone --shared`, no
  checkout of mine in any real worktree): the hotfix diff (`git -C T diff` -> hot.diff, 882 lines) applied on a6e81648 and committed THERE (6d1a327f).
  `git merge-base` = a6e81648; `git merge-tree --write-tree 6d1a327f 4017fda6` -> exit 0, tree 88ab1381 — CLEAN.
  `git diff --stat 4017fda6 88ab1381`: exactly the 5 files, 767 insertions, 8 deletions. Merged base.css, both test modules, ci.yml, SKILL.md == T's (cmp).
  `tests/audit/test_audit_20260923_tst.py` on the merged tree: `3 passed, 2 skipped, 7 xfailed` (skips: no .git in the archive).
- Trees: `m738/` = `git archive 88ab1381`, `b738/` = `git archive 4017fda6`. Servers: POLARIS with the K = 3 deck (timeline-107) :8926 merged / :8927 #738;
  LODESTAR (same list) :8928 merged / :8929 #738.
- LODESTAR serves no base.css: 19 of 19 responses (the three pages + every asset they name + `/static/base.css` -> 404) sha1-equal merged vs #738
  (after each server's first GET, which carries a one-shot "Loaded 180 item(s)" line).
- REAL DIALOG (batch B7, 30 runs): every sheet rasterised at 72 dpi, hashed: **PIXELS SAME merged vs #738** for
  POLARIS deck None / Default / A5 None / Minimum-hf-on (3 sheets each, 792x612; the deck's own marks at y 1.0..15.0 / 481.7..495.8),
  LODESTAR /onepager None / Default (3 sheets), /onepager-compare None / Default, /launch None.
  POLARIS deck at Size 175 %: #738 prints 6 sheets (2 / 4 / 6 blank), merged prints 3 with the SAME pixels as its 100 % print (rule Z repairs it).
  POLARIS /help None: merged `n 26 nt - nb -` (bars 12.24 pt); #738 head `n 23 nt 1..23 nb 1..23` (the defect, as on main).
- Guarded deck under the merge (non-Chromium simulation, None): portrait ONE sheet, bars `(14.7..35.6) / (147.5..168.4)` 12.2 pt whole, notice 16 words,
  `under []`; landscape `(18.5..45.5) / (140.0..167.0)` 15.8 pt, the same at Size 175 %; scripting off: `(57.5..78.4) / (190.2..211.1)`.
- The two print modules WHOLE on the merged tree: see the gate.

## (4a) RED ON MAIN — the new witnesses against main's product (06:43Z-06:57Z)
`scratch/HOT-V1/mainR` = `git archive a6e81648` (src, tests, pyproject, tools) with ONLY the two test modules taken from T; import proven under mainR.
- cui module: `42 failed, 30 passed in 392.99s`: all 30 new witnesses red — W1 16 of 16 (`(('/help', 'Letter', '0'), ['sheet 1 of 23: the top marking is 6.7 pt', … 'no marking wholly on the sheet at the bottom'…`),
  W3 2 (`(0.5, ['sheet 1 of 8: the top marking is 4.1 pt' …`), landscape 1, W7 themes 4 + UNC 1 + es 1, W9 1, W10 4 (`(('1.75', 'Letter'), [… 'sheet 1 of 35: no marking wholly on the sheet at the top'`);
  the 12 in-page twin tests fail on their anchors ("the rule is not where the twin expects it": main has no such rule); the 30 pre-existing tests pass.
- guard module: see the summary line below (W8 / W11 are twin witnesses: green on main BY DESIGN).
mainR | cui: 42 failed, 30 passed in 392.99s (0:06:32) | guard: 3 failed, 119 passed, 1 error in 226.40s (0:03:46)
  (the 3 guard failures on main are the twins' anchors; the 1 "error" is a twin's anchor assert surfacing at a fixture teardown; W8 x4 and W11 x2 PASS on main, as designed.)
- NOTE N7: when a twin's anchor is missing, its assert fires inside the route handler and surfaces as `Page.goto: Timeout 30000ms` or as an ERROR at
  `Browser.close` (a teardown), not as the named assert: a moved anchor will read as a browser flake.
- TEXT X2: `EDGE_PAGES = {"/help": 10, "/onepager?empty-window": 2}` is commented "the fewest sheets it prints … several, or the defect cannot show",
  but W1 asserts `at_least=2` for both pages (the dict's numbers are never read): the comment promises a floor the test does not hold.

## Re-runs of driver errors, ALONE-ish (batch B8, 06:50Z-06:55Z)
- `TE-root-None-rerun1` and `-rerun2` (the empty home page, None): `n 2 nt - nb - under 0` both. `ME-root-None` (main, empty): `n 2 nt 1..2 nb 1..2` (red, as main).
  `TE-root-Default n 2 nt - nb -`. The B4 "Print preview failed" was the dialog under load.
- One-Pager from FRESH servers (:8931 T, :8933 main — my triage had moved :8921's One-Pager window through the test's own `_open("/onepager?empty-window")`,
  which posts the window form: B5's /onepager pairs on :8921 are VOID and are replaced by these): `F-T-onepager-Default n 3` vs `F-M-onepager-Default n 3`:
  `words of main not in T 0, LETTERS 0`; `F-T-onepager-None n 2`, at Size 175 % `n 2` with 0 words different; Default at 175 % `n 3` = main's 100 % words
  (main at 175 %: 5 sheets); A5 landscape None `n 4`. All `nt - nb - under 0`.
- `T-help-Letter-None-bg-jarvis` failed twice with `no PDF written` (the driver waits 40 s for the file): batch B9 re-runs it with a 200 s wait on T AND on main.
- B9 (06:55Z-07:03Z, driver wait 200 s): jarvis + Background graphics ON is HEAVY on both trees: `T-help-None-bg-jarvis-long` 128.3 s `n 26 nt - nb -`;
  `T-help-Default-bg-jarvis-long` 126.4 s `n 37 nt - nb -`; main Default 96.5 s `n 32`; main None `Print preview failed` once. console + bg: T 16.6 s `n 26 nt - nb -`,
  main 16.3 s (`nt 1..23`). So the two earlier "no PDF written" were my 40 s wait, not a fault of T. NOTE N8 (pre-existing weight of jarvis with backgrounds).
- P1, seen by the MODULE'S OWN check too (an instrument a fixer can use): `_edge_faults` on my fullscreen PDFs -> cheap route bg off `faults 12
  ["sheet 1 of 12: 2 line(s) under the top marking: ['Interactive analysis', …"`, bg on `faults 36 [… 'the top marking is illegible … 1.1:1'`; the REAL-dialog PDF
  `T-fs-analysis-None.pdf faults 12 ["sheet 1 of 12: 4 line(s) under the top marking: …"`; the rest state `faults 0`. Two independent readers agree.

## (6b) the two print modules WHOLE on the merged tree m738 (06:57Z-07:04Z)
`m738 test_cui_marking_every_sheet_browser.py: 72 passed in 239.25s` · `m738 test_print_guard_non_chromium_browser.py: 122 passed in 182.25s` ·
`m738 test_onepager_bar_ink.py: 91 passed` · `m738 test_print_noprint.py: 1 passed`.

## (4b) vZidx through the WHOLE modules (twin tests included), 07:04Z-07:09Z
`vZidx test_cui_marking_every_sheet_browser.py: 72 passed in 187.26s` · `vZidx test_print_guard_non_chromium_browser.py: 122 passed in 143.77s` — a SURVIVOR on a LAW 1 property (T2).

## R-104's ACCEPTANCE LINES on the BUILT tree, one by one (my lens)
| # | line | verdict | my evidence (this session, real dialog unless said) |
| 1 | EVERY physical sheet of every POLARIS page marked at Default / None / Minimum / Custom | **NOT MET in one state: P1** (a chart in fullscreen: 12 of 12 sheets unmarked at None, top unmarked at Minimum-hf-on). MET for every page AT REST | B1 (20-cell matrix), B4 census 42 of 43 + the 43rd re-run twice, B8 |
| 2 | every paper and scale measured, portrait and landscape | MET at rest | Letter / A4 / A5 / Legal / Tabloid / A3; dialog Scale 50 / 90 / 150 / 200 %; 5 landscape runs; Size 90 / 175 % |
| 3 | Background graphics OFF (and ON) | MET at rest | every run bg off; ON: daylight, apollo, console, jarvis all `nt - nb -` |
| 4 | Headers and footers on or off | MET at rest | Minimum hf off / on x 4 papers (+ landscape, + Size 90 / 175 %) |
| 5 | no content row covered by a marking | MET at rest (`under 0` in every run; 0 words / 0 letters of main's Default print missing on 12 pages in the dialog, 36 by the cheap route). In the `.cf-max` state the overlay's first line prints under the top bar (N5) | B1, B4, B5, B8, zc |
| 6 | ADR-0566's guard: ONE marked sheet, non-Chromium and scripting off | MET | B3: 15 runs, portrait / landscape, Size 100 / 175 %, None / Default / Min-hf-on, CUI / UNCLASSIFIED; notice uncovered |
| 7 | POLARIS²'s and the One-Pager deck's print rules hold | MET | pre-existing 30 + 113 tests green on T and on the merged tree; the deck's prints pixel-equal merged vs #738 |
| 8 | nothing of a schedule added to any sheet | MET | the diff adds no text; guarded sheets = bars + the 16-word notice; the dock no longer prints |
| 9 | the CSP stays | MET by the diff (CSS, tests, CI, skill only); test_airgap 5 passed, test_sec_hardening 9 passed on T |
| 10 | a witness RED on main that CI can run | MET as tests (30 of 30 red on main; twins red by name); the CI job reads right but is UNPINNED (T1) and has not run on a runner (UNVERIFIED) | mainR, mutants, ci.yml |
| 11 | merge-ahead | MET | merge-tree clean; deck / LODESTAR pixel-equal; both modules whole green on the merged tree |

## (5b) THE SCREEN, main vs T (06:20Z-07:19Z)
- By construction: every added CSS line sits inside `@media print` (my at-rule walk, above).
- COMPUTED STYLES (the decisive instrument; `drv/csall2.py`, fresh servers :8933 main / :8931 T, page clock paused): for EVERY element every computed
  property + its box, main vs main (control) and main vs T, 37 cases = /onepager, /settings, /standards, /path, /groups, /launch x four themes at 1400,
  + 8 pages at 900 (console), + /help, /, /onepager, /settings at Size 175 %, + /help at 90 %: `TOTAL cases 37`; in 36 main/T differs EXACTLY as main/main
  does — nothing, or one `box-shadow` (the theme toggle's "nudge" animation, which also differs between two loads of main); the 37th (/groups 900) is that
  same one property. /help and / in four themes at 1400 (first run, `csall.log`): `M/T elements 1079/1079 differing {'box-shadow': 1}` = the control's.
  (/analysis is not comparable this way: two loads of MAIN differ in 5954 vs 5955 elements — a windowed table.)
- SCREENSHOTS (full page, four themes x 1400 / 900 on /help, /onepager, /settings + Size 175 % / 90 %; `drv/scr3.py`, with a main/main control each):
  27 cases; 16 pixel-identical main/T; the other 11 differ by 5..117 px in 2-px-high lines at the places where two shots of MAIN also differ
  (control: 11 cases not identical, up to 583,186 px at Size 175 %). The screenshot cannot resolve below its own noise; it shows no change above it.
  My first screenshot run on the shared servers is VOID (stateful servers, a spinning globe): `scr.log`, `scr2.log` kept, not used.
VERDICT: nothing on screen moved (no computed property, no box).

## (7) THE GATE on T — one file per run (07:09Z-07:20Z; `scratch/HOT-V1/gate/summary.txt`, logs beside it)
statics (06:01Z): ruff check clean · ruff format 1486 files · mypy 190 files · bandit rc 0.
cui_marking 72 passed · print_guard 122 passed · ui_scale 2 · ui_chrome_controls_browser 8 · airgap 5 · sec_hardening 9 · print_noprint 1 · onepager_bar_ink 12 ·
precommit_blocklist 179 · browser_resolver 5 · workflow_action_pins 8 · parity_tolerance_ledger 7 · audit_20260923_tst 3 passed 9 xfailed ·
**installers 1 failed, 74 passed** (`test_embedded_wheel_is_in_lockstep_with_the_source_tree`: "embedded wheel is STALE … base.css (content drifted)" —
EXPECTED until the lead's close-out rebuilds the wheel and the nine installers; the builder's gate did not run this file, so its return does not name it: N9) ·
lodestar_pyz 36 · lodestar_server 119 · responsive 3 · r11 25 · target_and_theme 22 · home_shell 10 · version_chip 4 · activity_drill 9 · axis_titles 35 passed 3 skipped ·
boot_screen_chromium 16 · app 32 · sra_view 19 · adr0188_batch 5 · dd_line_ledger 36 · r12 17 · accessibility 12 · visuals 28 · launch_sequence 8 · static_cache 4 ·
header_and_loading 3 · portfolio_shell 14 · nasa_theme 8 · gantt_consistency 16 · ui_control_effect_census 59 · **r10 1 failed, 21 passed**
(`test_panelkit_click_drives_a_performance_tile[jarvis]`: the ENVIRONMENT-ONLY red _COMMON names) · lodestar_frame_browser 49 · state_docs 5 · standing_rules 7.
`git -C T status --short` after everything: the same 5 M, nothing untracked. REBUILD NEEDED (LODESTAR archive): no (lodestar_pyz 36 passed).
Merged tree m738: cui_marking 72 · print_guard 122 · onepager_bar_ink 91 · print_noprint 1 — all passed.

## FINDINGS (each with its reproducer above)
- **P1 PRODUCT (LAW 1):** a chart in fullscreen (⤢) printed at Margins None / Minimum: every sheet unmarked on T (12 of 12, real dialog, Ctrl+P too). Not a regression (main prints the same sheets unmarked), but R-104's line 1 is not met.
- **T1 TEETH:** CI wiring unpinned: `ciNeeds`, `ciOneModule`, `ciNoSkipFail` survive every test.
- **T2 TEETH (LAW 1):** `vZidx` survives both modules whole; with it a maximised chart (`.cf-max`) prints every sheet unmarked.
- **T3 TEETH:** `vRbot` survives; a content line partly under the bottom bar is not counted.
- **X1 TEXT:** base.css rule Z comment "The print is the 100 % print at every Size" — false for script-drawn timeline headers (Z2); and R-116 Q9's reason
  "the only one that keeps … every word" is refuted at Size 90 % on /standards (Z1): ADR-0568 and the operator's question must not repeat either.
- **X2 TEXT:** `EDGE_PAGES`' floors (10 / 2) are never asserted (W1 uses `at_least=2`).
- NOTES: N1 `check` is SKIPPED, not failed, by a red needed job (pre-existing; branch protection UNVERIFIED) · N2 = Z1 (Size 90 % on /standards: the dialog's Scale 90 gives the column back) ·
  N3 main loses the TOP marking at Minimum + hf on too (sheets 2..24): new to the record, fixed by T · N4 the cut margin-box line still shows at the top edge at None (pre-existing) ·
  N5 `.cf-max`: the overlay's first line under the top bar · N6 cosmetic survivors (vLR, vGmargin, vNowrap, vRbot6, vRtop6) triage-only · N7 a twin's missing anchor reads as a timeout / teardown error ·
  N8 jarvis + backgrounds: ~2 min per print on both trees · N9 the installer lockstep is red on T until close-out · N10 the headed Chromium's own start-up calls to www.google.com were refused by the proxy (the browser's, not the product's; nothing of a schedule) ·
  N11 `_whole`'s right-edge clause (a last glyph cut in half) has no twin and was not measured by me either.

## UNVERIFIED
- The `print-marking` job on a real runner (its Chromium, its fonts); what branch protection does with a SKIPPED `check`.
- P1 on a desktop with a window manager (measured under Xvfb, Chromium 158: `document.fullscreenElement` set at print time).
- Any Chromium but 158; Firefox / Safari / Edge; a physical printer; papers smaller than A5 (2vw of A6 would be ~5.9 pt at None — arithmetic, not measured).
- Every page at every margin at every Size: the dialog census is None at 100 % (36 + 4 + 3 pages); Default by the cheap route on 36 pages and the dialog on 12; Size 90 / 175 % by the cheap route on 36 pages and the dialog on 7.
- vGmargin / vLR / vNowrap through the whole modules (triage through the modules' own checks only).
- B5's /onepager pairs on :8921 are VOID (I moved that server's window); replaced by B8's fresh-server runs.
## DONE 2026-12-11T07:21Z
