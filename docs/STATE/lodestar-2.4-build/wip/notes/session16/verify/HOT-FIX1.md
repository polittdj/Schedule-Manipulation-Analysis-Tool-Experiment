# HOT-FIX1 — fixer after verifier 1 (POLARIS print hotfix), lead A182. Started 2026-12-11 07:23Z (date -u)
Read: _COMMON-S16, STAGE-RULES, A182 R-104/R-112/R-116/R-118/R-119, lanes/HOT.md, HOT-V1.json, HOT-V1-RETURN.md.
Scope (R-119): P1 fix (measure a/b/c in the real dialog first), T1 (new tests/guards/test_print_marking_ci_wiring.py),
T2 (.cf-max stacking witness), T3 (bottom under-check), X1 (comment + Q9 wording), X2 (EDGE_PAGES floors asserted).
Owns: base.css, chartframe.js (+printguard.js only if needed), the two print modules, ci.yml (job only), the new guard test.
## QC-3 assumptions (to attack)
A1 P1 reproduces on T in the real dialog (None: every sheet unmarked; Min+hf: top missing).
A2 z-index cannot lift the fixed bars above the Fullscreen API's top layer.
A3 the cheap route (headless page.pdf) can enter the real Fullscreen API state (else a CI witness can only show .cf-max).
A4 (b) exiting fullscreen on beforeprint re-lays out before Chromium prints (Ctrl+P and window.print()).
A5 (c) `:fullscreen{display:none}` in print removes the top-layer box AND its ::backdrop; the rest prints as at rest.
A6 (a) the marking carried inside the fullscreen element prints on every sheet.
## log
- 07:27Z A1 HOLDS (red on T, real dialog, my copy of HOT-V1's drv2.py/ana.py, server on a tracked-file copy of T):
  `T-fs-None n 12 nt 1..12 nb 1..12` · `T-fs-MinHfOn nt 1..12` · `T-fs-Default nt - nb -` · `T-fskey-None nt 1..12 nb 1..12`.
  NB the ⤢ button's title is stripped at runtime (callout code): selector `.cf-frame button.cf-btn:has-text('⤢')`.
- A3 HOLDS: headless chrome_kwargs enters the REAL Fullscreen API (`fullscreenElement` true) and page.pdf at margin 0
  reproduces P1: `T fs n 12 nt 1..12 nb 1..12` (rest: `nt - nb -`). A CI witness is possible.
- Candidates, real dialog (runs None / Min+hf / Default / Ctrl+P None), all four marked for each of a, b, c:
  a (clones of the two bars inside the fs element): marked, but every sheet prints the fullscreen CHART (12 copies), not the page.
  b (beforeprint -> exitFullscreen): marked; sheets show the page AT REST with the chart (also on the first layout, Default).
  c (`:not(:root):fullscreen{display:none!important}` in print): marked; the page at rest WITHOUT that chart.
- A4 FELL as a guarantee: page.pdf fires beforeprint, b's exit lands AFTER afterprint (events before/after/fschange false):
  `vb fs n 12 nt 1..12 nb 1..12`. b is a race Chromium 158 loses on the printToPDF path, wins in the dialog (4/4).
- CHOICE: c (deterministic, every print path, CI-witnessable) + b (gives the chart back where it wins: real dialog).
  vbc in the dialog 7/7 marked: None, Min+hf, Default, Ctrl+P None, Ctrl+P Default, None+bg, Custom4 A4 landscape;
  sheet 2 = the page at rest with the chart (cmp-bc.png).
- guard (no userAgentData) + fullscreen, cheap route: base/vb/vc each n 1, 62 words (the fs element is under a hidden ancestor).
- class census: requestFullscreen/showModal/popover/<dialog> in src: ONLY chartframe.js (the one top-layer entry).
- 07:42Z module-reader premises (t2probe.py / t3probe.py on the module's OWN _edge_faults, cheap route):
  * the module's served session has NO schedule (keys []): no chart frame there -> a new fixture uploads
    tests/fixtures/test_projects/TP5_LongSpan_Synthetic.xml into a bare SessionState (as HOT-V1's srv.py does).
  * FELL: "_edge_faults sees a covered bar". Unfixed fullscreen bg0 gives ONLY 'under' faults (the bars' text is still in
    the PDF, painted OVER); .cf-max with z-index dropped (T2) gives the SAME kinds as the fixed tree. => add a COVERED
    check: a bar run painted over by a shape filled after it across its baseline. Measured: fs unfixed 24/24 covered,
    .cf-max T 0, .cf-max noZ 24/24 covered.
  * .cf-max on the fixed tree: 'under' top faults on every sheet = HOT-V1 N5 (pre-existing to my lane, unruled): the T2
    witness asserts every kind but 'under'.
  * T3: the bar's ground is a painted shape 1.59 em tall, full width ((15.8,35.2) top / (756.2,775.6) bottom on Letter).
    vRbot: 'summary is cited.' baseline 755.6, ground top 756.2 -> its glyph box reaches the ground; old window missed it
    (|755.6-770.2| = 14.6 > 12.24). T: 0 lines touch a ground (bg0 and bg1).
- 07:51Z BUILT (T): base.css rule F `:not(:root):fullscreen{display:none!important}` (+ rule Z comment, X1);
  chartframe.js `beforeprint` -> exitFs when this frame is fullscreen; module: _edge_faults gains a PAINTED-OVER check
  and the under-check also counts a line whose glyph box reaches the bar's own ground (_bar_box); W1 at_least=EDGE_PAGES
  (X2); new: fixture `charted` (TP5 uploaded), P1 witness [bg-off,bg-on], mFs twin, exit witness, mExit twin, T2 witness
  (.cf-max via Fullscreen API removed) + vZidx twin, T3 twin vRbot.
  RED (src unchanged, new tests): P1 witness bg-off `the top marking is painted over: 41 of its 41 glyph runs` + under;
  bg-on `illegible ... 1.1:1`; exit witness `wait_for_function: Timeout 5000ms` (run alone). T2 witness green on T (right).
  GREEN after fix: `8 passed, 72 deselected`.
  READER TEETH (copies scratch/HOT-FIX1/oldOver, oldUnder): over-check off -> `FAILED ...full_screen_chart_printed...`,
  `FAILED ...bars_below_a_maximised_chart...` (2 failed, 6 passed); ground-under off -> `FAILED
  ...a_line_inside_the_bottom_bar...` (1 failed, 7 passed).
  NB twins' route-handler asserts surface in the NEXT test (playwright) -> my twins also check their anchor on disk first.
- 07:52Z T1: wrote tests/guards/test_print_marking_ci_wiring.py (4 tests, std-lib text reader of ci.yml). Mutants via
  scratch/HOT-FIX1/mk_ci.sh (HOT-V1's ciNeeds/ciOneModule/ciNoSkipFail re-made from its mk_ci.sh + mine ciNoPipefail,
  ciDeselect, ciIf, ciContinue, ciNoChromium). Whole cui module running in background -> scratch/HOT-FIX1/gate/cui.log.
- 07:54Z whole cui module on T: `80 passed in 190.74s` (W1 now at_least=EDGE_PAGES: /help >= 10, onepager >= 2 hold on
  all 4 papers x 2 margins; widened reader: no new fault on any existing witness; every old twin still as asserted).
- T1 RED BY NAME (copies scratch/HOT-FIX1/ci-*; T: `4 passed`): ciNeeds -> test_the_print_job_is_in_checks_needs;
  ciOneModule, ciDeselect -> test_the_print_job_runs_both_print_modules_and_only_them; ciNoSkipFail, ciNoPipefail ->
  test_a_skipped_print_run_fails_the_job; ciIf, ciContinue, ciNoChromium -> test_the_print_job_installs_chromium_and_
  cannot_be_switched_off. Each `1 failed, 3 passed`.
- X2 RED/GREEN (EDGE_PAGES /help set to 99 in a copy): builder's module `1 passed` (floor unused); mine `AssertionError:
  (('/help', 'Letter', '0'), 'the page no longer prints several sheets', 26)`.
- X1: base.css rule Z comment and W10's docstring corrected to R-119's words (Q9 / ADR-0568 are the lead's).
- 07:56Z gate launched (53 files one per run + statics) -> scratch/HOT-FIX1/gate/summary.txt.
- LODESTAR: base.css / chartframe.js are NOT archive members (test_lodestar_pyz MEMBERS: v2 carries none of POLARIS's
  statics) -> no rebuild.
- 08:17Z GATE (53 files one per run, scratch/HOT-FIX1/gate/summary.txt): all rc=0 but tests/web/test_r10_performance_contract.py
  `1 failed, 21 passed` = test_panelkit_click_drives_a_performance_tile[jarvis] (ENV-ONLY, named in _COMMON-S16).
  cui 80 passed · guard 122 passed · ci_wiring 4 · precommit_blocklist 179 · lodestar_pyz 36 · audit tst 3 passed 9 xfailed ·
  airgap 5 · sec_hardening 9 · print_noprint 1 · ui_scale 2 · ui_chrome_controls 8 · ui_control_effect_census 59 · ...
  ruff check: All checks passed! · ruff format: 1487 files already formatted · mypy: no issues in 190 files · bandit rc=0.
  Not run: tests/installer/test_installers.py (HOT-V1 N9: wheel lockstep red until close-out). node --check chartframe.js ok.
- 08:20Z REAL DIALOG on the fixed tree (copy scratch/HOT-FIX1/fixed == T's src, cmp): F-fs-None, F-fs-MinHfOn, F-fs-Default,
  F-fskey-None, F-fskey-Default, F-fs-None-bg-jarvis, F-fs-Custom4-A4-land (n 15), F-rest-None, F-help-None (n 26): every one
  `nt - nb - under 0`; FU-fs-None (UNCLASSIFIED, unc reader) `n 12 nt - nb - other False`; guarded + fullscreen
  (noUAD) FG-fs-None == FG-rest-None: 1 sheet, two whole bars, notice 16w sha 57a196d4, under [].
- Scripting off cannot enter fullscreen (R-119): not tested.
- DONE. Return written 08:2xZ.
