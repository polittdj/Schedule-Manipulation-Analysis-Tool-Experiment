# ADR-0568 — Every printed sheet of a POLARIS page is marked at every print-dialog margin: fixed bars with room, printed from the top

**Status:** Accepted · **Date:** 2026-12-11 · **Extends:** ADR-0565 (every printed sheet carries the marking),
ADR-0566 (a browser that cannot mark every sheet prints one sheet that says so) · **Rulings:** R-100, R-104, R-116
(Q1-Q9), R-118, R-119, R-122, R-125, R-128, R-136 (Law 1) · **Version:** 1.0.319

## Context — the defect, measured on `main` (v1.0.318) in Chromium's REAL print dialog

ADR-0565 marked sheets 2..n-1 with `@page` margin boxes and left one line UNVERIFIED: "the real dialog's 'None'".
Lane P's design for LODESTAR measured it (R-100, the full Chromium 158 headed under Xvfb, the dialog driven through
its own controls): at **Margins: None** the margin boxes are placed off the paper (the top line at y = -3.2 pt, no
bottom line), so **sheets 2..n-1 of every multi-sheet POLARIS page print with no marking** — `/help` on A4 sheets
2-20 of 21, on Letter 2-22 of 23. The hotfix's builder re-measured it red on `main` before building (HOT-B: the
cheap route `help-L-0 23, no_top 2..23`; the real dialog `main-help-L-None 23, no_top 2..23`), and the first verifier
with its own reader (HOT-V1, batch B2): red at None, at Minimum with "Headers and footers" off, at Custom 4, on
Letter / A5 / Legal landscape, at Size 90 % and 175 %, in an UNCLASSIFIED session; at **Minimum with "Headers and
footers" ON** `main` loses the TOP marking on sheets 2..24 of 24 (HOT-V1 N3). "Default" was marked by the margin boxes.

The attacks and the verifiers then found four more page states in which a sheet printed unmarked, each measured in
the real dialog:

