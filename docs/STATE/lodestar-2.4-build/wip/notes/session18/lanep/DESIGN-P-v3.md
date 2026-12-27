# DESIGN-P v3 — lane P (print): every physical sheet LODESTAR prints carries the session's marking

Folder P-F2 (lane P round 2, STEP 2), Opus 5.5 — every agent of session 18 is Opus 5.5; Fable is spent until
2026-12-17 05:00Z, so ADR-0564's Fable verifiers are NOT met on this design (the lane's ADR says so in words).
Lead A184. A COMPLETE design (not a diff of v2): v2 (`DESIGN-P-v2.md`, ruled by R-100 Q2-Q12), its attack on today's
#738 (`ATTACK-P2.md`, P-A2) and R-168 folded in, every premise I build on RE-RUN by me in this container.

- **T** = `$B/wt/P`, detached at `ba09ff5` (= #738's head `35bb85e` + notes; no code change since). Read-only, untouched
  (`git status --porcelain` empty). Every seam below was found BY NAME on T (grep printed in `notes/P-F2.md`).
- **The v3 prototype** = `$B/scratch/P-F2/proto` (`cp -r T`, P-A2's v2 patch applied, then the v3 additions: the README,
  the pin moves, the test text); archive rebuilt in the copy: `wrote lodestar/LODESTAR.pyz (1,960,368 bytes, 60 members)`.
  **Patch: `$B/lanep/P-v3.patch`, applies to `ba09ff5`** (`git apply --check` clean; the `.pyz` is NOT in it — rebuild with
  `python tools/lodestar/build_lodestar.py` after applying).
- **Drivers** (mine, copies of P-A2's harness, not edits of it): `$B/scratch/P-F2/dlg3/run_ls3.py` (the REAL dialog;
  P-A2's `run_ls.py` + a real XTEST Ctrl+A, a triple-click, a text-box selection, and every sheet's TEXT), and
  `$B/scratch/P-F2/dlg3/pdfm3.py` (the CI-shaped route: P-A2's `pdfmatrix.py` + mutants served in memory + the N4
  EVENT witness + a JOINED strip reader). Copied for the lead beside P-A2's harness: `$B/lanep/dlg2/p-f2/`.
- **Harness proven red first** (re-run, `run_red.py`, the static page with two `position:fixed` bars): scroll 0 at None
  13 sheets, `sheets_no_bottom []`; scrolled 1400 px at None 13 sheets, `bottom_text [0 x 13]`, `sheets_no_bottom [1..13]`
  (Default the same, 14 sheets). Nothing below is read from a harness that has not been seen to fail.
- Machine: Chromium 158 (headless shell for the CI route; Chrome for Testing 158 headed under Xvfb for the real dialog,
  R-98 flags, a fresh profile per run); two other lanes' agents shared the four cores; no driver timeout occurred, no
  "Print preview failed." flake in my 21 dialog runs (the red proof 4, the selection batteries 17).

## 1. WHAT V3 STANDS ON — the premises, re-judged (QC-3: each attacked, the printed line beside it)

| # | premise | verdict | the printed line (run by me unless "carried") |
| --- | --- | --- | --- |
| P1 | `100vh` in print = the page area after the dialog's paper, margins and scale: one sheet = one slide | **SURVIVED** | CI route, proto: k3 (K = 3), the twin's deck (K = 2), example (K = 1) x 14 paper / scale cases = 42 of 42 `sheets == K`, 2 strips, 1 source line (joined reader); T: k3 7 sheets `[1,0,2,0,2,0,1]` on A5 etc. (section 6, W1). Real dialog on the proto: P-A2's 14 of 14 (carried) |
| P2 | margin boxes do not mark at Margins None | carried (POLARIS's ADR-0568 measured and fixed it); moot for LODESTAR (no margin boxes) | — |
| P3 | every LODESTAR print is bounded; a SCHEDULE's deck too | **SURVIVED** | the committed twin through the real upload door (`#lsFile`, Text9 "IPT/ SUB" lanes, Flag9 "Handoff" include -> K = 2): T 5 sheets `[1,0,2,0,1]` on A5 / Executive / B5 / Statement / Letter 120-130 / A4 110, 4 sheets `[1,1,1,1]` at Letter 106-110 / A4 103; proto 14 of 14 `sheets 2, mk [2,2]` (joined) |
| P4 | a class-keyed margin box goes stale | carried; moot (no margin boxes) | `render()` sets text and inline colours, never the class (read on T) |
| P5 | `printguard.js`'s brand rule is right for LODESTAR | carried (P-A2 re-ran it on the proto archive's member: 12 lists, 0 mismatches; `>= 0` mutant 1) + my mutant `mPG` | `mPG` (the class never added): every deck paper `lifted False`, 1 sheet, src 0 — the guard sheet instead of K sheets |
| P6 | non-Chromium (simulated): ONE marked sheet + the notice; follows the in-page switch | **SURVIVED** | proto: k3 / example / launch / empty studio -> 1 sheet, mk 2, notice 1, src 0, 3 lines, notice ink 18.48:1; after the flip umk 2, mk 0. T: k3 prints 3 sheets, no notice |
| P7 | scripting off: the guard sheet | **SURVIVED** (and see N4b) | proto, real Ctrl+P after a real Ctrl+A, scripting off: 1 sheet mk 2, the notice (example and k3) |
| P8 | Google's meta stops Chrome's translate offer; `translate="no"` alone does not | carried (markup unmoved; the operator saw it hold on Windows, R-131) | — |
| P9 | the pins that move are exactly v2's eleven | **FELL (incomplete)** — a TWELFTH assert moves, inside pin 8 | the pyz test's `assert all("/lodestar" in m or "/fonts/" in m for m in static)` ("LODESTAR's own") sat AFTER `len(MEMBERS) == 59`, so the census never reached it: with the count moved to 60 it fails (`pt-P-pyz-v2static.log`: `1 failed`, the AssertionError at that line). Section 8, pin 8b |
| P10 | `:has()` honoured in print | **SURVIVED** | proto lifted `/launch`, empty studio, empty Compare: 1 sheet mk 2, "nothing prints" 1, notice 0; mutant `mEmpty` -> mk 0 on all three |
| P11 | a real printer's Minimum | UNDECIDED (no printer) | — |
| P12 | Chrome / Edge stable = Chrome for Testing 158 | UNDECIDED (no binary) | — |
| P13 | Minimum marks every POLARIS sheet | carried (POLARIS) | — |
| P14 | the notice legible with tokens only | **SURVIVED** | 18.48:1 at 12 pt, strips 10.37:1 (CUI) / 5.48:1 (Unclassified) as printed, backgrounds off |
| N1 | ADR-0568's scroll clip reaches LODESTAR | **FELL as a premise: LODESTAR's document cannot scroll** | CI route, T and proto, every page (`/onepager` example / k3, `/launch`, Compare): `window.scrollTo(0,1400)` -> `[0,0]`. P-A2's 72 real-dialog runs whole at inner-scroller offsets and its forced-scroll positive control: carried |
| N2 | the Fullscreen API | MOOT (carried: 0 hits in LODESTAR's seven served scripts / sheets) | — |
| N3 | the browser's zoom changes the paper | carried: no effect (P-A2, real Ctrl+= x 4) | — |
| N4 | "Selection only" prints an unmarked sheet | **CONFIRMED and WIDENED** (section 2) | real dialog, T: a partial selection, a text box's selection, scripting off -> ONE BLANK UNMARKED sheet each |
| N5 | `printguard.js` as it is now is right for LODESTAR | **SURVIVED**, with one named no-op | brand rule: right (conservative); scroll block: a no-op (N1); selection block: closes N4 scripted (mutants `mSel`, `mSelAsync` red); listener order: printguard first (carried, P-A2) |
| N6 | LODESTAR loads neither `base.css` nor `app.css` | carried (P-A2's request census: 0 on T and the proto) | — |
| R-168 | Ctrl+A + "Selection only" prints no unmarked content on T (the lead's reading) | **SURVIVED its refutation attempt** | real dialog, T, a REAL Ctrl+A then a REAL Ctrl+P, the box ticked: example K = 1 -> 1 sheet, mk 2, only the two strips and "Source: example-list.xlsx · 6 items · generated 2026-09-30 by LODESTAR" (the slide NOT printed: its text is unselectable); k3 K = 3 -> 3 sheets, mk [2,2,2], strips + source line each, Default and None. Marked, no slide text, no unmarked sheet |

## 2. WHAT FELL OR GREW, AND HOW THE DESIGN CHANGES (recorded, not revised in silence)

1. **N1 — "the studio scrolls" FELL** (P-A2, re-run by me): LODESTAR's document never scrolls (`lodestar_studio.css`
   `html,body{height:100%}`, `.ls-root{height:100vh;overflow:hidden}`; the scroll lives in `.ls-main` / `.ls-rail`).
   So `printguard.js`'s ADR-0568 scroll block is a NO-OP on LODESTAR. The design does NOT claim ADR-0568's scroll fix
   for LODESTAR; it serves the file for its brand rule and its selection clear, and the ADR says the scroll block is a
   no-op here (Q-a). Every LODESTAR print shape is a fixed zone in a one-sheet document (K = 1), in-flow sheets
   (K >= 2) or the guard's in-flow sheet: nothing for a scroll to clip.
2. **N4 — "Selection only" is WIDER than one selection, and one shape stays open on the build.** Measured in the real
   dialog (a real selection, a real Ctrl+P, the box ticked when the dialog offered it; `sel-*.log`, `sel2-*.log`,
   `sel3-P.log`):

   | selection, then Ctrl+P | T (#738 today; main's 2.4.0 the same class, P-A2) | the v3 build (printguard served) |
   | --- | --- | --- |
   | Ctrl+A, scripted (K = 1, K = 3; Default, None) | box OFFERED -> MARKED sheets: strips + source line only, no slide | box NOT offered -> the whole deck, marked (example 1 sheet 170 words; k3 3 sheets ~300 words, mk 2 each) |
   | a rail sentence, triple-clicked, scripted | OFFERED -> 1 BLANK UNMARKED sheet (Chrome's header / footer only, 8 words) | NOT offered -> the slide, marked; selection 0 after |
   | the slide title's text box (`#lsTitle`), scripted | OFFERED -> 1 BLANK UNMARKED sheet | NOT offered -> the slide, marked (the box's selection was still there after the print: mechanism not measured; the event witness reads it collapsed INSIDE `beforeprint`) |
   | scripting OFF, Ctrl+A | OFFERED -> 1 BLANK UNMARKED sheet | OFFERED -> the GUARD sheet, MARKED + the notice (the guard is the only print-visible node and Ctrl+A reaches it) |
   | scripting OFF, a triple-clicked sentence | OFFERED -> 1 BLANK UNMARKED sheet | **OFFERED -> 1 BLANK UNMARKED sheet** (no script can clear it) |
   | scripting OFF, `#lsTitle`'s text (click + Ctrl+A in the box) | — | **OFFERED -> 1 BLANK UNMARKED sheet** |

   Content-free in every row (the print draws only selected nodes that are visible in print; on T those are the zone's
   strips and source line, the slide's text being unselectable; on the build with scripting off only the guard is
   visible in print, and it is `display:none` on screen, so only a select-all reaches it). The design closes every
   scripted row (served `printguard.js`); the **scripting-off partial selection stays a blank unmarked sheet** — the
   same shape ADR-0568 left UNVERIFIED for POLARIS, now MEASURED for LODESTAR. A candidate was examined and NOT built:
   `@media (scripting:none){user-select:none}` cannot stop a text box's selection (row 6 shows the box offered from a
   text box), so it cannot close the row; a DISCLOSED LIMIT in the ADR and the README (Q-g).
3. **v2 §6 witness 4 FELL AS WORDED** ("every recovered part equal to today's", Letter / A4 100 %): the deck's sheet is
   now the page area, so every line of a deck sheet moves (P-A2: the bottom strip's baseline 549.0 -> 577.5 pt on
   Letter, -> 561.0 on A4; the K = 1 zone unchanged). Restated: **the same words, in the same order, on the same K
   sheets** (Q-d).
4. **The one-line marking reader misreads a WRAPPED strip as unmarked** — not only at A6 200 % (P-A2) but at A6 150 %
   and A5 200 % too (`pm-P-a6.log`: one-line reader `[0,0,0]` on all three; the strip's text is on the sheet whole, in
   two lines). The witnesses read each strip by **joining the lines that lie inside its own colour band** (`pdfm3.py`
   `read()`): 42 of 42 deck cases and the a6 set read `["CUI","CUI"]` per sheet. A6 200 % stays IN the matrix (Q-e).
   A reader that joins can still fail: a strip whose second line falls OUTSIDE its band (cut) reads as a fragment.
5. **A TWELFTH pin assert** (P9 above): the pyz test's static census "LODESTAR's own". It moves BY NAME to "LODESTAR's
   own but for exactly one file of POLARIS's, `printguard.js`" — an exact list, not a loosened predicate (Q-h).
6. **v2's P3 "a schedule's deck UNVERIFIED" is MEASURED** (P-A2, re-run by me): the twin's K = 2 deck is red on T and
   green on the proto on every paper and scale; it becomes a P1 witness, Java-gated, and a skip of it on CI is a
   finding (R-85's rule) (Q-f).
7. **R-168's reading SURVIVED** its executed refutation (section 1): a select-all on T prints MARKED sheets carrying
   only the strips and the source line. The lead's "UNVERIFIED by execution" is settled for K = 1 and K = 3 on T and
   on the build; the verifier re-runs it (section 6, D7).
8. Stale numbers in v2: the archive is 1,960,368 bytes / 60 members on the proto (v2 said 1,853,505); v2's line numbers
   that moved are re-found by name in section 3.

Nothing measured overturns R-100's answers Q2-Q12; they are carried.

## 3. THE DESIGN, PRECISELY (every seam by name on T)

### 3.1 P1 — the deck's sheet is the page area (E-04-F1)
`src/schedule_forensics/web/static/lodestar_studio.css`, inside `@media print` (the block that opens with
`@page{size:landscape;margin:.4in}`): in the rule `.ls-print-page{height:7.3in;display:grid;…}` replace `height:7.3in;`
by `height:100vh;box-sizing:border-box;overflow:hidden;` — the grid `auto minmax(0,1fr) auto`, the breaks and the
ground unchanged (so R-32's anchors `SHEET_ROWS` / `PRINT_WRAP` in `test_lodestar_progress_page.py` stay). The comment
above it ("one landscape sheet on Letter and on A4: 7.3in fits both") is rewritten. The K = 1 zone (`.ls-print-zone`,
`position:fixed;inset:0`) and `body.ls-app .ls-root{position:fixed;inset:0;…}` (print) are NOT touched — the latter is
load-bearing for K = 1 (P-A2: removed, the slide prints three times; held by
`test_lodestar_studio_browser.py::test_mutation_a_frame_left_in_the_print_flow_prints_two_sheets`). No script change:
`lodestar_studio.js` `printPages()` already builds strip, host, source line, strip per slide; `paintMarks()` paints the
strips; `window.addEventListener("beforeprint", printPages)` / `("afterprint", noPrintPages)`.

### 3.2 No margin boxes in LODESTAR (R-100 Q2, carried)
No `@page` margin box and no named page. Every LODESTAR sheet carries its marking IN the flow: the deck's sheets, the
K = 1 zone, the guard's sheet. Reasons measured in v1 / v2 / ADR-0568 (they vanish at None; at None they overprint the
top strip's text layer; keyed on a class the in-page switch never updates, they go stale).

### 3.3 P2 — the guard (the operator's answer 1, R-77) and N4 (R-168)
- **Detection, one rule for both programs:** LODESTAR serves POLARIS's `web/static/printguard.js` UNCHANGED.
  `src/schedule_forensics/lodestar/server.py` `STATIC_ASSETS` gains `"printguard.js": "text/javascript; charset=utf-8"`
  (FIRST entry); the comment above it ("none of Polaris²'s") says this ONE file is shared (ADR-0543 amended, R-100 Q3).
  `tools/lodestar/build_lodestar.py` `static_assets()` reads the dict by `ast`: no list of its own to edit.
  `<script src="/static/printguard.js"></script>` is the FIRST script of `web/lodestar_shell.py` `_HEAD` (before
  `lodestar_view.js`) and of `web/lodestar_launch.py`'s head in `lodestar_launch_html()` (before `lodestar_view.js`).
- **What the served file does for LODESTAR** (its three blocks, each measured): (1) the brand rule — Chromium >= 131 in
  `navigator.userAgentData.brands` sets `html.sf-print-marks` (the guard's CSS keys on it; for LODESTAR the 131 floor is
  merely conservative); (2) "print from the top" — a NO-OP here (the window never scrolls; N1); (3) "no Selection only"
  — `getSelection().removeAllRanges()` on `beforeprint`: the dialog then does not offer the box (section 2), and the
  selection is not given back (a user-visible change the ADR names, R-168). Listener order (P-A2, carried): printguard's
  listeners first (first script in the head), `printPages` / `noPrintPages` after; on `afterprint` printguard's restore
  runs first and moves nothing. Its header comment speaks of POLARIS only: left UNTOUCHED (a POLARIS file; lane P
  changes none), LODESTAR's ADR says why LODESTAR loads it (Q-a, Q-b).
- **Markup:** `web/lodestar_shell.py` gains `print_guard(unclassified)` beside `mark_bar`, and two constants:
  `PRINT_GUARD_NOTICE` (= `web/chrome.py` `_PRINT_GUARD_NOTICE` word for word; a test holds them equal — R-100 Q4) and
  `PRINT_NOTHING` ("Nothing on this page prints. Load a list or a schedule, then print its slides." — the operator's
  words to change, R-100 Q5). It renders ONE body child, five elements, no id:
  `<div class=ls-print-guard data-no-i18n>` + bar + `<p class=ls-guard-notice>` + `<p class=ls-guard-empty>` + bar;
  each bar `<div class="ls-mark-bar ls-guard-mark" data-ls-mark style="background:{ground};color:{ink}">{text}</div>`
  (colours from `_MARKING_COLOURS`, text from `marking()`, server-rendered so a print with scripting off is marked;
  `data-ls-mark` so `render()` repaints it on the in-page switch — mutant `mMark` red without it). NO `cui-banner` class
  and NO `top` / `bottom` word on the guard's bars (the frame's own regexes in `test_lodestar_launch.py` still see
  exactly two). `frame()` renders it right after `.ls-root` (`…{overlays()}</div>{print_guard(unclassified)}{data}…`);
  `lodestar_launch_html()` after `.ls-root`'s closing `</div>` (import `print_guard` beside `mark_bar`).
  `lodestar_page()` goes through `frame()` (the upload-refusal page is guarded too). The stopped page
  (`stopped_page()`, no script) stays unguarded (R-100 Q9).
- **CSS** (appended to `lodestar_studio.css` after the print block; loaded by both studios and the launch page;
  TOKENS only — the colour census stays green):
  ```css
  .ls-print-guard,.ls-print-guard .ls-guard-empty{display:none}
  @media print{
    .ls-print-guard .ls-mark-bar{-webkit-print-color-adjust:exact;print-color-adjust:exact}
    .ls-print-guard .ls-guard-notice,.ls-print-guard .ls-guard-empty{margin:10mm 0;padding:4mm;
      font:700 12pt/1.4 var(--font-sans);text-align:center;color:var(--text-primary);
      background:var(--bg-panel);-webkit-print-color-adjust:exact;print-color-adjust:exact}
    html:not(.sf-print-marks) body>*:not(.ls-print-guard){display:none!important}
    html:not(.sf-print-marks) body>.ls-print-guard{display:block!important;visibility:visible!important;
      position:static!important}
    html:not(.sf-print-marks) body>.ls-print-guard *{visibility:visible!important}
    html:not(.sf-print-marks):not(#ls-print-guard) body>*:not(.ls-print-guard){display:none!important}
    html:not(.sf-print-marks):not(#ls-print-guard) body>.ls-print-guard{display:block!important}
    @layer ls-print-guard{
      html:not(.sf-print-marks) body>*:not(.ls-print-guard){display:none!important}
      html:not(.sf-print-marks) body>.ls-print-guard{display:block!important}
    }
    html.sf-print-marks body.ls-app:not(.ls-paged):not(:has(.ls-print-zone)) .ls-root{display:none!important}
    html.sf-print-marks body.ls-app:not(.ls-paged):not(:has(.ls-print-zone))>.ls-print-guard{
      display:block!important;visibility:visible!important}
    html.sf-print-marks body.ls-app:not(.ls-paged):not(:has(.ls-print-zone))>.ls-print-guard *{
      visibility:visible!important}
    html.sf-print-marks body.ls-app:not(.ls-paged):not(:has(.ls-print-zone))>.ls-print-guard .ls-guard-notice{display:none}
    html.sf-print-marks body.ls-app:not(.ls-paged):not(:has(.ls-print-zone))>.ls-print-guard .ls-guard-empty{display:block}
  }
  ```
  The hide rule and the force rule held three ways (unlayered; id-boosted; inside `@layer`) as R-70 / R-71 hold
  POLARIS's; the visibility force answers LODESTAR's own `body.ls-app *{visibility:hidden}` (print).

### 3.4 P2 — the sentences the guard makes false (R-97: corrected IN the change; default words, the operator's)
- `web/lodestar_studio.py` `_export_section()`: "… Print makes a page for each slide in Microsoft Edge or Google Chrome
  (another browser prints one page that says it cannot mark every page); a PDF saved from the Print dialog cannot be
  restored." (pinned by `test_lodestar_deck_studio.py` `NEW_FINE`).
- `web/static/lodestar_studio.js` palette: "Print every slide as PDF" -> "Print every slide (Edge or Chrome)".
- `lodestar/README.md`, the **Print** sentence of the export bullet (P3 owns it; the wording in the patch, OPERATOR'S
  WORDS TO CHANGE): each slide on a sheet of its own between its two strips, any paper / scale, Edge or Chrome; another
  browser or scripting off -> ONE sheet with the marking and a note; printing clears a selection so "Selection only" is
  not offered; the limits (Chromium only, Save as PDF; a printer's margins, Firefox, Safari not tried; A6 at 200 % with a
  very long Compare source line can cut the bottom strip). The scripting-off selection limit (section 2) is in the ADR;
  whether the README says it too is Q-g.

### 3.5 What prints, each case (Chromium 158 measured; others named)
| case | guard | prints |
| --- | --- | --- |
| Chromium 131+, scripting on, a deck K >= 2 (a list or a schedule) | lifted | K sheets, each: strip, slide, source line, strip — every paper, margin and scale measured |
| the same, K = 1 | lifted | 1 sheet (the fixed zone): strip, slide, source line, strip |
| the same, the launch page / an empty studio / an empty Compare | lifted | 1 sheet: two bars and "Nothing on this page prints…" (T: ONE UNMARKED sheet) |
| the same, text selected anywhere (Ctrl+A, a sentence, a text box) | lifted | the selection cleared on `beforeprint`, the box not offered: the whole print as above |
| no `Chromium` >= 131 brand (Firefox, Safari, Chromium < 131; simulated) | on | 1 sheet: marking, notice, marking; after the in-page switch the NEW marking |
| scripting off, nothing selected or Ctrl+A | on (no class) | the same ONE marked sheet |
| scripting off, a PARTIAL selection + "Selection only" ticked | on | **1 BLANK UNMARKED sheet** (Chrome's own header / footer only) — the disclosed limit |
| the stopped page | none | its own two bars around its few lines (unchanged) |

## 4. NAMED BOUNDS AND DISCLOSED LIMITS (the ADR says each; the README says the ones Q-g picks)
- **Scripting off + a partial selection + "Selection only"**: one blank, unmarked sheet (measured, section 2). No
  content can reach it. Not closable by script (none runs) or by `user-select` (a text box). LODESTAR 2.4.0 on `main`
  prints the same sheet in every selection row (R-168: no main hotfix).
- **A6 at 200 % with a Compare source at the names' cap** (two file names of `SOURCE_NAME_MAX` = 120 characters: a
  330-character line): RE-MEASURED (`longsrc.py`, the test module's own `_long_named` sessions, the joined reader): on
  the proto every Compare sheet reads `["CUI", "CONTROLLEDUNCLASSIFIED"]` — the top strip whole, the bottom strip's
  second line cut — at K = 3 AND at K = 1; the K = 1 Compare zone does the same ON T (pre-existing; lane P does not
  touch the zone). A6 150 / 100 %, A5 200 %, Statement 200 %, Letter 130 %: every strip whole. With an ordinary source
  (the Timeline's 175 characters), A6 200 / 150 % and A5 200 % print every strip whole (wrapped). R-100 Q8 (a README
  limit, not a build item) stands on this measurement; the sheet is still marked at the top.
- **E-12's "printed sheets == K"** holds where the guard is lifted; a guarded browser prints one sheet (R-100 Q10).
- The selection is not given back after a print (printguard's stated behaviour).

## 5. SUB-STAGES, FILES OWNED, AND WHICH OTHER LANES' FILES THEY TOUCH

| sub-stage | owns (on T, by name) | shared with lane R / DD (designed in parallel) |
| --- | --- | --- |
| **P1** the sheet (E-04-F1, E-02-F1) | `web/static/lodestar_studio.css` (the print block's `.ls-print-page` rule and its comment); `lodestar/LODESTAR.pyz` (rebuilt); `tests/lodestar/test_lodestar_progress_page.py` (the docstring of `test_a_source_line_longer_than_one_line_of_type_is_whole_on_every_sheet`, its A6 tightening, the `under-the-foot` comment); NEW `tests/lodestar/test_lodestar_print_sheets_browser.py` | `LODESTAR.pyz` (every lane rebuilds it: serialize, the lead rebuilds at carry-in). No R / DD hunk touches `lodestar_studio.css` or `test_lodestar_progress_page.py` (grep of `R-proto-v1.patch` and `DD-v2-on-ba09ff5.patch`) |
| **P2** the guard + the words | `lodestar_studio.css` (the guard block, appended); `web/lodestar_shell.py` (`_HEAD`, `print_guard`, `PRINT_GUARD_NOTICE`, `PRINT_NOTHING`, `frame()`'s one line); `web/lodestar_launch.py` (import, head, the guard after `.ls-root`); `lodestar/server.py` (`STATIC_ASSETS` + its comment ONLY); `web/lodestar_studio.py` (`_export_section()`'s one sentence ONLY); `web/static/lodestar_studio.js` (the palette label ONLY); `LODESTAR.pyz`; the pins of section 8; NEW `tests/lodestar/test_lodestar_print_guard_browser.py` | **`lodestar/server.py`**: lane R (`_json_body`, an import) and DD-b (`_dates`, `_studio`, `_preview`, `_get`, an import) edit OTHER functions — a three-way merge (R-92's precedent); **`web/lodestar_studio.py`**: lane R (`_headed_notices`, an import) and DD (`timeline_model`, `compare_model`, `page_model`, `_scrubber`, `main_region`, `studio_state`, an import) — P2 touches `_export_section` only; **`tests/lodestar/test_lodestar_pyz.py`** (P2 moves `MEMBERS`; R names it as a test it runs); `test_lodestar_server.py` (P2 moves `_STUDIO_SCRIPTS` / `_STATIC_PROBES`; R's tests are elsewhere in the file, by its design) |
| **P3** docs (Sonnet, anti-weakening) | the lane's ADR; `lodestar/README.md` (the export bullet's Print sentence + limits); `test_lodestar_page_hygiene.py` (the translate test's docstring only); HANDOFF / SESSION-LOG / LESSONS | **`lodestar/README.md`**: DD edits :14 and :95 (the data date), P3 the export bullet (~:105): different lines, a three-way merge |

`lodestar_shell.py`, `lodestar_launch.py`, `lodestar_studio.js` and `lodestar_studio.css`: no other lane in flight
touches them (by the two patches). The lead serializes the carry-ins of `server.py`, `lodestar_studio.py`,
`test_lodestar_pyz.py`, `README.md` and the archive.

## 6. THE WITNESSES — each RED on T, GREEN on the v3 prototype (printed lines)

**The oracle**: the PRINTED PDF, read by the repo's std-lib `_Paper` (`tests/web/test_cui_marking_every_sheet_browser.py`;
CI has no poppler), from `page.pdf()` at explicit landscape sizes and scales after `beforeprint` under print media; a
strip is read by JOINING the lines inside its own colour band (section 2 (4)). The marking strings come from
`htmlkit.CUI_MARKING` / `UNCLASSIFIED_MARKING`, never typed. The real dialog (headed, Xvfb) is scratch-only: each
verifier re-runs it (D1-D8 below); CI cannot open the dialog or "Selection only" (ADR-0568).

P1 (`test_lodestar_print_sheets_browser.py`, NEW):
- **W1** decks K = 3 (the 130-row list) and K = 2 (the twin `00_REFERENCE_INTAKE/mpp/Large_Test_File.mpp` through
  `#lsFile`, the page's fields form Text9 + Flag9; Java-gated like `test_lodestar_server.py`'s `_needs_java`, a skip on
  CI a finding) on Letter / A4 100, A5, Executive, B5, Statement, Letter 120 / 130, A4 110, Letter 106 / 110, A4 103,
  A6 100 / 200: `sheets == K`; every sheet two strips that read the marking (joined), ONE source line.
  RED on T (`pm-T-deck.log`): k3 A5 `sheets 7 mk [1,0,2,0,2,0,1]`, Letter 106 `sheets 6 mk [1,1,1,1,1,1]`, A6 200
  `sheets 14`; the twin A5 `sheets 5 mk [1,0,2,0,1]`, A4 103 `sheets 4 [1,1,1,1]`. GREEN on the proto: 42 of 42.
- **W2** the same on an UNCLASSIFIED session, on Compare, in the four views (regression guards; P-A2's `w2.py`: T 10 of 10
  BAD, proto 10 of 10 OK — carried). **Compare K = 3** (the test module's `_long_named("long")` pair): T 16 / 11 / 7 / 9 /
  10 / 7 sheets at A6 200 / 150 / 100, A5 200, Statement 200, Letter 130; the proto 3 sheets each, every strip whole
  but A6 200 % (the named bound, section 4). The Compare line starts "Prior:", not "Source:": the witness counts the
  page's own line (`LSStudio.state().source`), not a prefix.
- **W3** K = 1 on every case of W1 (the untouched zone): green before and after (`pm-*-deck.log` example: 14 of 14 both).
- **W4** Letter / A4 100 %: the same words, in the same order, on the same K sheets as T (P-A2 `w4.py`: equal) — not the
  geometry (section 2 (3)).
- **W5 (E-02-F1)** each strip READ on the paper: the marking as text, its ink >= 4.5:1 on its ground AS PRINTED with
  backgrounds OFF (`print_background=False`): proto 10.37:1 (CUI), 5.48:1 (Unclassified). RED as a test on T: no test reads
  it — the mutant `mInk` passes the existing print tests (P-A2: 6 + 9 passed) and reads 2.3:1 here.

P2 (`test_lodestar_print_guard_browser.py`, NEW):
- **W6** simulated non-Chromium (`delete Navigator.prototype.userAgentData` before any script): the deck K = 3, K = 1,
  Compare, the empty studio, `/launch` -> ONE sheet: first and last line the marking, the notice between, no task
  word, no source line; CUI and UNCLASSIFIED; after the in-page switch the NEW marking. RED on T (`pm-T-guard.log`):
  k3 `sheets 3`, notice [0,0,0]. GREEN: `sheets 1, mk [2], notice [1], src [0], lines [3]`; flipped `umk [2], mk [0]`.
- **W7** scripting off (Chromium, `java_script_enabled=False`): the studio and `/launch` print the guard sheet (real
  dialog proto: mk 2 + notice, carried from P-A2 and re-seen in `sel-P.log`'s scripting-off Ctrl+A rows).
- **W8** lifted, nothing to print (`/launch`, empty studio, empty Compare): ONE sheet, the marking twice, the "nothing
  prints" sentence once, no notice. RED on T: `sheets 1, mk [0], strips [0], lines [0]`. GREEN: `mk [2], empty [1], lines [3]`.
- **W9** the notice and the sentence legible: 18.48:1 at 12 pt, backgrounds off, four views (the print tokens are
  Bright in every view).
- **W10** `lodestar_shell.PRINT_GUARD_NOTICE == chrome._PRINT_GUARD_NOTICE`.
- **W11** `/static/printguard.js` served 200 and byte-identical to `src/…/static/printguard.js`; the archive member's
  sha256 == the file's (`_STATIC_PROBES` += it; the "none of Polaris²'s" 404s stay). RED on T: 404.
- **W12 (N4, R-168) the EVENT, CI-shaped**: on `/onepager` (example, k3), `/launch` and Compare, a real keyboard
  Control+A, then in ONE evaluate: the selection's length, `dispatchEvent(new Event('beforeprint'))`, the length again —
  inside must be 0; and `#lsTitle` filled and `select()`ed: `selectionStart == selectionEnd` inside `beforeprint`.
  RED on T (`pm-T-event.log`): 4297 -> 4297, 4408 -> 4408, 2197 -> 2197, 11392 -> 11392; `#lsTitle` [0,19] -> [0,19].
  GREEN on the proto: every page -> 0 (ranges 0); `#lsTitle` -> [0,0].

The headed battery (scratch; every verifier re-runs it on the BUILT archive; prove the harness red first with
`run_red.py`, re-run a timeout ALONE once, never read a "Print preview failed." run):
- **D1** W1's decks at A5 None / Minimum, Letter 130 None, A4 110 Default, Legal None, Letter 106 Default, A4 103 None
  (P-A2's `P-w11.json`). **D2** W6 / W8 / scripting off through a real Ctrl+P (`P-guard.json`). **D3** N1: K = 1 and
  K >= 2 at `.ls-main` 0 / middle / bottom, the rail at its bottom, Margins None / Minimum / Default (`P-n1-*.json`).
- **D7 (R-168's case)** a REAL Ctrl+A, a REAL Ctrl+P, "Selection only" ticked if offered, on K = 1 (example) and K = 3
  (k3), Letter Default and None, on T AND on the build: the paper read (`$B/lanep/dlg2/p-f2/sel-*.json`). Expected (as
  measured): T marked sheets, strips + source only; the build: box not offered, the whole deck marked.
- **D8** the other selection rows of section 2 (triple-click, `#lsTitle`, scripting off): the build's scripted rows
  marked; the scripting-off partial rows blank and unmarked (the disclosed limit — a verifier that finds one MARKED has
  found a change, not a pass).

## 7. THE MUTANTS — each RED by name (measured on the v3 prototype through the CI-shaped route, served in memory)

| mutant (served instead) | the witness that names it | printed |
| --- | --- | --- |
| `m7in`: `.ls-print-page{height:7.3in` | W1 | k3 A5 / Executive / B5 / Statement / Letter 120 / 130 / A4 110: `sheets 6, mk [1,0,1,0,1,0]` |
| `mInk`: no `print-color-adjust` on `.ls-print-page .ls-print-mark` | W5 | k3 Letter, backgrounds off: min ink **2.3:1** (on: 10.37) |
| `mInkZone` (the K = 1 zone's own `print-color-adjust`) | W5 on K = 1 | NOT RUN — `mInk` does not reach the zone (example stays 10.37): the builder adds this twin |
| `mPG`: printguard never adds `sf-print-marks` | W1 / W3 | every deck case `lifted False, sheets 1, src [0]` |
| `mHide`: the three hide rules emptied | W6 | non-Chromium k3 `sheets 4` (guard + 3 slides); example `mk [3], src [1]` on one sheet |
| `mVis`: the guard's descendants not forced visible | W6 / W7 | every guarded sheet `mk [0], strips [0], notice [0]` |
| `mEmpty`: the `:has()` nothing-to-print rules off | W8 | `/launch`, empty studio, empty Compare `mk [0]` |
| `mMark`: the guard's bars without `data-ls-mark` (python seam) | W6 (flip) | non-Chromium k3 after the switch `mk [2], umk [0]` — stale CUI |
| `mGuardInk`: no `print-color-adjust` on the guard's bars | W6 / W8 / W9 | `strips [0]`, ink **2.3:1** on every guarded and nothing-to-print sheet |
| `mSel`: printguard's `removeAllRanges()` gone | W12 | inside == before on all four pages; `#lsTitle` kept |
| `mSelAsync`: the clear deferred by `setTimeout 0` | W12 | inside == before on all four pages (ADR-0568's `selAsync`) |
| the id-boosted / layered hide copies removed one at a time under a hostile page rule | W6 | NOT RUN here (v2's ADR-0566-style twins): the builder writes and runs them |
| the brand floor `>= 130` / `>= 0` | P5 | carried (P-A2: `>= 0` -> 1 mismatch) |

## 8. THE PINS THAT MOVE, BY NAME (measured on the v3 prototype; each passes on T)
1. `tests/lodestar/test_lodestar_deck_studio.py::test_a_fitting_list_is_the_old_studio_plus_three_keys` — `NEW_FINE`
   follows the studio's sentence. Proto: the file `13 passed`.
2. `tests/lodestar/test_lodestar_launch.py::test_the_compliance_chrome_and_the_drawer_are_the_frames_own` —
   `page.count(CUI_MARKING) == 2` -> 4 and `UNCLASSIFIED_MARKING … == 2` -> 4 (the guard's bars carry the text); the two
   `re.findall` bar asserts do NOT move.
3. the same file, `test_every_asset_the_page_loads_is_served_from_the_package_and_nothing_remote` — `_LAUNCH_ASSETS`
   += `/static/printguard.js`. Proto: the file `5 passed`.
4-7. `tests/lodestar/test_lodestar_server.py::test_every_asset_the_pages_load_is_served_and_there_is_no_ai[4 params]` —
   `_STUDIO_SCRIPTS` gains `/static/printguard.js` FIRST. (+ `_STATIC_PROBES` gains it at 200: a NEW witness, W11, not a
   moved pin.) Proto: the file `197 passed`.
8. `tests/lodestar/test_lodestar_pyz.py::test_the_archive_holds_exactly_59_members_…` — `MEMBERS` +=
   `schedule_forensics/web/static/printguard.js` (after `lodestar_view.js`: the archive's own order), `len == 59` -> 60,
   and the test's NAME `…exactly_60_members…` (R-100 Q7).
   **8b (NEW in v3)** the same test's `assert all("/lodestar" in m or "/fonts/" in m for m in static)` -> `shared == [
   "schedule_forensics/web/static/printguard.js"]` (exactly one file of POLARIS's, by name). Proto: the file `36 passed`;
   the v2 line kept with only the count moved: `1 failed` at that assert.
9. the same file, `test_ls08_a_crlf_checkout_builds_the_identical_archive` — moves with `MEMBERS`, no edit of its own
   (in the 36).
10-11. `tests/lodestar/test_lodestar_deck_browser.py::test_one_slide_has_no_pager_and_the_old_dom[/onepager]` and
   `[/onepager-compare]` — `H_CENSUS` 594 -> 599, 878 -> 883 (the guard's five elements); ids (92, 99), their sha and
   the slide counts unchanged. Proto: the file `13 passed`.
12. `tests/lodestar/test_lodestar_progress_page.py::test_a_source_line_longer_than_one_line_of_type_is_whole_on_every_sheet`
   — TIGHTENED (not loosened): `if k == 1 or paper != "A6": assert _pdf_pages(page, paper) == k` -> always; its docstring's
   "a deck's sheet is 7.3 in high whatever the paper" corrected; and the `under-the-foot` comment of `CUTS`. RED on T
   with the tightened test (a copy of T, only that file changed): `2 failed, 2 passed` — `[deck]` and `[deck-of-a-pair]` (a Compare deck, K = 3) `AssertionError: A6 assert 7 == 3`. GREEN on the proto: `-k 'source_line_longer or source_line_cut'` `20 passed` (the `under-the-foot` mutant still named).
13. `tests/lodestar/test_lodestar_page_hygiene.py::test_every_page_opts_out_of_the_browsers_translation` — docstring
   only (the meta is the opt-out Chromium honours). Proto: the file `13 passed`.
The prototype's gate (the 14 changed files): `ruff check` "All checks passed!", `ruff format --check` "11 files
already formatted", `mypy src/` "Success: no issues found in 195 source files", `bandit -q -r src` exit 0,
`node --check lodestar_studio.js` OK; `git -C T apply --check P-v3.patch` clean.
Not moved, run on the proto: `test_lodestar_py310.py` `11 passed` (the archive under Python 3.10). P-A2's browser census of every other LODESTAR
module on the v2 proto (1097 passed, only pins 10-11 red) is carried: v3's src is v2's byte for byte.

## 9. WHAT STAYS UNVERIFIED
A physical printer (P11: Minimum = hardware margins; 4 x 6 in cards); Chrome / Edge stable, Firefox, Safari (P12; the
guard's lift there is ADR-0566's documentation + the simulation; `print-color-adjust`, `@layer`, `:has` in their print);
a pointer click on the dialog's options (select `change` events and checkbox clicks only); Executive / B5 / Statement /
A6 through the dialog (page.pdf only); a Compare DECK through the REAL dialog (measured on the CI route only);
why the dialog does not offer the box for a text-box selection that is still there after the print (measured: not
offered; mechanism not measured); the stopped page with many folders; Windows fonts; a real window manager (Xvfb only);
the translate offer (P8, carried).

## 10. RULINGS THE LEAD MUST MAKE (yes / no, one decision each, my default in brackets, the measured reason beside it)
R-100's Q2-Q12 are CARRIED (nothing measured overturns one).
- **Q-a** Does lane P's ADR state that the served `printguard.js`'s scroll block is a NO-OP for LODESTAR (its document
  cannot scroll) and that the file is loaded for its brand rule and its selection clear? **[YES]** — `scrollTo(0,1400)`
  -> `[0,0]` on every LODESTAR page (T and proto); P-A2's 72 dialog runs and its forced-scroll control whole.
- **Q-b** Is `printguard.js`'s header comment (POLARIS-only words) left UNTOUCHED, with a sentence in LODESTAR's ADR
  instead? **[YES]** — the comment is not false about POLARIS; editing it changes a POLARIS asset (the wheel; listed in
  `tests/web/test_axis_titles.py`), and lane P otherwise changes no POLARIS file.
- **Q-c** N4's witness = the EVENT in CI (W12: selection empty inside `beforeprint`'s own evaluate, Ctrl+A AND a text box)
  + the paper in the headed battery (D7, D8), as ADR-0568 does? **[YES]** — CI cannot open "Selection only"; W12 is red on
  T on four pages and on `mSel` / `mSelAsync`.
- **Q-d** v2's witness 4 restated to "the same words, in the same order, on the same K sheets" (not the geometry)?
  **[YES]** — the deck's geometry moves by design (549.0 -> 577.5 pt on Letter); words and K equal.
- **Q-e** The witness reader JOINS a strip's wrapped lines, and A6 200 % stays IN the matrix? **[YES]** — the one-line
  reader reads 0 at A6 150 / 200 % and A5 200 % where the strip is whole in two lines; joined: 2 per sheet everywhere.
- **Q-f** The twin's K = 2 schedule deck (Text9 / Flag9 through `#lsFile`) is a P1 witness, Java-gated, a skip on CI a
  finding? **[YES]** — red on T on 12 of 14 cases, green on 14 of 14.
- **Q-g** The scripting-off partial selection ("Selection only" -> one blank unmarked sheet, content-free) ships as a
  DISCLOSED LIMIT in the ADR, AND the README says it in one sentence? **[YES, ADR; YES, README]** — measured on the
  build (section 2); no script runs to clear it and `user-select` cannot stop a text box's selection (measured row 6).
- **Q-h** The pyz test's static census moves BY NAME to "LODESTAR's own but for exactly `printguard.js`" (an exact list),
  a twelfth moved assert inside pin 8? **[YES]** — v2's census never reached it (`1 failed` with only the count moved).
- **Q-i** The README's Print sentence and limits (the patch's text) are the operator's words to change at close-out,
  marked as such in the hand-off? **[YES]**
- **Q-j** The operator is told now, in plain words, that LODESTAR 2.4.0's "Selection only" prints a blank unmarked sheet
  (no schedule text), that 2.5.0 stops offering it — and that with scripting switched off it still can? **[YES]** — R-168
  orders the first half; the second is section 2's last two rows.

## 11. FOR THE OPERATOR (plain words; the lead decides when)
- "In LODESTAR 2.4.0, if you select text and choose 'Selection only' in Chrome's print box, it prints a blank page with
  no CUI marking (nothing of your schedule is on it). 2.5.0 clears the selection when you print, so that option is no
  longer offered — unless the browser's scripting is switched off. Don't use 'Selection only' with LODESTAR."
- "Do you ever print LODESTAR slides on very small paper (postcard, 4 x 6 in) at 200 %? With a very long Compare file
  name the bottom marking strip can be cut there. Yes or no?" (R-100 Q8's question, still unasked.)
