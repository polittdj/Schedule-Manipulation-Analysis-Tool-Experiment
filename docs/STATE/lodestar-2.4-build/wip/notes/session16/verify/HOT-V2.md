# HOT-V2 — second verifier (Fable 5.2) of the POLARIS print hotfix, lead A182
Start 2026-12-11T12:37Z. T = wt/HOT (detached a6e81648 + 7 files M + tests/guards/test_print_marking_ci_wiring.py untracked). I edit no tracked file.
Read whole: _COMMON-S16, STAGE-RULES, lanes/HOT.md, DESIGN-H-v3, H-v3.patch, HOT-V1.md, every HOT-*-RETURN.md, the whole src / ci / skill diff of T.
Rulings read whole: R-100 (A181), R-101, R-104, R-112, R-116, R-118, R-119, R-122, R-125, R-126. The other rulings of A181 / A182 (LODESTAR lanes): headings only — NOT read whole (said so).
Scratch: scratch/HOT-V2/ (main/ = my own `git archive HEAD` of T = a6e81648; drv/ = my driver, reader, specs; out/ = PDFs).
Import proof: T -> .../wt/HOT/src/schedule_forensics/__init__.py ; main copy -> .../scratch/HOT-V2/main/src/schedule_forensics/__init__.py.
T's static sha1: base.css 539f12c4, printguard.js 4cb5d02b, chartframe.js 29cf677d; main's: 7ac2179d, 7be1fdf3, c0acffdf.
#738's head NOW: f258dcdc (V1 trial-merged 4017fda6; the JS files came after V1: the trial merge with them was never run — mine).

## Instruments
- DIALOG DRIVER `scratch/HOT-V2/drv/d2.py`: MINE, written after RE-READING H-A2's drvC.py (as V1 copied it: scratch/HOT-V1/drv/drv.py) and V1's drv2.py — the plumbing
  (full Chromium 1243 HEADED under xvfb-run, R-104's flags `--no-sandbox --disable-background-networking --disable-component-update --no-first-run`, CDP to chrome://print,
  the dialog's own selects / model, the ticket READ BACK) is theirs re-read; the page states (scroll by script or by a real wheel, a click, a selection, a script run on the page
  WHILE the dialog is open) and two more ticket settings ("Selection only", pages per sheet) are mine.
