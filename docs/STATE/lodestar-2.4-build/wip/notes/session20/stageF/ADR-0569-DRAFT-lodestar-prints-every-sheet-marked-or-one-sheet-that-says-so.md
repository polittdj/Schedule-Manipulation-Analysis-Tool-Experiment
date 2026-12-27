# ADR-0569 — LODESTAR prints every slide on a sheet of its own between its two marking strips, or ONE marked sheet that says it cannot; the print guard is POLARIS's, served unchanged (lane P, LAW 1)

> DRAFT by STAGE-F-DRAFT (session 20, lead A186), 2026-12-18. Number 0569 = the next free number on #738's tree
> (`docs/adr/` holds 0568 as its highest; #738 adds no ADR file over `main`, `git diff --name-status origin/main HEAD --
> docs/adr` empty; 0558 / 0560 / 0561 / 0562 are claimed by open POLARIS PRs #748 / #751 / #752 / #753 and must not be
> reused). The lead renumbers if an umbrella 2.5.0 ADR takes a number first. Every figure below is copied from the RETURN
> named beside it; the drafter re-checked only the ones marked "(tree)".

**Status:** Accepted · **Date:** 2026-12-18 · **Extends:** ADR-0565 (every printed sheet carries the marking),
ADR-0566 (a browser that cannot mark every sheet prints one sheet that says so), ADR-0568 (every margin) ·
**Amends:** ADR-0543 ("LODESTAR no longer loads any of Polaris²'s sheets or scripts" — it now loads ONE:
`printguard.js`) · **Rulings:** R-77 (the operator's answer 1), R-100 Q2-Q12, R-168, R-169 (Q-a … Q-j), R-170, R-173,
R-181, R-182, R-186, R-187, R-189, R-191 · **Version:** LODESTAR {{LODESTAR_VERSION}} / package {{PKG_VERSION}}

## Context — the defects, measured on #738 before the lane

- **E-04-F1: a deck sheet was a fixed 7.3 in tall.** `lodestar_studio.css` printed `.ls-print-page{height:7.3in}`, so on
  any paper or scale other than Letter / A4 at 100 % a K-slide deck did not print K sheets with two strips each
  (DESIGN-P-v3 §1 P3, P-F2: the committed twin's K = 2 deck printed 5 sheets `[1,0,2,0,1]` on A5 / Executive / B5 /
  Statement / Letter 120-130 % / A4 110 %; the K = 3 list 7 sheets `[1,0,2,0,2,0,1]` on A5).
- **No print guard.** A browser LODESTAR cannot drive (no `Chromium` >= 131 brand; Firefox, Safari, simulated) printed the
  deck with no guarantee; the launch page, an empty studio and an empty Compare printed ONE UNMARKED sheet (DESIGN-P-v3
  §3.5, "T: ONE UNMARKED sheet").
- **N4 / R-168: "Selection only" printed a blank unmarked sheet** — on #738 and on `main`'s released LODESTAR "2.4.0":
  a triple-clicked rail sentence or a title box's selection, Ctrl+P, the box ticked -> 1 sheet, Chrome's own header /
  footer only (DESIGN-P-v3 §2 table, P-F2 / P-A2, real dialog). Content-free in every row measured.

## Decision

1. **The sheet is the page area** (`lodestar_studio.css`, inside `@media print`): `.ls-print-page{height:100vh;
   box-sizing:border-box;overflow:hidden}` replaces `height:7.3in`. The K = 1 fixed zone and the print-time
   `.ls-root{position:fixed}` are unchanged (the latter is load-bearing: removed, the slide prints three times).
2. **No `@page` margin boxes in LODESTAR** (R-100 Q2): every sheet carries its marking IN the flow — the deck's strips,
   the K = 1 zone, the guard's sheet.
3. **One detection rule for both programs:** LODESTAR serves POLARIS's `web/static/printguard.js` UNCHANGED, as the
   FIRST script of the studio frame's head and of the launch page's head (`lodestar/server.py` `STATIC_ASSETS` gains
   `"printguard.js"`; `web/lodestar_shell.py` `_HEAD`; `web/lodestar_launch.py`) (tree: server.py :214, lodestar_shell.py
   :65, lodestar_launch.py :179). For LODESTAR its three blocks do: (a) the brand rule (Chromium >= 131 sets
   `html.sf-print-marks`); (b) "print from the top" — a **no-op here**: LODESTAR's document cannot scroll (DESIGN-P-v3 N1:
   `scrollTo(0,1400)` -> `[0,0]` on every page); (c) the selection is cleared on `beforeprint`, so the dialog does not offer
   "Selection only" — and the selection is **not given back** (R-168).
4. **The guard sheet** (`web/lodestar_shell.py` `print_guard(unclassified)`): one body child, two server-rendered marking
   bars (`data-ls-mark`, so the in-page marking switch repaints them), `PRINT_GUARD_NOTICE` (= POLARIS's
   `_PRINT_GUARD_NOTICE` word for word; a test holds them equal) and `PRINT_NOTHING` (tree: lodestar_shell.py :109-113).
   Guard mode (no brand / scripting off) prints ONE sheet: marking, notice, marking. Lifted mode with nothing to print
   (launch, empty studio, empty Compare) prints ONE sheet: marking, "Nothing on this page prints…", marking. The stopped
   page stays unguarded (R-100 Q9).
5. **The guard's CSS is held three ways** (unlayered; id-boosted; inside `@layer`), as R-70 / R-71 hold POLARIS's, and —
   R-182, loop 3 — the guard's CHILDREN are forced too (`display` and `position:static`) in the same three copies, so the
   (0,0,1) page rules `body *{display:none!important}` and `body *{position:absolute!important;top:-300in!important}` can no
   longer blank it (P-FIX3: child plain (0,3,2), id (1,3,2); lifted element (0,5,2), lifted child (0,6,2) — recomputed by
   hand by P-RV3).
6. **CI gates it** (R-187, TEETH-CI): job `print-marking` (in `check`'s `needs`) runs POLARIS's two print modules AND
   LODESTAR's two (`tests/lodestar/test_lodestar_print_sheets_browser.py`, `tests/lodestar/test_lodestar_print_guard_browser.py`),
   carries the `browser` job's JDK step (the sheets module has one Java-gated test; a skip fails the job), and requires at
   least **411 PASSED** = 89 + 122 + 18 + 182, in ci.yml AND in `tests/guards/test_print_marking_ci_wiring.py`
   `MIN_PASSED` (tree: ci.yml :269, wiring test :61). Before lane P the job ran POLARIS's two modules at 211.
7. **Sentences made true in the same change** (R-97): `_export_section()`'s Print sentence, the palette's "Print every
   slide (Edge or Chrome)", `lodestar/README.md`'s Print bullet (tree: README :118-129). Default words, the operator's to
   change.

## What was measured (figures as the returns print them)

| Agent | Model | What |
| --- | --- | --- |
| P-B (builder) | Opus | W1-W5 (18) and W6-W12 (41) red on T, green after; 14 mutants red by name incl. mInkZone / mIdHide / mLayerHide; mPlainHide equivalent; 13 pins moved by name (R-173) |
| P-V1 (first verifier) | **Opus** (Fable spent: ADR-0564's Fable first verifier NOT met) | the built archive under python3.10 -I in the REAL dialog, 47 runs, 0 flakes, every sheet marked whole; D7 select-all not offered -> whole deck marked; the two scripting-off partial rows one blank unmarked sheet (the disclosed limit) (R-173) |
| P-FIX1 / P-RV1 | Sonnet / Opus | 24 hostile-display witnesses; vForceLayer / vForceId red by name; P-RV1: vForcePlain NOT equivalent (12 of 12 rows print one blank unmarked sheet under `body>*{position:absolute!important;top:-300in!important}`) (R-181) |
| P-FIX2 / P-RV2 | Sonnet / Opus | 18 position witnesses; vForcePlain / vPos red by name (12 behavioural each); P-RV2 PRODUCT-1: `body *{display:none!important}` / `body *{position:absolute…}` print ONE BLANK UNMARKED guard sheet on T — latent, ruled BUILD (R-182) |
| P-FIX3 / P-RV3 | Opus / Opus | the children's force; 67 of 67 new witnesses behavioural reds on the pre-fix tree ("the sheet reads ''"); 38 mutants of P-RV3's own mutator red by name, 2 equivalent with printed reasons; real dialog: pre-fix archive 5 of 5 hostile rows one blank unmarked sheet, fixed archive marked twice (R-186 / P-RV3 RETURN) |
| P-V2 (second verifier) | **Fable** | 0 PRODUCT; TEETH-CI, TEETH-2, TEXT-1/2/B, NOTES 1-6 (R-186) |
| P-FIX4 / P-RV4 | Sonnet / Opus | `print-marking` runs four modules: "411 passed in 483.58s" (P-FIX4), "411 passed in 477.96s" (P-RV4), 0 skipped, `--co` 89 / 122 / 18 / 182; the job's post-pytest script on "410 passed" exits 1; W13 (print-only witness) 12 witnesses + 12 twins; ci.yml mutants red by name (R-189) |
| A185's blind round 2 (duplicate) | Fable / Opus | lane P: 0 PRODUCT, floor 397 there vs 411 here — different TEETH-2 witnesses (R-190) |
| Lead (carry-in d02bbcb) | — | `git apply -3` clean; pyz 1,962,306 B / 60 members; 9 of 9 installers pin 163d1942; CI on d02bbcb 12 of 12 success at 02:48Z (R-191, R-192) |

## What fell (QC-3)

- **N1 "the studio scrolls"** FELL: LODESTAR's document never scrolls; the ADR does not claim ADR-0568's scroll fix for
  LODESTAR (DESIGN-P-v3 §2.1).
- **"Selection only" is one shape** FELL as worded: it is three shapes (Ctrl+A, a sentence, a text box) and one of them
  (scripting off, a partial selection) stays open (DESIGN-P-v3 §2.2; disclosed below).
- **v2's witness 4 "every recovered part equal to today's"** FELL as worded: the deck's sheet is now the page area, so
  every line of a deck sheet moves (bottom strip baseline 549.0 -> 577.5 pt on Letter). Restated: the same words, in the
  same order, on the same K sheets (Q-d).
- **The one-line marking reader** FELL: it reads a WRAPPED strip as unmarked (A6 150 %, A5 200 %, A6 200 %); the
  witnesses join the lines inside a strip's own band (Q-e).
- **"The pins that move are v2's eleven"** FELL: a twelfth (the pyz static census's "LODESTAR's own"), moved by name to an
  exact list naming `printguard.js` (Q-h).
- **R-168's reading** ("a select-all prints no unmarked content") SURVIVED its executed refutation (K = 1 and K = 3, T and
  the build).
- **"vForcePlain is equivalent"** (P-FIX1, on display only) FELL to P-RV1's position shapes (R-181).
- **"The guard is as strong as its POLARIS twin"** FELL to P-RV2's `body *` shapes (R-182): fixed in loop 3.

## DISCLOSED LIMITS (accepted, not built)

1. **Scripting off + a PARTIAL selection + "Selection only"** prints ONE BLANK UNMARKED sheet (Chrome's own header /
   footer only; nothing of the slide). No script can clear the selection; `@media (scripting:none){user-select:none}`
   cannot stop a text box's selection (DESIGN-P-v3 §2.2 row 6). In the README (tree :125-127).
2. **A selection made inside a slide-title box survives the print** (it is back after; the box is not offered): P-RV1
   NOTE-A, re-measured by P-V2. In the README (tree :123-124).
3. **A6 at 200 % with a very long Compare source line** can cut the bottom strip's second line (R-100 Q8; the operator
   does not print on postcard / 4x6 paper, R-170 "1. No"). In the README.
4. **The guard's "ONE sheet" is two sheets on A6 at 140 %+** (guard mode) / 150 %+ (nothing to print); at A6 150 % the
   nothing-to-print sheet's bottom strip is split across the break (P-V2 NOTE-1). Content-free.
5. **Where R-70's class stops** (P-RV2 NOTE-B, P-RV3 NOTE-1, P-V2 NOTE-2; POLARIS identical): a page print rule above the
   guard's specificity — `visibility:hidden!important` at higher specificity; (0,5,2)+ on the nothing-to-print sheet (six
   classes, no id, are enough) — or an `!important` (0,0,1)/(0,0,2) rule on a property the guard does not force
   (transform, margin, opacity, height + overflow, content-visibility, font-size 0, clip-path, filter, break-before/after)
   blanks or splits the guard's sheet. No LODESTAR page rule reaches any of them today; no deck text reaches paper in any.
6. **Measured in Chromium 158 only**, with Save as PDF and the real dialog under Xvfb; a printer's own margins (P11), Chrome
   / Edge stable (P12), real Firefox / Safari (non-Chromium simulated) were not tried. In the README.
7. **The POLARIS twin has no position force** (R-182 NOTE-1): `body>*{position:absolute!important;top:-300in!important}`
   blanks POLARIS's /help and /launch guard sheet. Latent; POLARIS's item after 2.5.0 (POLARIS is paused, R-142).
8. **ADR-0564's routing**: P-V1 (first verifier) ran on Opus (Fable spent until 2026-12-17 05:00Z); the second verifier
   P-V2 ran on Fable.

## Default words, the operator's to change

- `PRINT_NOTHING`: "Nothing on this page prints. Load a list or a schedule, then print its slides." (R-100 Q5)
- `_export_section()`: "… Print makes a page for each slide in Microsoft Edge or Google Chrome (another browser prints one
  page that says it cannot mark every page); a PDF saved from the Print dialog cannot be restored."
- The palette label "Print every slide (Edge or Chrome)".
- `lodestar/README.md`'s Print bullet and its limits (Q-i).
- (`PRINT_GUARD_NOTICE` is POLARIS's sentence, held equal by a test — changing it changes both programs.)

## POLARIS behaviour changes

None. `printguard.js` is served by LODESTAR UNCHANGED (its header comment, which speaks of POLARIS only, untouched —
Q-b). The `print-marking` job now also runs LODESTAR's two modules (CI only; ~8 min on the shared build box, P-FIX4 NOTE).

**Also in #738, the same class (R-151 / R-152, lane JOIN):** `static/base.css` (POLARIS's) splits ADR-0568's rule B ink
into ONE shared rule `body>.cui-banner,.cui-banner.op-print-mark{color:#000!important;background:#fff!important;
border:0!important;box-shadow:none!important}` so the One-Pager deck's strips print in the page banner's ink, black on
white, every theme. JOIN-RV (Opus): m1 -> the same 24 deck tests red by name; screen 0 CSS-caused differences (3 pages x
4 themes x 4 states); the real dialog 84 of 84 strips black on white over 19 runs. LODESTAR loads no `base.css`: no archive
member changes. NOTE: the bottom strip prints 1 px shorter (the theme's border removed). This is a POLARIS print change
reaching `main` with #738 — the lead decides whether it is its own ADR or a section here (R-151 says "its ADR (stage F)").

## Consequences

- LODESTAR.pyz gains one member (60): `printguard.js`. `tests/lodestar/test_lodestar_pyz.py`'s MEMBERS comment says
  exactly one of Polaris²'s static files (P-FIX4 TEXT-2).
- ADR-0568's HANDOFF sentence "job `print-marking` runs ONLY the two print modules … needs 211" now lives VERBATIM in
  HANDOFF-ARCHIVE.md :30 (ADR-0568's archived section) and is not edited there; the new HANDOFF says four modules / 411.
- Stage E backlog for this lane: STAGE-E-BACKLOG.md P-1 … P-8.

## UNVERIFIED

- GitHub's runner's need for the JDK step and the job's runtime there (P-RV4); real non-Chromium browsers; a real printer.
