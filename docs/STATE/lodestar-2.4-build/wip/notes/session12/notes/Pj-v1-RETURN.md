# Pj-v1 RETURN (independent verifier of Pj, G5) · 2026-12-08 02:13Z · VERDICT: FIX-NEEDED (2 PRODUCT, 5 TEETH, 2 TEXT)
wt/Pj @ H5 7c0fed12 (printed); import under wt/Pj/src (printed). I edited nothing there (status: the same six paths). Notes notes/Pj-v1.md;
probes scratch/Pj-v1/probes, printed lines scratch/Pj-v1/out, PDFs / shots beside them. No run alive.
OWNS: app.css, onepager.js, onepager_compare.js, onepager_links.js, test_onepager_page_space_browser.py, NEW test_onepager_deck_browser.py — all Pj's.
Every changed line read. Every BUILD item of brief + addendum (A-F, LAST) + R-33/36/44/45/49/52 is built or its STOP stated (none stopped).

LENS A — WHAT HOLDS (my probes, the deck taken from the Python seam `onepager_deck` / `onepager_compare_deck`)
- a1: timeline-005 K 2 [58, 52], compare-068 K 3 [35, 30, 32], timeline-017 links [1, 0], timeline-014 [0, 1], K 1 x2: pager K, "Slide k of K",
  painted keys == seam page k, items, links per page, subtitle: ALL True; blob == seam; headline K ['2'] (Timeline), none (Compare).
- a2 (8 runs, printed FROM THE LAST SLIDE; Letter AND A4; regex AND local poppler): sheets == K, every sheet 792x612 / 842.88x595.92; per sheet
  marking x2 (cui AND an UNCLASSIFIED session's, Spanish too), the served `data-source` x1; after the print the screen keeps its slide. K 1 both pages: 1.
- a3 both pages: /title, /today, /links add, /links remove keep the slide (store at document start = ONE integer, after boot none); reload, away and
  back, upload, swap -> slide 1; an empty window -> no slide, key removed; a window leaving rows off -> clamped.
- a4 (my own marks list): sentinel in no spelling in the print-media DOM nor in pdftotext; five marks (task, swimlane, FILE NAME) as text, `<b>` 0;
  the line's ink rgb(0,0,0) on white in four themes on BOTH pages. LOOKED: a Letter sheet, an A4 UNCLASSIFIED+Spanish Compare sheet.

DEFECTS
D1 PRODUCT — an A4 sheet SPILLS at the server's own name cap: a Compare pair with two 120-character names in wide glyphs wraps the line to 4 lines;
   `wide-names compare K 3 … A4: sheets 6/6 (K 3)`, per sheet marking 1 (not 2); `names cjk x120 … sheets [('Letter', 1), ('A4', 2)]` (x100: 1 / 1).
   LOOKED shots/cjk-a4-1.png / -2.png: sheet 1 = strip + slide + line, sheet 2 = the bottom strip alone. A4 slack = 34.8 pt (two extra lines).
D2 PRODUCT — full screen on a screen wider than ~1436 px: ← / → do not page (B5 "the keys page"): `(1500, 950): [1496, 1464] | after ArrowRight:
   Slide 1 of 2 | then PageDown: Slide 2 of 2 | pager reachable False`; 1920x1080 the same; 1280x720 pages. The builder's own finding 2 (remedy
   measured, not built); T8 is green because it runs at 1280x720. Fixable in app.css — or the lead rules it a RECORD.
T1 TEETH — K BLANK sheets pass every test: MV1 (print rule without `visibility:visible`) survives: `[MUT] … pdftotext per sheet … [(0, 0, 0), (0, 0, 0)]`.
T2 TEETH — MV2 (every form of the page keeps the slide) survives: `[MUT] on Slide 3 of 3, Swap prior and current -> Slide 2 of 2` (build: Slide 1).
T3 TEETH — MV4 (Alt / Meta no longer stop the keys) survives: `[MUT] Alt+ArrowRight -> Slide 2 of 2; Meta+ArrowRight -> Slide 2 of 2` (build: 1 / 1).
   MV1 + MV2 + MV4 in ONE copy: whole deck file "35 passed in 62.60s"; the page-space file names no print, chord or store.
T4 TEETH — test_one_slide_has_no_pager_and_the_old_dom is FLAKY: the census counts chartframe's `.cf-tip`, raised by a mousemove the browser makes
   itself: whole file run 2 `assert (978, …) == (977, …)`; `rounds 120 counts {977: 118, 978: 2}`, both `appeared {'body > div.cf-tip'}`.
T5 TEETH — test_the_keys_page_only_where_they_should[timeline] is FLAKY in the file's order (red in 2 of 3 whole runs here, green alone): the test's
   `scrollTo(0, 0)` right after PageDown does not hold (`Y1-after-scrollTo [136, 1849]`); the frame ends above the viewport, `elementFromPoint` null.
X1 TEXT — onepager_links.js :177 "nothing here … words anything but "Slide k of K"": it also words "Previous slide", "Next slide", "Slides".
X2 TEXT — onepager_links.js :18-19 "EVERY print of either page is one marked landscape sheet per slide" / app.css :1308-1309: a page that draws NO
   slide prints whole and portrait (empty page 1 sheet 612x792; Compare under an empty window 17 sheets, marking [1, 0 x15, 1]).

LENS B — RED ON H5 BY NAME (scratch copy with the four static files from `git show H5:`)
- deck file: "32 failed, 3 passed in 451.84s"; the 3 = census x2 + the blob that does not parse (the docstring's "green on H5 by design").
- page-space re-pinned set: "9 failed, 1 passed, 34 deselected in 265.53s" (the 1 = [console-operator-var(--ink)-2-1], K 1).
- MV3 (notice removed before the blob parses) RED BY NAME: test_a_deck_blob_that_does_not_parse… "1 failed" — closes the builder's UNVERIFIED.

RE-RUN ON THE BUILD (one process per file)
- deck file whole x3: "1 failed, 34 passed" / "2 failed, 33 passed" / "35 passed" (T4, T5); page-space "44 passed in 533.48s".
- onepager_browser 4, compare_browser 9, links_browser 45, deck_page 19, source 25 passed; caption [3] / [40] env-only; axis_titles, dd_line_ledger,
  r11 (25), terminal_catch (8), accessibility, print_noprint, control census (59), inline handlers, chartframe order, render_throw, 3 guards,
  page_hygiene, lodestar_pyz (36) green; installers 1 failed = wheel lockstep (REBUILD NEEDED, expected); tripwire "22 passed".
- GATE: ruff "All checks passed!"; format "2069 files already formatted"; mypy "no issues found in 195 source files"; bandit exit 0; node --check x3 ok.

QC-2 TRUE (executed): `"` -> %22 in an uploaded name; "32 px short at 1500, 193 at 1920"; `/` and /help portrait; the line's print ink in 4 themes.
FOR THE LEAD (not Pj's): a no-slide One-Pager page still prints H5's whole page — Compare under an empty window: 15 of 17 sheets unmarked (the
change log); R-44 ruled "per slide" — stage E. A dark view's sheet prints dark (builder's record; seen). The container has no CJK face (tofu boxes):
D1 is also shown with Latin 'W' / 'M' names. UNVERIFIED by me: a real print dialog, any browser but this Chromium, CI's timing for T4 / T5.
