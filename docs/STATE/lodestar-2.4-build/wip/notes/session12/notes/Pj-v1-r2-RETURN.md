# Pj-v1-r2 RETURN (independent verifier of Pj after Pj-fix-v1-r2, G5) · 2026-12-08 07:17Z · VERDICT: FIX-NEEDED (0 PRODUCT, 4 TEETH, 1 TEXT)
wt/Pj @ H5 7c0fed12 (printed); import under wt/Pj/src (printed). I edited nothing there (the same six paths; 454+/19-; sha256 equal at start and
end). Notes notes/Pj-v1-r2.md; probes / printed lines / shots scratch/Pj-v1-r2/{probes,out,shots}. No run alive. Nothing from memory used.
OWNS: app.css, onepager.js, onepager_compare.js, onepager_links.js, test_onepager_page_space_browser.py, NEW test_onepager_deck_browser.py — all Pj's.
Every changed line read (src diff, links.js whole, the deck test's 2113 lines, the page-space diff). Every BUILD item of brief + addendum (A-F, LAST) +
R-33 / 36 / 44 / 45 / 49 / 52 is built; no STOP. The earlier rounds' defects are fixed (my runs below).

LENS A — THE PRODUCT HOLDS (my probes; the deck from the PYTHON seam on a session of its own; cases named by no test and no earlier verifier)
- a1 "A1 ALL OK 109 checks", 9 cases (timeline-212 K 3 links [2,2,0], -078 K 2 [1,2], -323 K 2, -050 K 2 [0,2], -322 K 1; compare-312 K 3, -323 K 2,
  -215 K 2 [0,2], -322 K 1): pager K, "Slide k of K", painted keys / items / links (pred, succ, kind) == seam page k, subtitle, by keys and by buttons,
  no wrap; blob K == seam K; headline "on K slides" == K (Timeline), none (Compare), read-me K; K 1: no pager, no note, no blob.
- a2 "A2 ALL OK 471 checks", 16 loads (page.pdf Letter AND A4 + local poppler + print-media DOM, printed from the last / a middle slide): sheets == K,
  each 792x612 / 842.88x595.92; per sheet the session's marking x2 (UNCLASSIFIED, Spanish, both), the served data-source x1; keys and links == seam
  page; only the sheets print; the screen keeps its slide; the line rgb(0,0,0) on white 21:1 and the strips >= 4.5:1 in four themes (Timeline K 2,
  Compare K 1); K 1 of both pages: ONE marked landscape sheet; `/` and `/help` portrait.
- a3 "A3 ALL OK 37 checks" (timeline-212, compare-312, from the LAST slide): title, data date, link added, link removed keep the slide (store at
  document start = ONE integer, after boot none); reload, the address, upload, swap, language, clear -> slide 1; a window that holds nothing -> no
  slide, key found and removed; Show all dates -> slide 1. b1: a window leaving TWO slides from slide 3 -> 'Slide 2 of 2' (clamped).
- a4 "A4 ALL OK 52 checks" (my marks list: TWO unselected sentinel columns, marks on the first and the last row, the FILE named with the marks; K 3
  and K 1, both pages): no sentinel in any spelling in the response, the document, the sheets (outerHTML, textContent) nor in pdftotext (local);
  the marks whole as text, b / i / script 0, the same element count and attribute names as the plain list; ONE line == served, no child.
- c4 (my own): under ⛶ ENLARGE (pressed by no test) the pager is inside the panel, → shows slide 2 as the seam's, Escape keeps it; pageerrors [].
- LOOKED: an UNCLASSIFIED + Spanish Compare sheet (green English strips, slide whole, black line); a sheet whose file names carry the marks.

LENS B — RED ON H5'S SCRIPTS BY NAME (scratch copy; the four static files from `git show H5:`, blob hashes printed)
- deck file "49 failed, 3 passed in 458.00s" (the 3 = one-slide census x2 + the blob that does not parse: green on H5 by design);
  page-space re-pinned set "9 failed, 1 passed, 34 deselected in 266.07s" (the 1 = [console-operator-var(--ink)-2-1], a one-slide pair).
- MY MUTANTS (4 of 4, scratch copy): V2 Compare clamp dropped -> RED BY NAME "1 failed, 51 passed" each_of_the_pages_own_forms…[compare]. V1, V3, V4 survive.

DEFECTS (full strings in my answer's `defects`; evidence files in scratch/Pj-v1-r2/out)
D1 TEETH — THE TEST'S OWN PDF READER GOES RED BY THE CALENDAR. `_pdf_paints` cuts a content stream with `stream\r?\n(.*?)\r?\nendstream`: a deflate
   stream ending in 0x0d loses that byte -> zlib.error. On the UNCHANGED build with only the route's clock moved in memory (d2_clock.out):
   clock 2026-12-18 -> "1 failed" test_print_gives_every_slide_its_own_marked_sheet[compare-k3]; 2026-12-25 -> "1 failed" [compare-k1]; today ->
   "1 passed". d1.out: 30 days, 540 page streams, 2 raise (~1/256; the print tests read ~58 page streams a run: about one day in five).
D2 TEETH — V1 survives ("52 passed in 110.67s"): Compare's `arrival()` moved below the host check. Build: an empty window from slide 3, then Show all
   dates -> 'Slide 1 of 3'; mutant -> 'Slide 3 of 3' (the key stayed). F7 is held on the Timeline page only; the call is each page script's own.
D3 TEETH — V3 survives on merit ("52 passed in 112.58s" with D1's accident mended IN THE COPY; with the present reader its one red is D1's zlib.error,
   no assertion): sheets `display:none` on screen. On the test's own full-width name-cap pair, nothing injected, per sheet [texts, held, past the
   slide's right edge, px]: build [[159,1,0,-25] x2, [147,1,0,-25]] vs mutant [[159,0,1,441] x2, [147,0,1,441]]. F4 / C7 has no test.
D4 TEETH (minor) — V4 survives ("52 passed in 111.91s"): the pager buttons' hint (`b.title` -> tooltips.js -> data-sf-hint; STAGE-E W2) read by no test.
D5 TEXT — onepager_links.js :184 "Every control of these pages is a form post and a reload": c3 -> /onepager 10 of 25 visible controls post nothing
   (DATA, EXCEL, ENLARGE, reset view, 4 frame buttons, 2 pager buttons); /onepager-compare 12 of 30.

RE-RUN ON THE BUILD (one pytest process per file, 62 files, out/musthold.out)
- deck file "52 passed in 112.95s"; page-space "44 passed in 470.98s"; onepager_browser 4, compare_browser 9, links_browser 45, deck_page 19,
  source 25, page 10, compare_page 18, links_resume 29 passed; tripwire "22 passed"; dd_line_ledger 36, r11 25, terminal_catch 8, render_throw 10,
  chartframe order 8, print_noprint 1, control census 59, inline handlers 7, airgap 5, csp 5, i18n 17, monolith 88, accessibility 12, axis_titles
  "35 passed, 3 skipped", tooltips 6; audit "12 xfailed" / "1 passed, 16 xfailed"; guards 8 / 12 / 5 / 179; page_hygiene 13, lodestar_pyz 36,
  lodestar_server 197, standing_rules 7; the other 23 readers of app.css green.
- Env-only (named, not chased): caption [3] / [40]; r10 [jarvis]. REBUILD NEEDED (expected): the wheel lockstep names exactly the four static files.
- GATE: ruff "All checks passed!"; format "2069 files already formatted"; mypy "no issues found in 195 source files"; bandit exit 0; node --check x3 ok.

QC-2 TEXT, executed: the pager's "a button switched off under the focus would swallow the keys" — with the hand-over cut by a route rewrite the focus
drops to the body and PageUp stops paging (the arrows still page): loosely true, not reported. Every other changed comment I could run is true.
QC-3 OF MY OWN PLAN, WHAT FELL: (1) `title` does not stay an attribute (tooltips.js moves it) -> probe re-aimed; (2) I first read V3+V4's one red as V3
caught — it was the reader's crash -> V4 alone, V3 with the reader mended in the copy; (3) my a3 windows cut K 3 -> 1, so the clamp to 2 is b1's line.
FOR THE LEAD (records, not Pj's defects): standing from earlier rounds — a One-Pager page with NO slide prints H5's whole page; a dark view's sheet
prints dark (seen); a Compare sheet names each file twice (poppler: 4 per sheet); a submit another script cancels would leave the key.
UNVERIFIED by me: a real print dialog and any browser but this Chromium; CI's fonts (D1's dates are this machine's; the odds are any machine's);
the docstring's "184 px in the fallback"; v1's MV3 against the blob test (my cap was spent); PLAN-R and CONTRACT not read whole.
