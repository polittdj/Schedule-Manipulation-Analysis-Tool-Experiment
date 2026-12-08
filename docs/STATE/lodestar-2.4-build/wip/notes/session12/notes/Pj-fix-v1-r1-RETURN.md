# Pj-fix-v1-r1 RETURN (fixer of Pj after Pj-v1; two agents — the first stopped by a container restart at 02:26Z) · 2026-12-08 03:36Z
STATUS: FIXED — D1 … D9 all nine; nothing refuted, nothing stopped, no OWNS-CHANGE. wt/Pj @ H5 7c0fed12 (printed); import under wt/Pj/src (printed).
Files the fixer changed (all Pj's): web/static/app.css (D1, D2 rules; D9 text), web/static/onepager_links.js (COMMENTS only: D8, D9),
tests/web/test_onepager_deck_browser.py (35 -> 52 tests). Notes notes/Pj-fix-v1-r1.md; probes / outputs / shots scratch/Pj-fix-v1-r1/.

PRODUCT
D1 app.css print: `.op-print-page{display:flex;flex-direction:column;height:100vh}`, strips and line `flex:none`, `.op-print-host{flex:0 1 auto;
   min-height:0}`, the svg `max-height:100%` — a sheet is one page tall and the SLIDE yields (smaller, whole, centred); the line is never cut.
   RED (build as judged): -k "name_cap or full_screen" "10 failed, 2 passed" (`('A4', 2, 'sheets for', 1, 'slides')`, `('A4', 6, … 3 …)`) -> GREEN
   "28 passed" with every print test. NEW test_a_source_line_at_the_name_cap_prints_whole_on_one_sheet_per_slide[5 ids]: two 120-char names in
   full-width AND W / M glyphs, Compare K 1 / K 3 + Timeline: PDF sheets == K on Letter, A4, Legal, A5, each sheet painting; print-media DOM on four
   page shapes: strip, slide, WHOLE line (== data-source as served, not cut), strip inside a sheet no taller than the page; the slide yields on a low
   page and not on a tall one. Probe (local poppler) 3 cases x 5 papers: sheets == K, marking 2 + line 1 per sheet. LOOKED 3 sheets (A4 cap, A5, Letter).
   WIDER THAN THE DEFECT (found by QC-3): before, Legal printed 3 sheets per slide and A5 2 with ANY names — cured by the same rule, held by the test.
D2 app.css `.cf-frame:fullscreen .op-host,.cf-frame.cf-max .op-host{max-width:none}`. test_full_screen_pages_with_the_keys now 7 ids (1280 / 1500 /
   1920 wide, both pages, native AND the .cf-max fallback): → slide 2, ← slide 1, the frame does not scroll sideways. RED: 5 wide ids `'Slide 1 of 2'
   == 'Slide 2 of 2'`. NEW test_one_slide_in_full_screen_stands_inside_its_frame[4]: the rule at K 1 (cap back after ✕).
   RECORD: K 1's full-screen picture on a screen wider than ~1436 px changes too (the slide fits; at H5 it hung 193 px off the frame).
TEETH (each named mutant + twins RED BY NAME in a scratch copy; out/mut_*.out; re-run on the final tree)
D3 `_on_paper` (every sheet of every print test, under print media: sheet, strips, slide, line, svg visible, displayed, opacity 1, a box inside the
   page's width and the sheet, in order, strips in the banner's own ink) + `_pdf_paints` (the PDF's own paint operators per sheet).
   MV1 -> "17 failed, 3 passed" `(0, 'sheet', 'hidden', True)`; twins opacity 0, sheets left off-screen, slide hidden, line display:none, strip ink
   transparent, svg display:none: print_gives x5 each.
D4 NEW test_no_other_form_and_no_other_arrival_keeps_the_slide_shown[timeline|compare]: EVERY form of the page at a submit (the four keep ONE
   integer; clear, upload, swap, language, target, wipe: nothing), and real arrivals from the LAST slide (language change; Compare Swap -> slide 1 of
   a deck of >= 2, store [] at document start). MV2 -> both ids; twins +swap, +clear, +upload, chrome forms, links dropped: red.
D5 the keys test presses Shift / Control / Alt / Meta with → (slide 1), ← (slide 2), PageDown / PageUp (from the pager), both pages: count stays,
   key not taken, url unchanged. MV4 -> 2 ids `('Alt', 'ArrowRight')`; twins ctrl, shift, meta alone, arrows-only, page-keys-only: red.
D6 `_CENSUS` leaves `.cf-tip` out by name; the test then moves the pointer ON PURPOSE and reads again (same count, same ids). RED: the census
   counting the tip `(628, 627)` / `(978, 977)`. Literal on H5's scripts: (627, 67b71b47…) / (977, a2694cc0…) equal. 100 loads per page: ONE value
   (`{(977, …): 100}`), the browser's own tip present in 5 of the 200.
D7 `_SCROLL_ENDED` (scrollY still for 12 frames and 250 ms) before the scroll-back, scrollY == 0 asserted, the spot inside the window asserted.
   RED made deterministic: without the wait `assert 663 == 0` / `765 == 0`, twice. THE FILE x12 IN A ROW, own order: "52 passed" each (85-91 s).
TEXT (probes/text_claims.py: comments read from a tree, behaviour run on the build): pre-fix `D8 VERDICT FALSE`, `D9 VERDICT FALSE` -> `TRUE`, `TRUE`.
D8 section 4 names its four words. D9 both sentences say "a page that draws a slide" and that a no-slide page builds no sheet and prints whole.

RE-RUN, one process per file: page-space "44 passed in 395.43s"; 86 must-hold files green but env-only caption [3] / [40], r10 [jarvis]; tripwire
"22 passed"; deck_page 19, source 25, lodestar_server 197, lodestar_pyz 36 passed. REBUILD NEEDED (expected): the wheel lockstep names my 4 static files.
GATE: ruff "All checks passed!"; format "2069 files already formatted"; mypy "no issues found in 195 source files"; bandit exit 0; node --check x3 ok.
STAGE-E (D = the deck file) — N4 adds D::test_a_source_line_at_the_name_cap…[5] (sheets == K at the cap, four papers); L1 / L2 add the same test and
`_on_paper` in every print test (strips and line SHOWN on paper); L6 adds D::test_no_other_form_and_no_other_arrival_keeps_the_slide_shown[2].
QC-3, WHAT FELL: (1) "only A4 spills": Legal and A5 spilled with any name; (2) my first strip-ink twin was EQUIVALENT (base.css outranks it) —
re-written, red; (3) two bugs in my own text probe (fixed, re-run on both trees); (4) my own "no sheet ever spills" -> stated as tested.
UNVERIFIED: a real print dialog and any browser but this Chromium (100vh as the page's height; named pages); the PDF text layer on CI (poppler is
local only); CI's timing; a paper so small that strips + line alone pass its height. The first agent's premise probes read, not all re-run by me.
FOR THE LEAD: a One-Pager page with NO slide still prints H5's whole page (Compare under an empty window: 15 of 17 sheets unmarked) — not a defect
given to me; now SAID in both comments; stage E. A dark view's sheet prints dark (unchanged).
MISTAKE OF MINE, no effect: I tried to stop my own must-hold run with a process pattern that would also have matched the other stage's pytest; the
permission check refused it and nothing was stopped. No run of mine is alive.