- READER `drv/r2.py`: MY OWN (poppler `pdftotext -bbox` word boxes, the marking's letters on one baseline whatever the word split; a 72 dpi raster: the line's box must hold
  ink, 3..97 % dark; `under` = another word's glyph core inside a bar's ground). Calibrated on V1's saved PDFs: `M-help-Letter-None n 23 nt 1..23 nb 1..23` (red),
  `M-help-Letter-Default n 32 nt - nb -` (8 pt boxes), `T-help-Letter-None n 26 nt - nb -`, `T-fs-analysis-None n 12 nt 1..12 nb 1..12` (V1's P1, red).
- SERVERS (drv/servers.sh; srv.py = H-A1's probe server, re-read): T cui :8941, T unc :8942, main cui :8943, T empty :8944. Served /static/base.css sha1: 539f12c4 = T's file on :8941/2/4; 7ac2179d = main's on :8943.
- Process: ONE dialog browser chain in the background; beside it only non-browser work (git, static readers, the CI-wiring mutants: sub-second pytest files).

## (4c) CI — what really blocks a merge (~12:42Z-12:48Z)
- MEASURED through the API (read-only): main is protected by ONE ruleset ("Protect main", id 28757277, active): deletion, non_fast_forward, pull_request (squash only), and
  required_status_checks = [{"context": "check", "integration_id": 15368}] — the ONLY required context is `check`. Classic branch protection: none (404).
- MEASURED: when a needed job fails or is cancelled, `check` concludes **skipped**, not failure: runs 2230 (1bd831ae) and 2212 (373495cb): "check completed skipped";
  the heads of open PRs 753, 752, 751, 748: `check=skipped` beside `test (3.11)=failure`. (All four are "dirty", so their mergeable_state says nothing about the rule.)
- NOT VERIFIABLE HERE (docs.github.com is outside this session's network; GraphQL is refused): what the ruleset does with a required context whose conclusion is
  `skipped`. From GitHub's documented behaviour as I know it (NOT re-read today): a skipped job "will report its status as Success" for a required check and does not block.
  If that holds, a RED `print-marking` (or test / floor / cui-guard / lodestar) leaves `check` skipped and the ruleset SATISFIED: Q4's "in check's needs, so it blocks
  a merge" would rest on the lead reading the twelve contexts (SKILL.md §8), not on GitHub. PRE-EXISTING for every job in needs. => N-ci1, lead ruling.
  What settles it: one draft PR with a deliberately red needed job and no conflict: read its merge box / `mergeable_state`. The fix if it holds: `check` gets
  `if: always()` and a step that fails unless every `needs.*.result` is `success` (and the wiring guard pins THAT).
- CI-WIRING MUTANTS, mine, none of them in the 12 the others ran (maker `scratch/HOT-V2/mut/mk_ci.py <name> <tree>`, runner `mut/run_ci.sh`: a copy of T's tracked tree,
  every test file that reads ci.yml, one per run; `mut/ci-summary.txt`). Control `ctl`: wiring 7 passed · audit 3 passed 2 skipped 7 xfailed (no .git in a copy) · pins 8 · resolver 5 · ledger 7.
  - **cvStepIf** (`if: ${{ false }}` on the pytest STEP): every file green as the control — SURVIVES. The guard forbids only a JOB-level `if:` (`\s{4}if:`); with a step-level one the
    job's one measuring step never runs and the job is green.
  - **cvStepIfHashFiles** (`if: hashFiles('no-such-file') != ''` on the step): SURVIVES (the same hole, a quieter spelling).
  - **cvStepShell** (`shell: 'true {0}'` on the step: the script is handed to /bin/true): SURVIVES.
  - **cvCheckAlways** (`if: always()` on `check`: it then runs its echo and passes whatever print-marking did): SURVIVES — the guard reads check's needs, not check's `if:`.
  The mutants' behaviour on a runner is GitHub's documented semantics, NOT run on a runner (UNVERIFIED there). => TEETH T-ci2 (LAW 1 wiring).

## (1) REAL DIALOG — battery A (26 runs, ~12:41Z-12:48Z; spec drv/runs-A.json; PDFs out/A/; my reader's lines A.read; ticket read back per run)
Where V1 did not go: V1's matrix was /help AT REST on the pre-fix tree; mine is OTHER pages, each SCROLLED at print time (the newest mechanism, R-125), half by Ctrl+P (XTEST).
T (the built tree), every one `nt - nb - under 0 other False`, and the scroll GIVEN BACK after the print (`after.sy` == the scroll before):
| run | ticket read back | sheets, bar |
| /analysis Letter None, scrolled 1380, Ctrl+P | None/Letter/100/port/hf off(n.a.)/bg off | 12, 12.24 pt |
| /sra A4 None, scrolled 900 | None/A4 | 20 |
| /performance A5 Minimum hf OFF, scrolled 600, Ctrl+P | Minimum/A5/hf0 | 16, 8.4 pt |
| /performance Legal Minimum hf ON, scrolled 2000 | Minimum/Legal/hf1 | 10 (+ the 8 pt boxes) |
| /standards Letter Custom 4 LANDSCAPE, scrolled 500 | Custom{4,4,4,4}/land | 13 |
| /sra Letter Default, Size 175 %, scrolled 1500 | Default | 6 (+ boxes) |
| /analysis A4 None, Size 90 %, scrolled 700, Ctrl+P | None/A4 | 11 |
| /analysis A5 None LANDSCAPE, Size 175 %, scrolled 3000 | None/A5/land | 21 |
| /analysis Letter None, Size 175 %, scrolled x 126 AND y 800, Ctrl+P | None | 12 (the horizontal scroll RV1C left UNVERIFIED: marked, given back) |
| /help Letter None, scrolled to the very END (20526), Ctrl+P | None | 26 |
| /evm Letter Custom {0,0,0,0}, scrolled 400 | Custom, cm all 0 | 5 — prints as Default does (10.65 pt bars + the boxes): Chromium does not take a custom 0 as "None". NOTE. |
| /ribbon Legal None, dialog Scale 175, scrolled 846 | None/sc175 | 4 |
| /scorecards A4 None LANDSCAPE, dialog Scale 90, scrolled 300 | None/sc90/land | 5 |
| /risks Letter None, apollo, Background graphics ON, scrolled 700 | None/bg1 | 6 |
| /forecast A5 None, jarvis, scrolled 500 | None/A5 | 9 |
| /launch (the boot screen) Letter None; and Minimum hf ON in daylight | | 1; 1 |
| UNCLASSIFIED: /sra Letter None scrolled 900 Ctrl+P · /analysis Legal Minimum hf off Size 175 % scrolled 2000 · /performance A5 Default landscape | | 22 · 9 · 47 — no CUI line on any sheet |
RED ON MAIN the same way (same driver, same reader): `M-an-L-None-s1380-key n 11 nt 1..11 nb 1..11` · `M-sra-A4-None-s900 n 20 nt 1..20 nb 1..20` ·
`M-perf-A5-MinHfOff-s600-key n 16 nt 2..16 nb 1..16` · `M-std-L-Custom4-land-s500 n 10 nt 2..10 nb 1..9` · `M-an-A4-None-z09-s700-key n 9 nt 1..8 nb 1..9`; control `M-launch-L-None n 1 nt - nb -` (one sheet: the in-flow bars).

## (3) THE GUARD (ADR-0566) in the real dialog on T — battery B part 1 (10 runs, ~12:49Z-12:52Z; my guarded reader drv/g2.py) — HOLDS
Where the others did not go: the page SCROLLED when the guarded print starts (scripting off cannot scroll back: a REAL mouse wheel, then Ctrl+P by XTEST; the simulation: by script).
Every run: ONE sheet; the two bars WHOLE and in the flow; the notice (16 words, sha 728dbeb5 in all ten) BETWEEN them; `under 0`; no other marking.
- non-Chromium simulation (userAgentData deleted, `marks False`): /analysis Letter None scrolled 1380, Size 100 %, portrait: bars `57.5..78.4 / 190.2..211.1`, notice y 115.5..153.3 ·
  the same at Size 175 % LANDSCAPE: `74.0..101.0 / 195.5..222.5`, notice 138.8..159.3 · /sra A5 Default Size 175 % scrolled 900: `71.8..83.4 / 195.5..207.1` + both 8 pt boxes whole ·
  /performance Legal Minimum hf ON landscape scrolled 600: `109.1..143.5 / 237.4..271.8` + the bottom box.
- scripting OFF (wheel, Ctrl+P): /analysis Letter None wheel 1500 portrait `57.5 / 190.2` and landscape `74.0 / 195.5` · /sra A4 Default wheel 900 `87.7 / 217.4` + boxes ·
  /help A5 None LANDSCAPE wheel 4000 `55.7..76.0 / 187.7..208.0`.
- UNCLASSIFIED: scripting off /performance Letter None wheel 800, and the simulation at Size 175 %: bars `57.5 / 190.2` whole, no CUI line.
(The bars' boxes equal V1's and RV1C's at-rest boxes to 0.1 pt: a scroll does not move the guarded sheet.)

## (1b) THE DIALOG'S OTHER SETTINGS AND PAGE STATES — battery B part 2 (11 runs, ~12:52Z-12:55Z)
- **FINDING S1 (PRODUCT, LAW 1; ALSO ON MAIN — not a regression): the dialog's "Selection only" prints sheets with NO marking.**
  /help, a selection of 41 table cells in the middle of the page (4188 characters), Ctrl+P, More settings -> "Selection only" (the model's `selectionOnly`, read back `sel1`):
  `S-help-sel-partial-None n 2 nt 1..2 nb 1..2` · `S-help-sel-partial-Default n 2 nt 1..2 nb 1..2` (no 8 pt margin-box line either: `pdftotext | grep -ci "controlled unclassified|CUI"` -> 0) ·
  main: `MS-help-sel-partial-Default n 2 nt 1..2 nb 1..2`. LOOKED AT (`scratch/HOT-V2/selpart-1.png`): the selected rows of the metric table, nothing at either edge.
  Mechanism (read off the paper, not from Chromium's source): the selection prints as a COPY that carries only what was selected, with its print styles inlined and NO stylesheet —
  so no @page margin box (the named page hangs on `:root:has(>body>.cui-banner…)`) and no fixed bar unless the bars themselves are in the selection.
  Select-ALL + "Selection only" at None (`S-an-sel-all-None n 9`): the bars ARE in the copy and print fixed on every sheet, but the body's room (rule R) is not: content prints UNDER them
  (`under 204`; on sheets 3 and 9 the table's rows run through the top bar's line — `selall-3.png`).
  R-104 line 1 says "in Chromium's real dialog EVERY physical sheet of every POLARIS page"; the dialog offers this box whenever the page holds a selection. Lead ruling.
- pages per sheet (the ticket's `pagesPerSheet`): 2-up /help `n 19` every sheet marked (the dialog turns Margins back to Default with it: ticket m0); 4-up /analysis scrolled 1380 `n 4`, every
  printed PAGE marked top and bottom (the 4th sheet holds one page: its marking is in that quarter), bars 5.3 pt at 4-up — the operator's own shrink. NOTE.
- a page scrolled by its URL's fragment (/help#m-started_late: scrollY 8018), Ctrl+P, None: `n 26 nt - nb -`, the scroll given back.
- a 480 px wide window (/analysis, the small-screen layout), scrolled 900, None: `n 12 nt - nb -`.
- an ⛶-enlarged panel (/evm, `.panel.is-big` = 1) at None `n 5` and Default `n 5`: `nt - nb - under 0`.
- **N-scroll (a boundary of R-125's fix, measured):** Ctrl+P with the page at its top, then the PAGE scrolls to 1380 while the dialog is open (my script on the page; under Ctrl+P a page's scripts
  keep running), then Margins -> None: `S-an-during-scroll-None n 12 nt - nb 1..12` — every bottom bar gone. The reset runs ONCE, on beforeprint; any scroll after it and before the last
  preview re-opens RP1. I found NO product path that scrolls then (the product's scrollers are click handlers; window.print() pauses the page; the dialog blocks input to the page) — NOTE, with the
  hardening it suggests: hold the page at its top UNTIL afterprint (a scroll listener while printing), not only at beforeprint.

## (6) THE TRIAL MERGE into #738's head AS IT IS NOW (12:53Z; printed ~12:55Z-13:00Z, battery D, 18 runs)
- #738's head: `git -C /home/user/wt/b738 rev-parse HEAD` = **f258dcdc** (V1 merged 4017fda6; and V1's merge predates chartframe.js / printguard.js / the wiring guard — FIX1 said "not re-run").
- Scratch clone `scratch/HOT-V2/mt` (`git clone --shared --no-checkout` of the repo; nothing of mine in a real worktree): T's `git diff HEAD --binary` (1324 lines) applied with
  `git apply --index` on a6e81648 + the untracked wiring guard, committed THERE (367e6819). `git merge-base` = a6e81648. `git merge-tree --write-tree 367e6819 f258dcdc` -> exit 0, tree 169b1b05: CLEAN.
  `git diff --stat f258dcdc 169b1b05`: exactly the 8 files (1433 insertions, 9 deletions).
- LODESTAR on #738 carries NONE of the three static files: `STATIC_ASSETS` (lodestar/server.py) and build_lodestar.py name no base.css / printguard.js / chartframe.js (grep: 0 lines);
  `/static/base.css` and `/static/printguard.js` answer 404 on both LODESTAR servers. No archive member changes at the merge (lane P, which would add printguard.js, is not built).
- Trees `m738/` = archive of 169b1b05, `b738/` = archive of f258dcdc. Servers (drv/servers2.sh; H-A1's srvP7.py / srvL.py re-read): POLARIS + the K = 3 deck :8945 merged / :8946 #738; LODESTAR :8947 merged / :8948 #738.
- REAL DIALOG, merged vs #738, every sheet rasterised at 72 dpi and hashed, the words as a multiset (drv/pxcmp.py):
  | page | None | Default |
  | POLARIS One-Pager deck (K = 3) | 3 / 3 sheets PIXELS SAME, 2281 = 2281 words | 3 / 3 PIXELS SAME, 2281 = 2281 |
  | LODESTAR /onepager (the studio; its print is the deck) | 3 / 3 PIXELS SAME, 2245 = 2245 | 3 / 3 PIXELS SAME |
  | LODESTAR /onepager-compare (no second list) | 1 / 1 PIXELS SAME — a BLANK sheet on both (0 dark pixels: #738's own; lane P) | — |
  | LODESTAR /launch | — | 1 / 1 PIXELS SAME — blank on both |
  The deck's own marks on every sheet, both trees: POLARIS `1.0..15.0 / 481.7..495.8`; LODESTAR `2.0..12.8 / 512.0..522.8`.
- Under the merge, the new script: the deck SCROLLED 600 + Ctrl+P at None = the at-rest print pixel for pixel (3 / 3), the scroll given back; deck on A5 None at Size 175 %: 3 sheets, marks `1.0 / 371.5` on each.
- The guard on the merged deck, scrolled: non-Chromium simulation, None, LANDSCAPE, scrolled 600: ONE sheet, bars `18.5..45.5 / 140.0..167.0` whole, the notice (16 words) at 83.3..103.8 between them, under 0;
  scripting off (wheel 600, Ctrl+P): bars `57.5..78.4 / 190.2..211.1`, notice between. (V1's boxes, to 0.1 pt.)
- The hotfix under the merge: `Pm-help-None-s3000-key n 26 nt - nb -` (scrolled 3000, Ctrl+P); #738's head alone: `Pb-help-None n 23 nt 2..23 nb 1..23` (the defect).

---
# HOT-V2 CONTINUED BY AN OPUS 5.5 AGENT (the Fable 5.2 agent above died ~13:01Z, mid-battery E). Start 13:02Z.
Everything ABOVE is the Fable agent's; its PDFs / logs / scripts in scratch/HOT-V2/ exist (same session, not a dead container) and I re-read
d2.py / chain.sh / servers*.sh / host.py / cscensus.py / mk_src.py WHOLE before using them. I did not re-run its batteries A, B, D; I cite them as its.
Battery E stopped after 3 of 21 runs (E.log: MS-help-sel-partial-None; PROBE-clear-sel-key / -winprint: a `beforeprint` handler that clears the
selection makes the dialog's "Selection only" UNAVAILABLE (`selAvail false`) — a measured candidate hardening for S1, for the lead).
Import proof (mine): T -> .../wt/HOT/src/schedule_forensics/__init__.py.
Servers re-started 13:03Z by drv/servers.sh (T cui :8941, T unc :8942, main cui :8943, T empty :8944), each 200 on /help.

## (Q7) THE HOSTILE PAGE-RULE CLASS, shape by shape, on T (cheap route: page.pdf margin 0 + @page margin 0 injected; the Fable agent's host.py,
re-read, first run by me 13:05Z; F/host.log; reader r2). 52 shapes, /help, Letter. HOLDS = every sheet marked top and bottom, under 0.
- The wording's OWN items, measured: layered `position:static!important` UN-MARKS (nt 2..26 nb 1..26) TRUE · later same-specificity
  `body>.cui-banner{position:static!important}` UN-MARKS TRUE · unlayered type-only `body>div{position:static!important}` HOLDS TRUE ·
  type-only display / visibility / opacity / transform / clip-path / filter / contain on the bars: UN-MARK, TRUE each · body zoom UN-MARKS TRUE ·
  page `html{zoom:1.75}` HOLDS (rule Z) TRUE.
  - "will-change" on the BARS: HOLDS (`will-change-type-bars n 26 nt - nb -`) — the wording's item is FALSE for the bars; TRUE only on body
    (`body-will-change nt 2..26 nb 1..26`). "font-size": a normal type rule HOLDS; `!important` shrinks the bar to 3.1 pt (still read as text) —
    "shrinks", not "un-marks".
- UN-MARK but are NOT in the wording's list (each an unlayered page rule; none needs a layer):
  the body / root as the fixed bars' containing block: `body{transform:translateZ(0)}` nt 2..26 nb 1..26 · `body{perspective:1px}` same ·
  `body{backdrop-filter:blur(0)}` same · `body{contain:layout}` / `paint` (n 32, nt 2..32 nb 1..31) · `html{transform:translateZ(0)}` same ·
  `body{filter:blur(0)}` / `html{filter:blur(0)}` nt 1..26 nb 1..26 — these need NO selector on the bars at all;
  a HIGHER-specificity !important rule: `:root{zoom:1.75!important}` n 43 nt 1..43 nb 1..43 (the wording names only "later same-specificity");
  on the bars: `top/bottom:auto!important` (nb 1..26, under 199) · `left:200vw!important` · `height:0;overflow:hidden` · `max-width:0;overflow:hidden` ·
  `-webkit-text-fill-color:transparent` · `text-indent:-9999px` · `content-visibility:hidden` · `mask-image` · `translate` · `scale:.05` ·
  `zoom:.05` · `letter-spacing:3em!important` · `body>*{display:none}` · `[data-no-i18n]{display:none}` (an attribute rule) ·
  `body:not(.op-paged){padding:0!important}` later (content under the bars, under 209) · `html,body{height:100%;overflow:hidden}` (ONE sheet).
- HOLD: `body>.cui-banner{position:static}` (normal) · layered normal position · `z-index:-1!important` · `color:#fff!important` ·
  `body{container-type:inline-size}` · `body{display:flex;flex-direction:column}` · `body{padding:0!important}` (type-only).
- NOT JUDGED (cheap-route artifact): `@page{size:A5 landscape}` (page.pdf fixes the paper; the dialog would change it).
- => TEXT X-q7a: base.css's comment "position is !important so that a page's own unlayered type-only rule cannot put them back in the flow" —
  an unlayered type-only rule on BODY or HTML (`body{transform}`, `perspective`, `backdrop-filter`, `contain`, `will-change`, `html{transform}`)
  takes the bars out of "every sheet" without touching them (sheet 1 top only). TRUE only of a `position` rule. And TEXT X-q7b: Q7's list
  (for ADR-0568) is incomplete (the containing-block class on body/html, higher-specificity !important, the shapes above) and wrong on
  "will-change" (bars). The class HEADING ("hides, un-fixes, shrinks or clips") covers them; the enumerated list does not. Whether any is
  SHIPPED: the computed census below.

## (Q7b) "NONE IS SHIPPED" — the computed census (the Fable agent's cscensus.py, re-read, first run by me 13:06Z; F/cscensus.log)
36 pages x 4 themes on T, print media emulated, 0 errors. <html> and <body>: transform / filter / backdrop-filter / contain / container-type /
will-change / perspective / zoom / content-visibility / opacity / columns ALL at their initial values on every page-theme (the 90 fingerprints
differ ONLY in height, and /launch's body is a flex box with overflow hidden: the boot screen, one sheet). The two bars' computed style is ONE
fingerprint everywhere (fixed, z 2147483000, black on white, nowrap, zoom 1). => "none is shipped" HOLDS for the containing-block class too.
position:fixed in print besides the bars: only `div.sf-sticky-xscroll` (z 40, bottom 0; app.css) on /driving-path in console + daylight —
an empty 1 px scroll proxy below the bars' z; NOTE (pre-existing; not looked at on paper).

## (4c+) the CI job's install = the browser job's: RE-READ by me — checkout v5.1.0 pin, setup-python 3.11 pin + pip cache, `pip install -e
'.[dev,browser]'`, `playwright install --with-deps chromium`: IDENTICAL lines (ci.yml print-marking vs browser). The browser job also runs the two
modules (its census is computed by tools/browser_modules.py) but is outside `needs`. N-ci1 (skipped `check` satisfies the ruleset?) — I tried
to settle it from history: the last 60 MERGED PRs' head commits all carry `check=success` and no failed check-run (F/checkscan.txt), so
history holds no case either way: STILL UNVERIFIED.

## (1c) battery F (13:09Z-13:16Z, the REAL dialog, d2.py re-read; the Fable agent's battery E spec minus its 3 done runs + my printguard mutants;
runs out/F/runs.jsonl, my read F.read2 (r2), T on :8941, main :8943, mutants :8949 / :8950 (drv/servers3.sh))
- a selection on the page but "Selection only" NOT ticked (window.print, /help, 4188 chars selected): `n 26 nt - nb -` — marked; S1 needs the box.
- a chart in full screen chosen as the LAST ⤢ of /analysis (the page then stands at 2609): None Ctrl+P `n 12 nt - nb -`, None window.print
  `n 12`, A4 Minimum hf ON Ctrl+P `n 11` + the boxes — all marked; full screen LEFT after the print (`after fs False`), the scroll given back.
- device scale factor 1.5 (`--force-device-scale-factor=1.5`, a HiDPI screen): /analysis None scrolled 1380 Ctrl+P `n 12 nt - nb -`;
  A5 LANDSCAPE None Size 175 % scrolled 900 `n 21 nt - nb -`.
- the dialog CANCELLED (window.print, scrolled 1380): the page is given back its place (`after sy 1380`). The Ctrl+P cancel run: my driver's
  cancel button lookup timed out (driver, not product) — NOT RE-RUN.
- WORDS at Default, T SCROLLED 800 (Ctrl+P) vs main at REST: /sra, /performance, /evm, /ribbon, /risks — LETTERS of main not in T: 0 on all five
  (the word-level differences are poppler's split of "2026" and the margin-box letters; T has MORE marking words).
- **printguard mutants (mine; mut/mk_src.py, copies of T):**
  - pgAsync (the reset deferred by `setTimeout(…,0)`): window.print, None, scrolled 1380: `PG-async-an-None-s1380 n 12 nt - nb 1..12` — RED in the
    dialog (every bottom bar lost; and the scroll NOT given back: `after sy 0`). By Ctrl+P: `n 12 nt - nb -` (the dialog opens after the timer).
  - pgSmall (a scroll of <= 300 px left alone): /analysis None scrolled 250: `PG-small-an-None-s250 n 12 nt - nb 1..12` RED; T the same:
    `T-an-None-s250 n 12 nt - nb -`.
  - Whether the module's scroll witness (test_a_scrolled_page_prints_from_its_top, …_with_a_chart_in_full_screen…, mTop) goes red on them: queued
    (drv/pgwit.sh, after the gate).
- The headed full Chromium tried `www.google.com:443` 13 times during battery F (the agent proxy refused each) — the browser's own traffic
  (no page asset; the CSP / air-gap is the served page's): NOTE about the instrument, not the product.

## (2) RULE Z ATTACKED where V1 did not go (battery G, 13:16Z-13:20Z; MY driver d3.py = d2 + screenshots before / after the print; out/G/)
- THE SCREEN AFTER A PRINT at Size 175 % (rule Z flips the root's zoom to 1 for the print only — does any script redraw for the print width
  and leave the screen wrong?): screenshot s1 (before) vs s2 (1.5 s after the dialog closed), and s0 vs s1 as the noise floor:
  T /analysis 175 % Default: noise 9500 px, after 2551 · /evm 3908 / 2576 · /path 6064 / 2684 · cancel 8037 / 2564 · T 100 % 3256 / 1021 ·
  main the same pages: 9766 / 2729, 6422 / 2513, 8251 / 2950, 8441 / 2880, 3155 / 865 — every after-print difference is inside the noise
  (the telemetry digits, the globe). T /analysis 175 % scrolled 900 at None: 3103 / 9811 — LOOKED AT (F/G-s900-pair.png): the same view, the
  same scroll, only the telemetry digits and the globe moved. => nothing on screen changes after a print; Z leaves the screen alone.
- WHAT THE PRINT LOSES at Size 175 % (real dialog, Default; LETTERS of A not in B): T@100 -> T@175 /analysis 100 (the timeline tick labels
  "Jun / Jul / Qtr / 2017 …": Z2, disclosed) · main@175 -> T@175 /evm 222, /path 68: margin-box letters and line-break hyphen splits
  ("Earned-Schedule", "costloaded.") only — no content. main@100 -> main@175 /analysis: 3713 (main's own 175 % print loses content; T's does
  not). Marking: T 175 % /analysis 13, /evm 5, /path 2, None scrolled 900: 12 — all `nt - nb -`; main 175 % Default also marked (boxes).
- Z1 (/standards at 90 %) and Z2 stand as V1 measured them; I found no third.

## (4b) the LAW 1 scroll witness vs my printguard mutants (drv/pgwit.sh, 13:27Z; the module's 3 scroll tests — the ONLY tests in tests/ that read
printguard.js AND scroll (grep) — on copies; F/pgwit-*.txt)
- pgAsync `3 passed, 80 deselected` · pgSmall `3 passed, 80 deselected` · T (control) `3 passed`.
- => **TEETH T-pg1 (LAW 1)**: pgAsync (reset deferred by a 0 ms timer) SURVIVES the witness and is RED in the real dialog by window.print()
  (`PG-async-an-None-s1380 n 12 nb 1..12`, and the scroll is not given back). Why it survives: `_printed_from` dispatches `beforeprint` in one
  page.evaluate and reads the scroll in the NEXT one — the timer runs between the two. A read in the SAME evaluate as the dispatch would see it.
- => **TEETH T-pg2 (LAW 1)**: pgSmall (a scroll of <= 300 px left alone) SURVIVES (the witness scrolls 1500 only) and is RED in the dialog at
  250 px (`PG-small-an-None-s250 nb 1..12`; T at 250: `nb -`). The module's own comment says the clip starts "~20 px down"; ci.yml's "100 px".

## (5) the smallest true change — checked by me
- T's diff now = the trial-merge commit's (sorted +/- lines md5 beb76862 both); T unchanged since 11:38Z (RV1C's tree); base/printguard/chartframe sha1
  539f12c4 / 4cb5d02b / 29cf677d. base.css's added RULES (comments stripped) = H-v3.patch's + rule F (R-119), nothing else. Every new rule sits inside
  `@media print` (parsed: the enclosing block of each). The JS adds only `beforeprint` / `afterprint` listeners. Test diff: 2 removed lines, both in
  helpers (a `_Sheet(height=…)` construction and a docstring), no assert removed. SKILL.md: the lead's R-118 edit only.
- SCREEN, main vs T (drv/scr4.py, headless, animations off; /help, /analysis, /evm, /settings x 4 themes x 1400 / 900, a main/main control each;
  F/scr.log): main/T within or below main/main in 28 of 32; the 4 above it are the globe (evm apollo / jarvis, box 85..151 px) and /analysis jarvis
  1400 (16349 px): re-shot 3 x main + 3 x T (drv/scr5.py): every pair 3..499 px, main/T as low as 3 — noise (jarvis's own animation). Looked at:
  the same page. => nothing on screen moved. Screen after a print: battery G (unchanged).
## (6) trial merge — re-checked by me (no browser): #738 head still f258dcdc, main still a6e81648; `git merge-tree --write-tree 367e6819 f258dcdc`
  exit 0, tree 169b1b05 (= the Fable agent's). The prints under it (battery D) are the Fable agent's; NOT re-run by me.
## (7) THE GATE on T (drv/gate.sh, 13:21Z-13:27Z; gate/): ruff All checks passed · format 1487 already formatted · mypy no issues (190) · bandit exit 0 ·
  node --check printguard / chartframe / theme OK · cui module 83 passed · guard module 122 passed (83 + 122 = 205 = ci.yml's floor exactly) ·
  wiring 7 · audit_20260923_tst 3 passed 9 xfailed · precommit_blocklist 179 · ui_scale 2 · ui_chrome_controls_browser 8 · print_noprint 1 ·
  airgap 5 · sec_hardening 9 · static_cache 4 · nasa_theme 8 · target_and_theme 22. All green. (Installers lockstep not run: close-out, R-116.)
## CI-wiring survivors re-run by me (13:33Z): cvStepIf `7 passed`, cvCheckAlways `7 passed` (copies of T; the mutation line printed). The other two
  (cvStepShell, cvStepIfHashFiles) are the Fable agent's runs (mut/ci-summary.txt), not re-run.

# VERDICT (HOT-V2, Opus 5.5 continuation of a dead Fable agent)
The defect is gone in the real dialog on every page / setting / state measured (A, B, D by the Fable agent; F, G by me), red on main the same way.
NOT PASS: PRODUCT S1 (Selection only, also on main) and four LAW 1 guard survivors (T-ci2 x4 on the wiring guard; T-pg1 / T-pg2 on the scroll
witness) — under ADR-0564 a survivor of a LAW guard reopens the stage. TEXT X-q7a / X-q7b. NOTES N-ci1 (UNVERIFIED), N-scroll, sel-hardening,
Custom 0 = Default, sf-sticky-xscroll, the headed browser's google.com attempts.
UNVERIFIED: N-ci1 (GitHub's treatment of a skipped required `check`); a physical printer; desktop browsers / OS fonts; Chromium != 1243/158;
the operator's own file not printed; the Ctrl+P cancel run (driver timeout); cvStepShell / cvStepIfHashFiles and batteries A/B/D/E(3) not re-run by me.

---
# HOT-V2, THIRD RUN (Opus 5.5, relaunched by the workflow script at ~13:35Z; the Fable agent died ~13:01Z and an Opus continuation wrote everything above)
Start 13:36Z (date -u). T unchanged since 11:38Z (`git diff HEAD | md5sum` ba5af7b8…; base.css/printguard/chartframe mtimes 07:49/11:38/07:49). No browser / server running at start.
R-128 (13:35Z) already rules on the findings above. My job here: re-verify the predecessor's findings BY MY OWN RUNS (testimony until then), close its
UNVERIFIED items where a check exists, and go where neither went. Driver: d2.py RE-READ whole by me (the predecessor's; plumbing H-A2's). Reader: MY OWN
(v3/rd3.py, written from scratch: pdftotext -bbox words; no code from r2). Work dir scratch/HOT-V2/v3/.
QC-3 (my assumptions): (a) T is not being edited while I measure (mtimes re-checked at the end); (b) the servers serve T's / main's statics (sha1 checked);
(c) my reader goes RED on a known-unmarked PDF (calibrated on main's PDFs before it judges T's).

## (3rd run) reader calibration (13:37Z) — my OWN reader v3/rd3.py (no r2 code): RED on main's battery-A PDFs, GREEN on T's
`M-an-L-None-s1380-key n 11 ut 2..11 ub 1..11` · `M-sra-A4-None-s900 n 20 ut 2..20 ub 1..20` · `M-perf-A5-MinHfOff-s600-key ut 2..16 ub 1..16` · `M-std-L-Custom4-land-s500 ut 2..10 ub 1..9`;
every T-* and TU-* PDF of battery A `ut - ub -` (TU: no CUI string anywhere). r2 and rd3 agree on every sheet but sheet 1's top on main (r2 also wants INK; rd3 reads text
placement only — rd3 is the weaker reader there; main is red either way). A first rd3 draft with no y-bound check called main's half-off-sheet margin-box text
(`yMin -3.2`) "marked": caught by calibration and fixed before any T verdict (the check that a reader goes RED on known-red paper paid for itself).
Servers re-started 13:38Z (servers.sh, servers2.sh); served base.css 539f12c4 (T) / 7ac2179d (main), printguard 4cb5d02b (T) = T's files. #738 head still f258dcdc, origin/main a6e81648.

## (3rd run) N-ci1 SETTLED BY GITHUB'S OWN DOCUMENTATION (13:41Z) — it was UNVERIFIED above
`gh api search/code` (text-match) on github/docs, `data/reusables/actions/workflows/skipped-job-status-checks-passing.md` (v3/ghdoc-skipped.txt), verbatim:
"> [!NOTE] > A job that is skipped will report its status as "Success". It will not prevent a pull request from merging, even if it is a required check."
With the predecessor's MEASURED fact (a failed needed job leaves `check` concluded `skipped`: runs 2230, 2212; PRs 753/752/751/748), a RED print-marking job leaves the ONE
required context (`check`, ruleset 28757277) SKIPPED = "Success" = not blocking. PRE-EXISTING for test / floor / cui-guard / lodestar-py310 too. NOT a live run (that needs a
pushed PR with a red needed job; a verifier pushes nothing) — the vendor's text, not my measurement.
CONSEQUENCE FOR R-128: R-128 rules "the guard forbids any `if:` on ... `check`". The standard remedy for exactly this GitHub behaviour is the OPPOSITE: `check` gets
`if: always()` and a step that exits 1 unless every `needs.<job>.result == 'success'` (then a red/cancelled/skipped needed job makes `check` FAIL, which blocks).
Forbidding every `if:` on `check` pins the non-blocking shape in. => LEAD RULING (and ci.yml's sentence "A Law 1 witness that cannot block a merge guards nothing, so
this job ... IS in `needs`" claims a blocking that GitHub's docs say does not happen: TEXT X-ci).

## (3rd run) Q7 shapes RE-READ by MY reader (13:58Z; the predecessor's 52 papers in F/host/, no browser; v3/host-rd3.txt)
rd3 agrees with r2 on 47 of 52. The 5 disagreements are all rd3's known blind spot (text present, no ink): mask-type, text-fill-type, scale-type, zoom-bars-type
(glyphs there, invisible or 0.05x) and html-overflow-height (1 sheet: text whole, r2 counts content under the bar). Every UN-MARK of the containing-block class is
confirmed by the independent reader: body-transform / body-perspective / body-backdrop-filter / body-will-change / html-transform `ut 2..26 ub 1..26`, body-contain-layout
/ -paint `ut 2..32 ub 1..31`, body-filter / html-filter `ut 1..26 ub 1..26`; and pos-type-imp-unlayered HOLDS (`ut - ub -`). My reading of the wording: base.css's sentence
("an unlayered type-only rule cannot put them back in the flow") is LITERALLY true of `position`; a body/html containing-block rule does not put the bars "in the flow" —
it re-anchors them to the body, which prints them once. So X-q7a is a MISLEADING-BY-OMISSION sentence, not a false one; X-q7b (Q7's enumerated list incomplete) stands.
Both already ruled in R-128 ("made true").

## (3rd run) CI-wiring mutants, MY runs (14:00Z; v3/mk_ci3.py + v3/run_ci3.sh on copies of mut/_base, which is byte-equal to T for ci.yml, the wiring guard, printguard.js; v3/ci3-summary.txt)
control `ctl`: wiring 7 passed · audit_20260923_tst 3 passed 2 skipped 7 xfailed. EVERY mutant below: the SAME two lines (survives), yaml parses:
- cvStepShell (step `shell: 'true {0}'`) and cvStepIfHashFiles (step `if: hashFiles('no-such-file') != ''`): RE-RUN by me (the predecessor's open item) — SURVIVE.
- NEW cvWfDefaultsShell: a WORKFLOW-level `defaults: run: shell: 'true {0}'` (outside every job's lines): SURVIVES. NOTE FOR THE R-128 FIXER: "the guard reads every step's
  and every job's `if:` and `shell:`" does NOT see this one — it is above `jobs:`; the guard must read the workflow's top-level `defaults:` too.
- NEW cvJobDefaultsShell: print-marking's own `defaults: run: shell: 'true {0}'`: SURVIVES (caught by R-128's fix only if it reads `shell:` at any depth of the job).
- NEW cvPrintNeedsBrowser: `needs: [browser]` on print-marking — a red/cancelled `browser` (the render-flake job) SKIPS print-marking, which skips `check` = "Success"
  (GitHub's docs, above): SURVIVES. The guard should forbid any `needs:` on print-marking (or the remedy for N-ci1 covers it: check fails unless every need is success).
Runner behaviour of each mutant = GitHub's documented semantics (custom shell `{0}`, skipped = Success); NOT run on a runner (UNVERIFIED there).

## (3rd run) battery V — the REAL dialog, MY runs (13:39Z-13:58Z; v3/d2c.py = d2.py RE-READ + the cancel click deferred 50 ms; full Chromium 1243 headed, xvfb-run, R-104's flags;
## spec v3/runs-V.json; PDFs v3/out/V/; my reader rd3 / rdg3; the ticket READ BACK per run; servers T :8941/:8942, main :8943)
- **S1 RE-VERIFIED (PRODUCT, LAW 1, also on main)**: /help, 41 cells selected (4188 chars), Ctrl+P, "Selection only" ticked (ticket selOnly True):
  `V-T-S1-help-sel-None-key n 2 ut 1..2 ub 1..2` (T, None) · `V-M-S1-help-sel-Default-key n 2 ut 1..2 ub 1..2` (main, Default) — `pdftotext | grep -ci controlled` = 0 on both.
  NEW: by window.print() the box is NOT offered with the same selection (`V-T-S1-help-sel-A4-MinHfOn-winprint` ticket selAvail False -> `n 25 ut - ub -`, the whole page,
  marked); the predecessor's F run agrees. So S1 is reached by Ctrl+P / the browser menu only — the operator's usual route.
- **the Ctrl+P CANCEL (UNVERIFIED above): CLOSED** — `V-T-cancel-an-s1380-key` scrolled 1380, Ctrl+P, None, Cancel: `after sy 1380` (the page given its place back).
- RED on main / GREEN on T, re-run by me: `V-M-an-L-None-s1380-key n 11 ut 2..11 ub 1..11` vs `V-T-… n 12 ut - ub -` · `V-M-help-L-None n 23 ut 2..23 ub 1..23` vs `V-T-help-L-None n 26 ut - ub -`.
- NEW combinations, every one `ut - ub -` on T: /sra Legal LANDSCAPE Minimum hf ON Size 175 % scrolled 1200 `n 43` (main `n 52 ut 2..52`) · UNCLASSIFIED /help A5 None Size 90 % scrolled 600
  Ctrl+P `n 45`, no CUI string · /help TABLOID None `n 19` · /help A3 LANDSCAPE None `n 17` · /driving-path None scrolled 600 `n 2` and Default `n 2` (main None `n 2 ut 2 ub 1..2`) ·
  /groups None Size 125 % scrolled 400 Ctrl+P `n 2` · /compare A4 landscape None `n 1` · /settings Minimum hf off daylight `n 1` · /analysis with every overflow-x scroller scrolled to its END
  and the page at 900, None `n 12`. Every scroll given back after the print.
- CONTENT: LETTERS of main's None print not in T's (pdftotext, alnum multiset): /help, /analysis s1380, /driving-path, /sra Legal-land-175 — lost = only the HUD's digits / G K P
  (CPU GPU DISK) per sheet and the 9 letters of the HUD's label "telemetry" (rule H, Q2). No content letter. Tabloid / A3-landscape vs Letter on T: 0 letters lost.
- THE GUARD re-run by me (rdg3: one sheet, every whole-marking line, what lies between): `V-G-noUAD-an-L-None-z175-land-s1380 n 1 marks 74.0..101.0 / 195.5..222.5, between: the notice
  ("This browser cannot mark every printed sheet. Print this page from Microsoft Edge or Google Chrome."), outside 0` · `V-G-nojs-an-L-None-wheel1500 n 1 marks 57.5..78.4 / 190.2..211.1,
  the notice between, outside 0` — the predecessor's boxes to 0.1 pt. (Each also carries the @page margin box half OFF the sheet at None, -3.2..10.4: see NOTE N-halfbox.)
- LOOKED AT (v3/dp-1.png, dp-2.png, tab-02.png): /driving-path at None prints the gantt's sticky x-scroll proxy (`.sf-sticky-xscroll`, fixed, bottom 0, z 40) as a SCROLLBAR GRAPHIC
  under the bottom bar on every sheet — not over the marking (the bar sits 2.6vw up); NOTE N-xscroll (pre-existing: main prints it too). And at None every sheet shows the
  @page margin box's line HALF CUT at the very top edge (y -3.2..10.4, the upper half of the letters off the paper) above the whole fixed bar — NOTE N-halfbox (Q1 keeps the
  margin boxes; on paper it reads as a clipped duplicate line).

## (3rd run) battery VM — the TRIAL MERGE re-printed by me (13:58Z-14:08Z; servers2.sh: merged 169b1b05 POLARIS :8945 / LODESTAR :8947, #738 f258dcdc :8946 / :8948)
- Re-checked (git, no browser): the scratch commit 367e6819 = T's diff (sorted +/- lines md5 beb76862 both, the wiring guard included); `git merge-tree --write-tree 367e6819 f258dcdc`
  exit 0 -> 169b1b05 (= the predecessor's); #738 head still f258dcdc.
- REAL dialog, merged vs #738, pxcmp (72 dpi sheet hashes + word multiset): POLARIS One-Pager deck None `3/3 PIXELS SAME, 2281 = 2281` · Default `3/3 PIXELS SAME` · LODESTAR studio
  Default `3/3 PIXELS SAME, 2245 = 2245`. Deck marks every sheet `1.0..15.0 / 481.7..495.8`, studio `30.5..41.3 / 540.5..551.3`. POLARIS /help under the merge, scrolled 2000,
  Ctrl+P, None: `n 26 ut - ub -`.
- NOT RUN: LODESTAR studio's OWN Print button (`[data-ls-print]`, lodestar_studio.js printSlide -> window.print()) — the synchronous window.print() blocks Playwright's click
  (Timeout 30000 ms on both trees: the driver, not the product). Its path is window.print() on the same page, which battery D / VM print; LODESTAR loads none of the hotfix's
  files (predecessor: STATIC_ASSETS names none; /static/base.css 404), so the merge cannot change it.

## (3rd run) (2) RULE Z attacked at Size 90 % — battery Z (14:08Z-14:20Z; real dialog, Default, Letter; 5 pages x {T@90, main@90, T@100}; v3/out/Z/)
Marks: every one of the 15 `ut - ub -` (main at Default is marked by its margin boxes). What the print LOSES (alnum letters, marking lines dropped):
- T@100 -> T@90: 0 letters on /analysis, /evm, /performance, /path; /sra 5 ("20", "DA", "M" — script-drawn / right-edge tokens). Z holds: the 90 % print IS the 100 % print.
- main@90 -> T@90: /evm 0, /performance 0 · /analysis 26 letters = timeline TICK LABELS (main@90 `12 Jul, 2 Aug`, T@90 `8 Jul`) — Z2's disclosed class · /path 9 (tick labels
  "Feb/Mar/12") — Z2 · /sra 12: the table header "SCHEDULE DATES" is cut at the sheet's right edge to "SCHEDULE DA" in the 100 % print (and so in T@90), whole in main@90 — the
  Z1 CLASS on a SECOND page (Z1 / the base.css comment name /standards only; the comment's general sentence "a page wider than the sheet at 100 % needs the print dialog's Scale"
  covers it). NOTE N-z1b: the disclosure is true in its general sentence; its one example is not the only page.
Nothing else the screen's Size reaches survived into or out of the print: theme.js sets ONLY the root's inline zoom (read: `document.documentElement.style.zoom`), which rule Z's
`html{zoom:1!important}` overrides in print; no other script reads sf-scale (grep: theme.js only, plus globe/launch for their own canvases).

## (3rd run) mutants on COPIES of T (v3/scrmut.sh; the predecessor's mk_src.py RE-READ, the copies re-made by me from T's tracked files; v3/scrmut-summary.txt; 14:20Z-14:23Z)
- **T-pg1 / T-pg2 RE-VERIFIED (LAW 1 guard survivors)**: pgAsync (reset deferred by setTimeout 0) `3 passed, 80 deselected` · pgSmall (scrolls <= 300 px left alone) `3 passed` ·
  control `3 passed` — the module's three scroll witnesses (-k "scrolled or scroll_reset") pass both. Their dialog reds are the predecessor's (F: `nb 1..12` each); R-128 rules the fix.
- Screen leaks (the CSS's rules taken OUT of @media print — "the ordinary screen flows the CSS could touch"):
  vZscreen (`html{zoom:1!important}` on screen: the Size menu dead) -> test_ui_chrome_controls_browser -k ui_scale `1 failed` (control `1 passed`): CAUGHT.
  vFscreen (`:not(:root):fullscreen{display:none}` on screen: a chart sent to full screen vanishes) -> test_ui_control_effect_census -k chartframe_fullscreen `1 failed` (control
  `1 passed`): CAUGHT. vHscreen (`#sysmonDock{display:none}` on screen: the telemetry HUD gone) -> the cui module's screen tests `18 passed`: SURVIVES — TEETH (screen,
  NOT a LAW guard: backlog). Why: `_screen_unchanged` toggles only the base.css block holding `@page cui`, so a rule outside that block is in both snapshots; no test asserts
  the HUD shows on screen (grep sysmonDock / sysmon in tests/web: only the cui module and source-text lists).

## (3rd run) TIME CORRECTION: the clock times I wrote in the sections above (13:58Z, 14:00Z, 14:08Z-14:20Z, 14:20Z-14:23Z) were ESTIMATES; `date -u` read 14:02:08Z after the
## Z battery and the mutant runs. Batteries V / VM / Z ran ~13:39Z-~13:58Z in sequence; the mutant / witness runs ~13:58Z-14:02Z.

## (3rd run) (4) THE WITNESSES ON MAIN — T's two modules run against MAIN's product (v3/wmain = main's archive + T's two test files; v3/wmain-*.txt)
- cui module on main: `53 failed, 30 passed in 372.28s` — the 30 passing are the tests main already holds (main's module has 15 `def test_` = the ADR-0565 set, 30 cases; T's
  has 41). EVERY new test fails on main: W1 `test_every_sheet_carries_the_marking_at_every_dialog_margin` 16/16 cases · landscape · legible-in-every-theme 4 · unclassified ·
  Spanish · type-only page rule (W9) · dialog scale (W3) 2 · screen size (W10) 4 · full screen 2 + leaves-before-print + maximised (R-119) · scrolled 2 (R-122/125); the
  `test_mutation_*` twins fail on main too, but there that is an anchor missing ("… is not where the twin expects it"), not a measurement — their BY-NAME redness is the
  predecessor's / V1's (on copies of T), and mine for pgAsync / pgSmall / the screen leaks above.
- guard module on main: `3 failed, 119 passed, 1 error` — the 3 + 1 are twins with no anchor on main (rule G / rule Z absent); W8 and W11 GREEN on main, as the design says
  (W11 "a twin witness, not a main-red one"; W8 red only on twin mG).
- CI (re-read ci.yml whole for the job): print-marking's install lines = the browser job's (checkout pin, setup-python 3.11 pin + pip cache, `pip install -e '.[dev,browser]'`,
  `playwright install --with-deps chromium`); `check` needs it. BUT: **N-pw (NOTE)** — `pyproject.toml` `browser = ["playwright>=1.45,<2"]` is unpinned: CI's browser job on
  2026-12-10 (run 48614283054, job 149394932505, its log) installed `playwright-1.65.3` and "Chrome for Testing 159.0.8154.6 (playwright chromium v1255)" + headless shell 1255,
  while every faithfulness measurement of the cheap route (H-A2, V1, here) is Chromium 158 / v1243 (Playwright 1.63.0 on this machine). ci.yml's comment says "measured faithful …
  in Chromium 158" — TRUE as worded; the job itself runs on 159+ where the simulation's faithfulness to the dialog is UNVERIFIED (DESIGN-H-v3 §8: "any Chromium but 158").
  And see N-ci1 above: a red print-marking does not block a merge on GitHub.

## (3rd run) (7) THE GATE on T (statics, mine, ~14:02Z; v3/gate3.txt): ruff `All checks passed!` · format `1487 files already formatted` · mypy `Success: no issues found in 190
## source files` · bandit exit 0 · node --check printguard / chartframe / theme OK · import proof -> .../wt/HOT/src/schedule_forensics/__init__.py. The two print modules +
## the wiring guard + the audit pin on T: running (v3/gate3-tests.txt), result below.
- gate tests on T (mine, 14:03Z-14:08Z; v3/gate3-tests.txt): cui module `83 passed in 189.91s` · guard module `122 passed in 131.74s` (83 + 122 = 205 = ci.yml's floor) · wiring
  guard `7 passed` · test_audit_20260923_tst `3 passed, 9 xfailed`. (The other gate files: the predecessor's 13:21Z run on the same unchanged tree; not re-run by me.)
- END STATE (14:09Z): T unchanged (`git diff HEAD | md5sum` ba5af7b8…, same status, same mtimes); my servers stopped; mutant copies removed.

# VERDICT (third run, Opus 5.5): REOPEN (not PASS). The fix holds on every page / paper / margin / Size / state I printed, red on main the same way; nothing NEW in the
# product. Stands from before, re-verified by me: S1 (PRODUCT), T-ci2, T-pg1, T-pg2 (LAW 1 guard survivors). New: 3 more wiring survivors; N-ci1 settled by GitHub's docs
# (a red needed job does NOT block), which conflicts with R-128's "no if: on check" -> LEAD RULING. NOTES N-pw, N-z1b, N-halfbox, N-xscroll; screen TEETH vHscreen.
# UNVERIFIED: a live GitHub run of a red needed job (N-ci1: docs, not a run); the 7 wiring mutants on a runner; Chromium other than 1243 (CI runs 1255); a physical printer;
# desktop browsers / OS fonts; the operator's own file not printed; LODESTAR studio's own Print button (driver blocked; its path is window.print, printed).
