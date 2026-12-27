# Pj-v1-r3 RETURN (independent verifier of Pj after Pj-fix-v1-r3; Opus 5.5 per R-54) · 2026-12-08 11:15Z · VERDICT: FIX-NEEDED (0 PRODUCT, 2 TEETH, 1 TEXT)
wt/Pj @ H5 7c0fed12 (printed); import under wt/Pj/src (printed). I edited nothing there: sha256 of the six paths equal at start and end
(scratch/Pj-v1-r3/sha_start.txt). Notes notes/Pj-v1-r3.md; probes / printed lines scratch/Pj-v1-r3/{probes,out}. No run of mine alive
(the pytest / chrome alive at 11:14Z are D2e's lodestar_progress_page run). Memory: not used.
OWNS: app.css, onepager.js, onepager_compare.js, onepager_links.js, test_onepager_page_space_browser.py, NEW test_onepager_deck_browser.py — all Pj's.
Every changed src line read whole; the deck test's r3 diff (vs fixer's orig copy) read whole, the rest read by section; page-space diff whole.
Every BUILD item of brief + addendum (A-F, LAST) + R-33/36/44/45/49/52 is built (no STOP); v1-r2's D1-D5 are fixed (runs below).

LENS A — THE PRODUCT HOLDS (my probes; the deck from the PYTHON seam on a session of its own; cases no test and no earlier verifier used)
- a1 (out/a1.out) timeline-143 K3, -176 K3, compare-287 K3, -035 K2 links [1,0], -222 K2 [1,0]; K1 timeline-127, compare-109: pager K == blob K == seam K,
  "Slide k of K", painted keys / items / links / subtitle == seam page k (by Next, by ← / →, no wrap); headline "on K slides" (Timeline), read-me K
  (Compare); note gone; print-media DOM: only #opPrintPages shows, K sheets, strips == the page's banners (class + text), ONE line == data-source AS
  SERVED, ink >= 4.5:1 on white; page.pdf Letter AND A4: sheets == K, each landscape (792 / 842 long side); poppler (LOCAL ONLY): marking x2 and the
  line x1 per sheet, no sentinel; screen keeps its slide after print. a1 variants (out/a1_variants.out): UNCLASSIFIED + Spanish (t176 K3, c222 K2),
  UNCLASSIFIED c109 K1, Spanish t127 K1, four themes (c035 K2): "RESULT 343 ok 0 bad". (First run's 58 fails = MY probe bug, walk=False; fixed.)
- a3 (out/a3.out) t143 K3 / c287 K3 from the LAST slide: title, today, links (added on slide 3, drawn there), window keep slide K (store at document
  start ONE integer, after boot []); plain reload, upload -> slide 1; a window that holds nothing -> no host, key removed; Show all -> 1: "46 ok 0 bad".
- a4 (out/a4.out) my list: marks on the FIRST and a middle row, sentinel in TWO unselected columns, FILE named `Area & "Team" <b>'s.xlsx`, K3 and K1,
  both pages: no sentinel (8 spellings) in response / DOM / sheets / pdftotext; marks as text; b / tags == the plain list's; line == served: "248 ok 0 bad".

LENS B — TEETH
- H5's scripts (scratch h5 = git archive H5 + the two test files): deck file "51 failed, 4 passed in 442.65s" (the 4: the PDF-reader test — an
  instrument test, no product — the one-slide census x2, the blob that does not parse); page-space re-pinned set "9 failed, 1 passed, 34 deselected"
  (the 1 = [console-operator-var(--ink)-2-1], a one-slide pair). Every other new / re-pinned id red BY NAME.