| State | Measured | Where |
| --- | --- | --- |
| **The screen's Size menu above 100 %** (`theme.js` zooms the root) | the remedy without rule Z: the one-line bar ran past the sheet's right edge at Size 175 % and lost "CUI" on every sheet (`v4-z175-help-L-None n 43 nt 1..43 nb 1..43`) AND on ADR-0566's guarded sheet (`… INFORMATION • C`), where `main`'s in-flow bar wraps and is whole — a regression the design would have created. `main`'s own 175 % print already cut 2,037 of `/help`'s 5,912 words at the right edge, and #738's deck at 175 % printed 6 sheets, 2 / 4 / 6 blank and unmarked | ATTACK-H2 finding Z; DESIGN-H-v3 §1 |
| **A chart in full screen** (the chart frame's "⤢" control: the Fullscreen API's top layer, painted above every z-index) | at None every sheet unmarked: `T-fs-analysis-None n 12 nt 1..12 nb 1..12` (window.print and Ctrl+P); at Minimum + hf on the top missing; Default marked. `main` the same (`M-fs-analysis-None n 11`, every sheet) | HOT-V1 P1 |
| **A page scrolled down at print time** | at None Chromium clips the fixed layer at the foot of every sheet by a band that grows with the page's scroll offset (20 px ~10 pt; 100 px or more takes the bottom bar): `/analysis` at rest, Size 100 %, scrolled 1380 px, lost the bottom line on 12 of 12 sheets; the top band is never clipped; Default not affected. `/help` scrolled was NOT clipped — what triggers the clip on one page and not another is not measured. First seen as "full screen at Size 125-175 %" (RP1), whose only real cause was the scroll the driver made to reach the button | HOT-RV1 RP1; HOT-FIX1B; HOT-RV1B; R-125 |
| **"Selection only"** in the dialog (offered through Ctrl+P / the browser menu when text is selected) | the selected text printed with no marking: `n 2`, every sheet unmarked, at None and Default; also on `main`. A selection inside a text box (`/analysis`'s find box) offers the box too: `n 1`, unmarked | HOT-V2 S1; HOT-FIX2 |

R-104 set the acceptance lines: EVERY physical sheet of every POLARIS page marked at Default, None, Minimum and
Custom, every paper and scale measured, portrait and landscape, "Background graphics" off, "Headers and footers" on
or off; no content row covered; ADR-0566's guard still one marked sheet (and with scripting off); POLARIS²'s and the
One-Pager deck's own print rules hold; nothing of a schedule added; the CSP unchanged; a witness RED on `main` that
CI can run. R-119 made a page state the product offers (full screen) a page; R-125 and R-128 the scroll and the
selection.

## Decision

**`static/base.css`, inside ADR-0565's `@media print` block**, after its kept `.cui-banner` rule:

| Rule | CSS | Why (measured) |
| --- | --- | --- |
| **H** | `#sysmonDock{display:none!important}` | the telemetry dock is the one other fixed box in the bottom band: hidden, nothing shares the bars' bands and no machine figure reaches the paper (Q2; ADR-0565's "Deliberately NOT done" item). Twin mH: HUD glyphs under the bottom bar |
| **F** | `:not(:root):fullscreen{display:none!important}` | a full-screen chart (top layer) covered both bars on every sheet; it does not print, the page prints as at rest — the LAW 1 guarantee for P1 |
| **Z** | `html{zoom:1!important}` | the screen's Size (`theme.js`'s inline root zoom) never reaches the paper; the print is the 100 % print (Q9) |
| **B** | `body>.cui-banner{position:fixed!important;left:0;right:0;margin:0!important;z-index:2147483000;font:700 2vw/1.25 system-ui,…;letter-spacing:.12em;padding:.35vw 1vw;white-space:nowrap;color:#000!important;background:#fff!important;border:0!important;box-shadow:none!important}` | a fixed box is painted on every sheet at every margin; 2 % of the page area's width on any paper, scale or margin; black on white in every theme, with or without background graphics; above every other fixed box (twin vZidx: a `.cf-max` chart printed every sheet unmarked without the z-index) |
| **T / U** | `…:not(.bottom){top:2.6vw}` / `….bottom{bottom:2.6vw}` | off the paper's edge (twin mInset: 2.4 pt from the edge) |
| **R** | `body:not(.op-paged){box-decoration-break:clone;padding-top:7vw!important;padding-bottom:7vw!important}` | the bars' room on every sheet: without `clone` the padding is at the first sheet only and content ran under the top bar from sheet 2 (twins mR / mClone); #738's paged deck lays out its own sheets and is left alone (Q3) |

