# Pj-v2-r1 RETURN (second independent verifier of Pj, after Pj-fix-v2-r1; Opus 5.5 per R-54) · 2026-12-08 13:12Z · VERDICT: FIX-NEEDED (1 PRODUCT, 0 TEETH, 0 TEXT)
wt/Pj @ H5 7c0fed12 (printed); import under wt/Pj/src (printed). I edited nothing there: sha256 of the six paths equal at start and end
(out/sha_start.txt, sha_end.txt). Notes notes/Pj-v2-r1.md; scratch/Pj-v2-r1/{probes,out,shots,mut}. No run alive. Memory: not used.
OWNS (status + diff --stat): app.css, onepager.js, onepager_compare.js, onepager_links.js, test_onepager_page_space_browser.py, NEW
test_onepager_deck_browser.py — all Pj's. Read: every changed src line; the page-space diff whole; the deck test whole (2426 lines).
Every BUILD item of brief + addendum (A-F, LAST) and R-33/34/36/44/45/49/52 is built; no STOP.

MY OWN ORACLE (probes/mysess.py, build_sessions.py: Excel sessions of my making; expected values from the Python seams onepager_deck /
onepager_compare_deck + timeline_source / compare_source + _cui_marking — never the page's blob). TA Timeline K4 [111,86,63,70], a swimlane
continued twice, links [1,0,0,1] + one across slides 1->3; CA Compare K3, continued lane, NEW/REMOVED rows, links [1,1,0] + one across;
TM K2 / TM1 K1 / CM K2: the five marks in the FILE name (`Area & "Team" <b>'s.xlsx`), a swimlane and a task, sentinel column; T1 / C1 K1; TU K2 UNCLASSIFIED.
- A1 (out/a1.out) screen: blob + note served iff K>=2, served data-source == oracle line, pager iff K>=2 right after the frame (role, label,
  ‹ › aria-labels, ends disabled, no wrap), note gone; EVERY slide by Next, by ←, by →, by Prev: label, painted keys, items, subtitle, link
  count, lane names (incl. "(continued)"), title == oracle page k; headline "on K slides" (Timeline) / read-me K (Compare); FROM picked on slide 1,
  TO on the last slide by real clicks, rings follow the slide shown, a fresh pick after four page changes; CA slide 2 in four themes: 441 ok,
  1 bad = MY probe (a hovered jarvis button's translucent ground read as opaque; LOOKED shots/pager-jarvis.png: legible).
- A2 (out/a2.out) print, from the LAST slide: print-media DOM after 2x beforeprint: only #op(c)PrintPages shown, K sheets, sheet k == oracle
  page k (keys, items, links, subtitle, lanes), strips class+text == _cui_marking (UNCLASSIFIED too), data-no-i18n, print-color-adjust exact, ONE
  line == oracle source, its ink black, no rings, sentinel nowhere, marks whole as text, no <b>; afterprint clears; the screen keeps slide K.
  page.pdf Letter AND A4: sheets == K, all landscape (792x612, 842.9x595.9); pdftotext (LOCAL ONLY) per sheet: marking x2, the line x1,
  "slide k of K", no sentinel; /help and / stay portrait: 370 ok 0 bad. LOOKED shots/ca-letter-2.png, tm-a4-1.png (strips, slide whole, line).
- A3 (out/a3.out) K = 1 SCREEN DOM, H5's four static files (page.route) vs the build's, same server, warm GET, no pointer: T1, C1, TM1, empty
  Timeline, empty Compare, a window holding nothing — outerHTML, element count and a 17-property computed style of EVERY element EQUAL (the
  resource meter's live values blanked). K4: the note removed + the pager, nothing else.
- A4 (out/a4.out) one-shot on TA / CA from the last slide: title post -> slide K (store at document start == ONE integer K-1, empty after),
  keys == oracle with the new title; reload -> 1; a link added on slide 2 -> slide 2, drawn there (+1); a window to K = 1 -> no pager: 32 ok 0 bad.
- A5 (out/a5.out) no-slide pages print whole, portrait, as H5 (1 / 2 / 2 sheets): the comments' claim TRUE. A6: ENLARGE overlay -> → pages.

DEFECT
D1 PRODUCT — K = 1's FULL-SCREEN picture differs from H5, and no ruling names it (the brief: "At K = 1 nothing changes on screen"; C7). app.css
   `.cf-frame:fullscreen .op-host,.cf-frame.cf-max .op-host{max-width:none}` (fix-v1-r1, for v1's K>=2 D2) applies at EVERY K | probes/fs_scope.py
   (out/fs_scope.out) T1 1920x1080 native: H5 `[2077, 1884, '1400px']` vs build `[1884, 1884, 'none']` (fallback 2064/1880 vs 1880/1880; C1 the
   same); LOOKED shots/fs-k1-H5.png (the slide pushed right and cut at the frame's edge) vs fs-k1-build.png (whole) | K = 1 full screen equals H5's
   (host capped at 1400 px) while K >= 2 keeps the slide inside its frame — PROBED inside Pj's OWNS: the same rule scoped to a frame followed by
   the pager, `.cf-frame:fullscreen:has(+ .op-pager) .op-host,.cf-frame.cf-max:has(+ .op-pager) .op-host{max-width:none}`, served by route: T1/C1
   == H5's measures (scroll widths, the 1400-px cap) in both modes, TA/CA no overflow and → pages; `test_one_slide_in_full_screen_stands_inside_its_frame` re-pinned to H5's
   picture, the app.css comment and that docstring ("at EVERY K") made true — OR the lead RULES the K = 1 cure in (it fixes an H5 clipping;
   Pj-v2's FINDING, fix-v1-r1's RECORD), and this defect closes with no change.

TEETH (my mutants, scratch copy, each red BY NAME): MA go() without the dead-end return -> keys x2 + full_screen x7 "9 failed, 4 passed"
(out/mut_MA.out); MB sheets rotated to start at the slide shown -> own_forms[compare], marks_as_text[timeline-three-slides|compare-three-slides]
"3 failed, 54 passed" (out/mut_MB.out). The module docstring's "FOUR pass on H5" re-run on my own H5 copy: "53 failed, 4 passed in 449.45s",
PASSED == pdf_reader, census x2, blob (out/h5_rp.out): TRUE.
RE-RUN ON THE BUILD (one pytest per file): deck "57 passed in 121.63s"; page-space "44 passed in 430.37s"; tripwire "22 passed"; r11 25,
dd_line_ledger 36, axis_titles "35 passed, 3 skipped", terminal_catch 8, accessibility 12, inline handlers 7, csp 5, airgap 5, deck_page 19,
source 25, page 10, compare_page 18, links_resume 29, intake_manifest 12, browser_resolver 5, print_noprint 1, control census 59, render_throw 10,
chartframe order 8, onepager_browser 4, compare_browser 9, links_browser 45, audit tst "12 xfailed", doc "1 passed, 16 xfailed", page_hygiene 13,
lodestar_pyz 36, lodestar_server 197. ENV-ONLY (named): caption [3] / [40]. REBUILD NEEDED (expected): installer lockstep names exactly app.css,
onepager.js, onepager_compare.js, onepager_links.js. GATE: ruff "All checks passed!"; format "2069 files already formatted"; mypy "no issues found
in 195 source files"; bandit exit 0; node --check x3 ok. No new .catch( / setInterval( / innerHTML; app.css adds tokens only.
QC-2: section-3/4 comments, both boot comments, app.css comment, the deck test's docstrings and _page_expects' TRUE by A1-A6 / the H5 run;
only app.css's and the K = 1 full-screen test's "every K" sentences move with D1's fix.
STAGE E (Fable re-checks; my probes agree): NUMBERS N1/N3 deck::test_the_pager_walks_the_deck, ::test_each_slide_paints_its_own_links; N2 same
test (Timeline headline K, Compare read-me K); N4 deck::test_print_gives_every_slide_its_own_marked_sheet[5], ::test_a_list_of_one_item…[2],
::…name_cap…[5]; N5 page-space (R-34 x3 + C3 + C9: 44 + 64 decks, 96 + 139 slides); N6 RECORD (the change-summary box per part: not measured by me); N13 RECORD
(every sheet says the document's count: "330 items" on TA's four). LAW 1 L1-L3 deck::test_print_gives…; L2 ::test_a_host_without_a_source…;
L4/L5 ::test_the_slides_and_the_sheets_carry_the_marks_as_text[3] (PDF text: my pdftotext, LOCAL ONLY, sentinel 0); L6 ::…survives_one_form_post…,
::…every_arrival_removes_the_key…[2], ::…own_forms…[2], ::…kept_index…[2]; L7 the print test's /help leg; L8 ::…not_handed_to_the_translator +
::…catalog_rewrites…; ink ::…reads_on_white[4].
UNVERIFIED: a real print dialog / other browsers; CI's fonts and timing; PLAN-R / CONTRACT not read whole; the clamp to a windowed K' >= 2 on MY decks.