- MY MUTANTS (scratch copy mut/, restored between): MUT-A Timeline clamp -> modulo SURVIVES; MUT-B the zoom rule for → only SURVIVES; MUT-C Compare
  clamp -> modulo RED BY NAME (own_forms[compare] "1 failed, 6 passed"); compare `tip.label` per page: EQUIVALENT (status_label 'column F' on all 64
  decks' pages, printed) — not run.

DEFECTS
D1 TEETH — B4 / F9's clamp on the TIMELINE page is held by ONE seed, "7" on a deck of 2 (7 % 2 == 1 == K-1): MUT-A (onepager.js `at = P ? was %
   P.length : 0`) -> deck file "55 passed in 114.09s"; probes/b1.py (timeline-005 K2, key seeded, reload): BUILD seeds 1,2,3,4,7 -> 'Slide 2 of 2';
   MUT seeds 2, 4 -> 'Slide 1 of 2'. Fix: seed an EVEN index past the deck (2, 4) on the Timeline, assert slide 2 by painted keys; MUT-A red by name.
D2 TEETH — R-45 / B6 "← / → do NOT page while .cf-scroll overflows" is held for → only (on slide 1, where ← is a dead end): MUT-B (links.js
   `if (scroll && ev.key === "ArrowRight" && …) return;`) -> "55 passed in 116.40s"; probes/b2.py zoomed on slide 2, ArrowLeft: BUILD stays 'Slide 2 of
   2' / 'Slide 2 of 3'; MUT -> 'Slide 1 of 2' / 'Slide 1 of 3'. Fix: the keys test presses ← zoomed on slide 2 (both pages): not taken, slide 2 stays.
D3 TEXT — the deck test's module docstring :29-34 "every test below was seen failing on H5 … except two … (no mutant was run against it …)" is false
   at this head: on H5's scripts FOUR ids pass (+ the PDF-reader test), and v1's MV3 was run red against the blob test (Pj-v1-RETURN).

RE-RUN ON THE BUILD (one pytest per file): deck "55 passed in 115.46s"; page-space "44 passed in 458.69s"; tripwire "22 passed"; deck_page 19, source 25,
page 10, compare_page 18, links_page 41, resume_review 46, surface_uid 29, links_resume 29, axis_titles "35 passed, 3 skipped", dd_line_ledger 36, r11 25,
terminal_catch 8, accessibility 12, inline handlers 7, airgap 5, i18n 17, tooltips 6, monolith 88, standing_rules 7, guards 8/12/5/179, audit "12
xfailed" / "1 passed, 16 xfailed", page_hygiene 13, lodestar_pyz 36, lodestar_server 197; onepager_browser 4, compare_browser 9, links_browser 45,
render_throw 10, chartframe order 8, print_noprint 1, control census 59. Env-only (named): caption [3] / [40]. REBUILD NEEDED (expected): installer
`test_embedded_wheel_is_in_lockstep_with_the_source_tree` names exactly app.css, onepager.js, onepager_compare.js, onepager_links.js.
GATE: ruff "All checks passed!"; format "2069 files already formatted"; mypy "no issues found in 195 source files"; bandit exit 0; node --check x3 ok.
QC-2: links.js section-4 text (D5's rewrite) TRUE (Reset = persist.js:230 `location.assign(PATH)`, a GET; the fixer's d5 probe re-read); app.css /
section-3 comments true by my a1 / a3 runs. Only D3 is false.
STAGE E (re-verified by my probes, not final): NUMBERS — pager K == blob K == seam K, "Slide k of K", slide k == seam page k (keys, links), headline K
(Timeline) / read-me K (Compare), sheets == K on Letter AND A4, each landscape. LAW 1 — two strips == the session's marking (CUI, UNCLASSIFIED,
Spanish) + ONE line == served data-source on every sheet, K = 1 included; ink >= 4.5:1 on white in four themes; five marks (task, swimlane, FILE NAME)
as text; sentinel nowhere (pdftotext LOCAL-ONLY); store = one integer at document start, none after.
UNVERIFIED by me: a real print dialog / other browsers; CI's fonts and timing; the natural path to an index past the deck on the Timeline (my window
search found no K3 -> K2 window for t143; the seeded path is the test's own); PLAN-R and CONTRACT not read whole.