**`static/base.css`, inside ADR-0566's `@media print` block**, before `@layer sf-print-guard`: **G**
`html:not(.sf-print-marks) body>.cui-banner{position:relative!important;top:auto;bottom:auto;margin:2.6vw 0!important}`
— on the guarded sheet the bars stay in the flow as ADR-0566 measured them, above and below the notice (left fixed,
the top bar covered the notice's first line on a landscape sheet of the paged deck: twin mG) (Q8).

**`static/chartframe.js`:** on `beforeprint`, a chart in full screen leaves it (R-119 candidate b, chosen WITH rule F).
Measured (HOT-FIX1): (a) bars cloned into the full-screen element marked every sheet but printed the chart on every
sheet; (b) the exit alone is a RACE — in the real dialog the exit lands before the layout and the chart comes back
to the page, through `page.pdf` it lands after `afterprint` and every sheet printed unmarked; (c) rule F alone marked
every path but the chart was missing. c + b: rule F holds the marking on every path; the exit gives the chart back
where the browser lays the print out after it (the dialog: window.print() and Ctrl+P). A user-visible change: the
chart is out of full screen after the print (HOT-RV1's NOTE).

**`static/printguard.js`** (ADR-0566's file), two more synchronous blocks, each in its own `try`:
- **print from the top** (R-125): on `beforeprint` remember the scroll offset and scroll to 0,0 (`behavior:"instant"`);
  on `afterprint` scroll back. Measured clean in the real dialog: R-122's matrix 32 of 32 and 12 more cases
  (HOT-FIX1B), 23 runs with two readers (HOT-RV1C); the scroll is given back after the print; the guard and
  scripting-off still print one sheet. With scripting off nothing scrolls — moot: the guard then prints ONE sheet.
- **clear the selection** (R-128): on `beforeprint` `getSelection().removeAllRanges()`. The dialog then does not
  offer "Selection only" and the whole page prints marked (HOT-FIX2: `/help` None 26 sheets, Default 37, the text box
  12, a selection on a page scrolled 1380 px at A4 Minimum + hf 11, a mouse-drag selection 26, window.print 26 —
  every sheet marked; HOT-RV2 re-ran it). The selection is not given back after the print (said in the file).

**CI — a job `print-marking` in `check`'s `needs`** (R-116 Q4, in this pull request): it installs as the `browser`
job does (checkout, setup-python 3.11, `pip install -e '.[dev,browser]'`, `playwright install --with-deps chromium`)
and runs ONLY the two print modules (`tests/web/test_cui_marking_every_sheet_browser.py`,
`tests/web/test_print_guard_non_chromium_browser.py`) under `set -o pipefail`; a skip FAILS it (both modules skip
without playwright), and pytest's own summary line must count at least **211 PASSED** (R-122 T-ci: `--co` on the
line or in `PYTEST_ADDOPTS`, or a skip check that never matches, ran no test and passed). The floor was 202 at R-122,
205 when the scroll witnesses were carried in (R-125), 211 at R-128 (cui 89 + guard 122). **The floor must move
whenever the two modules gain tests** — `MIN_PASSED` in the wiring guard and the number in `ci.yml` together.
`tests/guards/test_print_marking_ci_wiring.py` (10 tests) holds the wiring: the job in `check`'s `needs`; exactly the
two modules, nothing deselected; the skip check and the PASSED floor, run under bash on real pytest output; no
collect-only option and no `PYTEST_ADDOPTS`; **no `if:`, `shell:`, `defaults:`, `needs:` or `continue-on-error` on the
job or any of its steps, no `if:` on `check`, no workflow-level `defaults:`** (R-128, N-ci1).

**What `check`'s needs buy, exactly (HOT-V2 N-ci1, settled by GitHub's own documentation, not by a live run):** a red
`print-marking` leaves `check` SKIPPED, never green; and "A job that is skipped will report its status as Success. It
will not prevent a pull request from merging, even if it is a required check." `check` is the only required context
of `main`'s ruleset (measured by HOT-V2 through the API). So GitHub alone does NOT refuse the merge over a red sheet:
**the merge waits on the lead reading every context (ADR-0564).** This is pre-existing for every job in `check`'s
needs. R-128 forbade any `if:` on `check` (an `if: always()` there would RUN it and pass it whatever `print-marking`
did); the standard remedy for the skipped-is-success behaviour (`check` with `if: always()` and a step that fails
unless every need succeeded) is therefore NOT built here.

**`.claude/skills/session-close/SKILL.md` §8** (R-118, the lead's edit): the check list says **twelve** contexts on
an installer PR (ten otherwise), lists `print marking (Law 1, every sheet)`, and `check` needs `print-marking`;
`tests/audit/test_audit_20260923_tst.py::test_a0923_tst_004_session_close_check_set_is_the_workflows` pins it to the
workflows (red with the new job before the edit, green after).

## The rulings Q1-Q9 (R-116)

- **Q1 YES** — ADR-0565's margin boxes stay beside the bars: at Default / Minimum + hf / Custom the marking prints
  twice per edge.
- **Q2 YES** — the telemetry HUD does not print (rule H).
- **Q3 YES** — the bars' room is scoped `body:not(.op-paged)` on `main` (a class only #738 brings).
- **Q4 YES, in this pull request** — the `print-marking` job in `check`'s needs (above).
- **Q5 YES** — `2vw` type, `2.6vw` inset, `7vw` room; measured at Size 90-175 % too, with Z.
- **Q6 YES** — the split: CI runs the faithful simulation; the headed real dialog runs on the build machine only, re-run
  by each verifier (below).
- **Q7 YES, as a DISCLOSED limit** (a full R-70-style force is its own later item), in its corrected words (R-128
  X-q7a / X-q7b, HOT-FIX2 from HOT-V2's 52 measured shapes, two readers): `position:fixed!important` holds ONE shape —
  an unlayered type-only `position` rule. It does NOT hold: a layered `position` rule; a later same-specificity or a
  more specific `!important` rule (e.g. `:root{zoom:1.75!important}`); a rule on the bars that hides, un-fixes, moves,
  clips or shrinks them (`display`, `visibility`, `opacity`, `transform`, `translate`, `scale`, `zoom`, `clip-path`,
  `filter`, `mask-image`, `content-visibility`, `contain`, `top`/`bottom:auto`, `left:200vw`, `height:0` or
  `max-width:0` with `overflow:hidden`, `text-indent`, `-webkit-text-fill-color:transparent`, `letter-spacing`, an
  `!important` `font-size` that shrinks them); a rule that hides them by another selector (`body>*{display:none}`,
  `[data-no-i18n]{display:none}`); a rule that makes BODY or HTML their containing block (`transform`, `filter`,
  `perspective`, `backdrop-filter`, `contain:layout|paint`, `will-change` on body) — the bars then print once or not
  at all; a later `!important` body `padding:0` (content under the bars); `html,body{height:100%;overflow:hidden}`
  (one sheet). `will-change` on the BARS themselves holds (HOT-V2). **None of these is shipped** (HOT-V2's computed
  census, 36 pages x 4 themes); the shipped root zoom is held by Z.
- **Q8 YES** — rule G lives in ADR-0566's block and amends ADR-0566.
- **Q9 YES** — print ignores the screen's Size menu. **What rule Z costs, measured (R-119 Z1 / Z2):** the paper is the
  100 % print, but (Z2) what a SCRIPT drew at the screen's Size keeps it — the timeline headers' tick labels are drawn
  for the screen's width, so at Size 175 % the print carries fewer of them (real dialog: `/analysis` 68 letters of
  tick labels — `Jun`, `Jul`, `Qtr`, `June` —, `/path` 22); and (Z1) a page wider than the sheet at 100 % needs the
  print dialog's **Scale**, not the Size menu: `/standards` at Default printed 10 rows of its "Source" column at
  `main`'s Size 90 % that the 100 % print cuts at the right edge; the hotfix's Size 90 % print loses them; the dialog's
  own Scale 90 % gives exactly them back (HOT-V1 B6: `grep -c extracted` main@100 0, main@90 10, T@90 0, T dialog-Scale
  90 10). The same class on a second page (HOT-V2 N-z1b): `/sra`'s header "SCHEDULE DATES" prints cut to "SCHEDULE DA"
  at 100 % (and so in the hotfix's Size 90 % print), whole in `main`'s Size 90 % print. Q9's first reason ("the only
  print that keeps every word") was REFUTED by Z1 and is not repeated; the comment in `base.css` says the measured cost.

## Verification

- **Two print modules, red first on `main`.** `test_cui_marking_every_sheet_browser.py` (89 tests) and
  `test_print_guard_non_chromium_browser.py` (122) read the PAPER with ADR-0565's std-lib reader; the dialog's None is
  simulated by an injected `@page{margin:…!important}` on the default page and both named pages, the dialog's paper
  sizes, Size by `localStorage sf-scale`. New witnesses: every sheet at every margin (W1, with `EDGE_PAGES` floors);
  size at dialog scales (W3); landscape; legibility in four themes (W7); UNCLASSIFIED; Spanish; a type-only page rule
  (W9); the screen Size never reaches the paper (W10); the guarded sheet keeps the bars off the notice (W8) and ignores
  the screen Size (W11); a chart in full screen prints every sheet marked, and leaves full screen before the print; a
  maximised (`.cf-max`) chart prints under the marking; a scrolled page (and one scrolled 1 px) prints from its top,
  read in the SAME evaluate as the `beforeprint` dispatch; a selection, and one in a text box, is cleared before the
  print; the telemetry dock still shows on screen. On a `git archive` of `main`: all 30 first-pass cui witnesses red
  (HOT-B; HOT-V1 "42 failed, 30 passed"); W8 / W11 are twin witnesses, green on `main` by design.
- **Twins red by name**, in the suite and in copies: the design's ten (mR, mClone, mPx, mFix, mInset, mH, mInk, mImp,
  mZ, mG), vZidx, vRbot, mFs / mFsF and mExit / mExitF (full screen), mTopF / mBack, pgAsync / pgRaf / pgSmooth / pgSmall (the scroll),
  selNoClear / selAsync (the selection), vHscreen / vZscreen / vFscreen (the screen), and the CI-wiring mutants
  (ciNeeds, ciOneModule, ciNoSkipFail, rvCollectOnly, rvAddopts, rvGrepNever, cvStepIf, cvStepIfHashFiles,
  cvStepShell, cvJobDefaultsShell, cvPrintNeedsBrowser, cvCheckAlways, cvWfDefaultsShell) — each red by its own name
  (HOT-V1, HOT-FIX1, HOT-FIX1B, HOT-RV1B, HOT-RV1C, HOT-FIX2, HOT-RV2).
- **The real dialog, on the built tree** (full Chromium 158 headed under Xvfb, the ticket read back per run):
  HOT-V1 every sheet marked at Default / None / Minimum hf off and on / Custom 4 on Letter, A4, A5, Legal (also
  Tabloid, A3), landscape, Size 90 / 175 %, dialog Scale 50-200 %, CUI and UNCLASSIFIED; every HTML page at None (36
  routes loaded, 4 empty, 3 UNCLASSIFIED: 43 runs); 0 words of `main`'s Default print lost on 12 pages; the guard 15
  runs, one sheet, notice uncovered. HOT-V2 46 runs with its own reader (Tabloid, A3 and Legal landscape, A5 at 90 %,
  `/driving-path`, `/groups`, `/compare`, `/settings`, inner scrollers at their end). HOT-RV1C and HOT-RV2: the scroll
  and selection fixes, every sheet marked top and bottom. **The screen is unchanged** (HOT-V1: every computed
  property and box of every element, 37 cases, `main` vs the tree equal to `main` vs `main`).
- **Merge-ahead (R-104):** the trial merge into #738's head was clean and its deck and LODESTAR's pages printed
  pixel-equal (HOT-V1 at 4017fda6, HOT-V2 at f258dcdc); the close-out's own trial merge into #738's head daee665 is
  in SESSION-LOG's entry.
- **Who verified what (ADR-0564's routing NOT met on one step):** design and attacks Opus 5.5; builder Opus 5.5; the
  FIRST verifier **Fable 5.2** (HOT-V1); the SECOND verifier ran on **Opus 5.5** (HOT-V2) because Fable's weekly limit
  was spent at ~13:01Z on 2026-12-11 (R-128) — a LAW 1 stage's second verifier on Opus, named here; every fixer and
  re-verifier Opus 5.5.

## Consequences

- At every margin of Chromium's print dialog every sheet of a POLARIS page prints the session's marking top and
  bottom; at Default / Minimum + hf / Custom also ADR-0565's margin-box line (twice per edge, Q1).
- The telemetry dock no longer prints; the screen's Size no longer changes the printout (the dialog's Scale does);
  a full-screen chart leaves full screen when the page prints; a scrolled page prints from its top and is scrolled
  back; a text selection is cleared when the page prints and "Selection only" is not offered.
- **CI runs the simulation, never the dialog** (Q6). The injected-margin `page.pdf` route was measured faithful to
  the real dialog sheet for sheet in Chromium 158 for a page printed from its TOP (ATTACK-H2, H-D1). It is NOT a
  witness of three things: **`page.pdf` never shows the scroll clip** (R-125: page.pdf never clips), "Selection only"
  does not exist there, and the full-screen exit races it. So the scroll, selection and exit witnesses read the
  EVENT (the scroll offset and the selection inside `beforeprint`'s own evaluate; full screen left), and their paper
  is read only by the headed dialog battery on the build machine.
- **Chromium 158 only.** Every faithfulness and dialog measurement is Chromium 158 (Playwright 1.63.0's build 1243).
  `pyproject.toml` leaves playwright unpinned (`>=1.45,<2`); CI's `browser` job on 2026-12-10 installed Playwright
  1.65.3 and Chrome for Testing 159 (HOT-V2 N-pw): the simulation's faithfulness to the dialog there is UNVERIFIED.
  This PR's own first `print-marking` run (2026-12-11) installed Playwright 1.66.0 and Chrome for Testing 160:
  every positive witness passed there; two mutation twins had pinned Chromium 158's exact damage pattern. The
  bars twin now allows sheet 1's top as the one browser-decided cell (R-141); the scanline twin keeps its EXACT
  every-sheet claim on Chromium 158 and, on any other Chromium, a stated bound (sheet 1, at least three quarters
  of the sheets, one of the last two) — so on another Chromium a check that skipped only the last sheet would
  pass that twin (R-144; an independent review found the first, looser form let a half-reading check through).
- `printguard.js` now reads where the page is scrolled to and clears the selection before a print; it still sends
  nothing anywhere (ADR-0566's sentence "reads nothing of the page" is amended below).
- v1.0.319; the wheel and the nine installers rebuilt (`SF_MPXJ_REF` = 163d1942…, its `tools/mpxj` tree verified
  identical). LODESTAR is untouched: `base.css`, `chartframe.js` and `printguard.js` are not archive members on `main`
  or on #738 (`tools/lodestar/build_lodestar.py` / `src/schedule_forensics/lodestar/server.py`: no match).

## Deliberately NOT done, and still UNVERIFIED

- **Scripting OFF + "Selection only"**: not measured (the driver hung twice); with scripting off no script can clear
  a selection, so S1 is EXPECTED to stand there — a disclosed limit.
- **The scroll clip's trigger** (why `/analysis` clips and `/help` does not), a horizontal scroll, and other inner
  scrollers: not measured; the fix scrolls the page to 0,0 whatever the trigger.
- **The `.cf-max` fallback state**: every sheet marked, but the maximised frame's first line prints under the top bar
  (HOT-V1 N5; its witness excludes the under-check) — a covered line of an overlay, not a lost marking.
- **At None the margin-box line prints half cut at the top edge** (y -3.2..10.4) above the whole fixed bar (HOT-V1 N4,
  HOT-V2 N-halfbox), and `/driving-path` prints its sticky horizontal-scroll proxy as a scrollbar graphic under the
  bottom bar (HOT-V2 N-xscroll): both pre-existing on `main`, neither covers the marking.
- A physical printer (its Minimum; whether 2.6vw clears its unprintable band); Firefox, Safari, Edge, Windows fonts;
  any Chromium but 158; every page at every margin at every Size (the dialog census is None at Size 100 %); the CI
  job on a live runner; a live GitHub run of a red needed job (N-ci1 rests on GitHub's documentation).
- Full screen under a real window manager (measured under Xvfb only); the exit's race on slower machines (rule F holds
  the marking either way).
- `if: always()` on `check` (the remedy for N-ci1) — forbidden by R-128; the merge rests on the lead.
