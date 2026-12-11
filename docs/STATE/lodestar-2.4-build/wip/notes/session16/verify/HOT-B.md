# HOT-B — builder of the POLARIS print hotfix (DESIGN-H-v3 v5), lead A182
Start 2026-12-11T05:17:55Z. T = wt/HOT (detached a6e81648, clean at start: status empty, nothing cached).
Read whole: _COMMON-S16, STAGE-RULES, R-100 (A181), R-101/R-104/R-112/R-116 (A182), lanes/HOT.md, DESIGN-H-v3, H-v3.patch.
Scratch: $B/scratch/HOT-B/
## Progress
### QC-3 (before any edit), 05:20Z-05:40Z — scratch trees: scratch/HOT-B/{main,v4,v5} = `git archive HEAD` of T (+ H-v3.patch for v5; v4 = v5 minus the 3 Z lines). v5 base.css cmp == H-D3's prototype.
- Import proof: `PYTHONPATH=T/src:T/tests python -c "import schedule_forensics as s; print(s.__file__)"` -> `.../wt/HOT/src/schedule_forensics/__init__.py`.
- A1 defect red on main, CHEAP route (H-A2 wtC.py/rdC.py, margin 0 injected): `help-L-0 sheets 23 no_top 2..23 no_bot 1..23`; `zoom175-L-0 35 no_top 2..34`; `zoom09-A5-0 37 no_top 2..37`; guarded 175 % `sheets 1` marked (hgt 24.63, main's bar wraps). SURVIVED.
- A2 defect red on main, REAL DIALOG (drvC.py, xvfb-run, full Chromium 1243, ticket read back `margins 1 (None) Letter 100 hf False bg False`): `main-help-L-None sheets 23 no_top 2..23 no_bot 1..23`. SURVIVED.
- A3 RULE Z (newest premise): cheap route v4 `zoom175-L-0 43 no_top 1..43 hgt []`, v4 guarded 175 % `no_top 1 hgt []`; v5 `zoom175-L-0 26 no_top '' no_bot '' hgt 20.88`, guarded `hgt 20.88` whole; v4 0.9 A5 `39, hgt 12.9` vs v5 `44, hgt 14.33` (Z also restores 100 % at 0.9). REAL DIALOG: `v4-z175-help-L-None 43 no_top 1..43`; `v5-z175-help-L-None 26 all marked` = `v5-help-L-None 26`. SURVIVED (red on v4, green on v5, both routes).
- A3b theme.js is the only root-zoom setter (`grep style.zoom`: theme.js:74, :97, inline, not !important) -> an author `!important` print rule outranks it. SURVIVED.
- A4 the patch applies to T: `git apply --check -v` -> `Checking patch ...base.css...` exit 0. SURVIVED.
- A5 calibration of the witness oracle (probe scratch/HOT-B/probe/cal.py, v5 tree, in-page mutants, margin 0, read by the MODULE's _Paper):
  Chromium DROPS glyphs clipped off the sheet (v4 at 175 %: the line reads `... INFORMATION • C` in the PDF content itself) -> a
  text-equality check sees truncation. The off-sheet margin box line sits at baseline 6.7 with 7.99 pt (em top -1.3 < 0: not whole).
  v5 Letter: bars at baseline 30.3 / 770.2, 12.24 pt, runs x 126.2..480.6; nothing within one em of either bar.
  mR / mClone: sheet 2 content lines 18.8, 33.4 inside [y-s, y+s] of the top bar. mH: `◉ telemetry` at 765.9 by the bottom bar (sheet 1).
  mInset: bars at 14.6 (em top 2.4 pt) and 785.9 (3.0 pt from the edge) < 2 % of 612. mPx: 6.68 pt. mFix: sheet 2 no bar.
  mZ at Size 1.75: only the off-sheet margin box line (12.7, 13.99 pt) -> no whole marking on any sheet.
  LESSON re-met: a playwright route handler with a default 2nd arg gets the Request (H-A1's bug) -> handlers take ONE arg.
## BUILD
- 05:25Z base.css: H-v3.patch applied to T; the patch's short comments replaced by full why-comments; comments-stripped rules == v5 (True); no `sf-print` in the R-56 block; the `_BLOCK` regex still ends after the scanline rule.
- 05:27Z tests/web/test_cui_marking_every_sheet_browser.py: `_Sheet.width` (new field, default 0.0; set from /MediaBox), `_open(size=)` (sf-scale init script);
  NEW section R-104: `_at_margin`, `_dialog_pdf`, `_whole`, `_edge_faults` / `_edge_judge`, W1 (16: 2 pages x 4 papers x 0/4pt), W3 scale 0.5/2.0,
  landscape, W7 4 themes x bg off/on + UNC + es, W9 type-only rule, W10 Size 1.75/0.9 x Letter/A5; twins (ids = design names):
  mR/mClone (W2), mPx x scale 1/0.5 (W3), mFix (W4), mInset (W5), mH (W6), mInk (W7), mImp with/without the page rule (W9), mZ Size 175/100 (W10).
  Twin fault shapes MEASURED first through the module's own check (probe/twins.py on T): mR 29 under-faults incl. sheet 1; mClone 28, sheet 1 clean;
  mPx 52 size (6.7 pt; 4.1 at 0.5); mFix top-missing 2..26, bottom-missing 1..26, + under on sheet 1; mInset 52 inset (2.4 / 3.0 pt); mH 1 under-bottom
  (`◉ telemetry`, sheet 1); mInk 52 illegible 1.0:1; mImp green alone, with the rule 51 missing; mZ green at Size 100 %, 86 missing at 175 %.
- 05:28Z tests/web/test_print_guard_non_chromium_browser.py: imports `_at_margin`, `_dialog_pdf`, `_whole`; NEW `_guarded_edge_faults`,
  `_open_guarded_at_none`; W8 (page / paged-deck x portrait / landscape), twin mG (landscape red, portrait green), W11 (Size 1.75 portrait/landscape), twin mZ.
- 05:29Z .github/workflows/ci.yml: NEW job `print-marking` (name "print marking (Law 1, every sheet)") after `browser`; checkout/setup/install steps
  == browser's (yaml-parsed equality True); runs ONLY the two modules, skip = failure (`print.txt`, so the browser job's `out.txt` guard regex still
  matches the browser job first); added to `check`'s needs. `yaml.safe_load` parses; no yamllint here.
- 05:32Z GREEN on T: test_cui_marking_every_sheet_browser.py `72 passed in 164.29s` (30 old + 42 new); guard module new tests `9 passed, 113 deselected in 9.86s`.
- IN PROGRESS: red-main.sh (new witnesses on mainR = main archive + the two test modules) -> red-main-cui.log / red-main-guard.log. NEXT: mutant copies (mkmut.py), gate.sh.
- RED FIRST on main (mainR = `git archive` main + ONLY the two new test modules; base.css differs from T): cui witnesses `30 failed, 42 deselected
  in 64.47s` — every W1 (16), W3 (2), landscape, W7 (4 themes, UNC, es), W9, W10 (4) red with "sheet N of M: no marking wholly on the sheet at the
  top/bottom" (e.g. `/help Letter 0`: `sheet 2 of 23: no marking wholly on the sheet at the top`), plus sheet 1's in-flow bar size/inset faults.
  Guard W8 (4) + W11 (2): `6 passed, 116 deselected` on main = EXPECTED (twin witnesses, DESIGN-H-v3 §4: green on main; W11's main bar wraps whole).
- MUTANT COPIES (mutants.sh: copy of T's src+tests+pyproject, the twin written into base.css by mkmut.py, the WITNESS run there), each red BY NAME:
  mR W1 `1 failed` "sheet 1 of 23: 1 line(s) under the top marking"; mClone W1 "sheet 2 of 23: 2 line(s) under the top marking" (sheet 1 clean);
  mPx W1 + W3[0.5] `2 failed, 1 passed` ("the top marking is 6.7 pt" / "4.1 pt"; W3[2.0] green: 11 px x 2 = 13.4 pt, expected);
  mFix W1 "no marking wholly on the sheet at the top" sheets 2..; mInset W1 "the top marking is 2.4 pt from the paper's edge";
  mH W1 exactly ["sheet 1 of 26: 1 line(s) under the bottom marking: ['◉ telemetry']"]; mInk W7 4 themes "illegible ... 1.0:1";
  mImp W9 red, W1 green (`1 failed, 1 passed`); mZ W10 1.75 Letter/A5 red "no marking wholly", 0.9 x2 + W1 green (`2 failed, 3 passed`);
  mZ guard W11 portrait+landscape ['0 whole marking bar(s) on the sheet, not two']; mG W8 ONLY paged-deck-landscape
  ("the notice prints under the top bar"), `1 failed, 3 passed`.
- INSTRUMENT teeth: size + under checks deleted from _edge_faults in a COPY -> twins mR, mClone, mPx[1.0], mPx[0.5], mH tests `5 failed` by name. NOTE: _whole's x-extent clause has no twin of its own (Chromium drops clipped glyphs, so the words check catches a cut line first).
- GATE finding (STOP for the lead, a file I do not own): `tests/audit/test_audit_20260923_tst.py::test_a0923_tst_004_session_close_check_set_is_the_workflows`
  RED on T (`'eleven' checks on an installer PR; workflows post 12` / `'nine' outside installer paths; workflows post 10`), GREEN on the main archive
  (`1 passed`). Cause: the new `print-marking` job (R-116 Q4) posts a 12th context. Remedy is TEXT in `.claude/skills/session-close/SKILL.md`
  (:139-149): eleven -> twelve with `print marking (Law 1, every sheet)` listed, nine -> ten, and "`check` needs `test`, `floor`, `cui-guard` and
  `lodestar-py310`" + `print-marking`. NOT made (outside the lane brief) -> lead_ruling_needed.
## GATE (05:50Z, one file per run on T, logs scratch/HOT-B/gate/)
- statics: `ruff check .` All checks passed · `ruff format --check .` 1486 files already formatted · `mypy src/` no issues in 190 files · `bandit -q -r src` exit 0.
- cui_marking 72 passed · print_guard 122 passed · ui_scale 2 · ui_chrome_controls_browser 8 · airgap 5 · sec_hardening 9 · print_noprint 1 · onepager_bar_ink 12 ·
  browser_resolver 5 · workflow_action_pins 8 · parity_tolerance_ledger 7 · precommit_blocklist 179 · **audit_20260923_tst 1 failed (tst_004, above), 2 passed, 9 xfailed** ·
  lodestar_pyz 36 · lodestar_server 119 · accessibility 12 · activity_drill 9 · adr0188_batch 5 · app 32 · axis_titles 35 passed 3 skipped · dd_line_ledger 36 ·
  gantt_consistency 16 · header_and_loading 3 · home_shell 10 · launch_sequence 8 · nasa_theme 8 · portfolio_shell 14 · responsive 3 · sra_view 19 · static_cache 4 ·
  target_and_theme 22 · version_chip 4 · visuals 28 · lodestar_frame_browser 49 · lodestar_page_space_browser 41 · lodestar_studio_browser 55 · boot_screen_chromium 16 ·
  r10_performance_contract 1 failed 21 passed (`test_panelkit_click_drives_a_performance_tile[jarvis]`: the ENV-ONLY red _COMMON-S16 names) · r11 25 · r12 17 · ui_control_effect_census 59.
- Pins moved: NONE (no existing assert changed; two existing helper lines changed additively: `_Sheet(height=…)` now also sets width; `_open` gains `size=`).
- REBUILD NEEDED: no (base.css is not a LODESTAR archive member; lodestar_pyz 36 passed). Python 3.10 probe: not applicable (no archive module touched; tests run on CI's 3.11).
## UNVERIFIED
- CI's own Chromium (playwright is `>=1.45,<2`, unpinned: the runner may install a Chromium other than 158) and CI's fonts — the new job has not run on a runner.
- Any Chromium but 158; any browser but Chromium; a physical printer's unprintable band; the headed-dialog battery beyond my 4 QC-3 runs (main None, v5 None, v5 175 % None, v4 175 % None) — the verifiers' battery.
- `_whole`'s x-extent clause has no twin of its own (NOTE).
## DONE 05:52Z
