# Pj-v2 RETURN (second, independent verifier of Pj; Opus 5.5 per R-54) · 2026-12-08 11:52Z · VERDICT: FIX-NEEDED (0 PRODUCT, 2 TEETH, 1 TEXT)
wt/Pj @ H5 7c0fed12 (printed); import under wt/Pj/src (printed). Edited nothing there: sha256 of the six paths equal at 11:15Z and 11:51Z
(scratch/Pj-v2/out2/sha_start2.txt). Notes: notes/Pj-v2.md (a predecessor Pj-v2 stopped at 07:50Z; its oracle reused, re-run here).
Probes / printed lines: scratch/Pj-v2/{probes,out2,shots}. Mutants only in scratch/Pj-v2/mut (cp -r of wt; restored, cmp equal). No run alive. Memory: not used.
OWNS: app.css, onepager.js, onepager_compare.js, onepager_links.js, test_onepager_page_space_browser.py, NEW test_onepager_deck_browser.py: all Pj's.
Read: every changed src line, the page-space diff whole, the deck test whole (2340 lines). Since the first Pj-v2 run, src changed only by a links.js
COMMENT (fix-v1-r3). Every BUILD item of brief + addendum (A-F, LAST) and R-33/34/44/45/49/52 is built; no STOP.

MY ORACLE (probes/mine.py: sessions of my own rows; the oracle = the Python Deck objects of onepager_deck / onepager_compare_deck + timeline_source /
compare_source + _cui_marking — never the page's blob)
- a1 (out2/a1.out) TA K2, TB K2 (continued swimlane), CA K3 (continued x2, NEW/REMOVED rows, links on slides 1 and 3 + one across), TM / CM (five marks
  in FILE NAME, swimlane, task; sentinel column), T1 / C1 K1; CA in console, daylight, apollo, jarvis: buttons forward, ← back, → forward, no wrap,
  every slide's keys / items / labels / lanes / title / subtitle / links / legend == oracle page k, pager words/glyphs/place, headline / read-me K,
  picks by real clicks FROM on slide 1, TO on slide K, rings follow: "A1 ALL OK 381 checks".
- a2b (out2/a2.out) 10 sessions incl. UNCLASSIFIED (TU) and Spanish (CES): page.pdf Letter AND A4 sheets == K, every sheet landscape (792x612,
  842.88x595.92); pdftotext (LOCAL ONLY) per sheet: marking x2, source line x1 == oracle, "slide k of K", rows per sheet == rows on screen slide k;
  print-media DOM after 2 beforeprint: K sheets, only #opPrintPages shown, sheet k == oracle page k, strips class + text, no rings, sentinel nowhere,
  marks as text; after print no sheets, screen keeps slide K; /, /help, an empty page stay portrait: "A2 ALL OK 2603 checks".
- a3 (out2/a3.out) K = 1 SCREEN DOM, H5's four static files (page.route) vs the build's, same server: T1, C1, TM1, timeline-008, compare-039, two
  empty pages, a window that holds nothing — outerHTML, element count and a 17-property computed-style fingerprint of EVERY element EQUAL (T1's one
  line = the resource meter's width, not Pj's). K >= 2: the only difference is the note removed + the pager (3 elements). R-44's sheets on beforeprint only.
- a4 (out2/a4.out) one-shot on TA K2 / CA K3: title post from slide K -> slide K == oracle recomputed (store at doc start one integer, after none);
  a link added on slide K -> slide K, oracle links +1; reload -> slide 1: "A4 ALL OK 18 checks". LOOKED: shots/cm-letter-2.png, tu-a4-1.png (strips, slide
  whole, the line black on white with the marked names as text, UNCLASSIFIED green strips).

DEFECTS (each also found by Pj-v1-r3 11:14Z; confirmed here independently, not fixed at this head)
D1 TEETH: the Timeline's clamp of a kept index past the deck is held by ONE seed, "7" on a deck of 2 (7 % 2 == 1) | mut onepager.js `at = P ? was %
   P.length : 0` -> deck file "55 passed in 117.62s"; probes/b1_seed.py on MY TA (K 2): build seeds 1,2,3,4,5,7,99 -> 'Slide 2 of 2' all; mutant seeds
   2, 4 -> 'Slide 1 of 2' | the one-shot test (Timeline) seeds an EVEN index past the deck (2 and 4) and asserts the LAST slide by painted keys;
   the modulo mutant goes red by name.
D2 TEETH: R-45 / B6 "← / → do not page while .cf-scroll overflows" is held for → only (on slide 1, where ← is a dead end anyway) | mut links.js
   `if (scroll && ev.key === "ArrowRight" && scroll.scrollWidth > …) return;` -> "55 passed in 118.73s"; probes/b2_zoomleft.py zoomed on slide 2,
   ArrowLeft: build 'Slide 2 of 2' / 'Slide 2 of 3', mutant 'Slide 1 of 2' / 'Slide 1 of 3' | the keys test presses ← zoomed on slide 2 (both
   pages): not taken, slide 2 stays by painted keys; the mutant goes red by name.
D3 TEXT: deck test module docstring :29-34 "every test below was seen failing on H5 … except two … (no mutant was run against it …)" is false |
   H5 archive copy + this file, -rp: "PASSED …test_the_pdf_reader_takes_a_stream_by_its_length", census x2, blob — "4 passed"; v1's MV3 was run red
   against the blob test (Pj-v1-RETURN:39) | say what is true: the census x2, the blob test and the PDF-reader test (an instrument test, red on the
   old reader) pass on H5; the blob test's teeth are v1's MV3.

RE-RUN ON THE BUILD (one pytest per file, out2/musthold.out, 87 files): deck "55 passed in 114.75s"; page-space "44 passed in 436.26s"; tripwire
"22 passed"; deck_page 19, source 25, page 10, compare_page 18, links_page 41, links_browser 45, compare_browser 9, onepager_browser 4, resume_review 46,
surface_uid 29, links_resume 29, window_page 11, axis_titles "35 passed, 3 skipped", dd_line_ledger 36, r11 25, terminal_catch 8, accessibility 12,
inline handlers 7, airgap 5, csp 5, i18n 17, monolith 88, print_noprint 1, control census 59, render_throw 10, chartframe order 8, 17 guards green,
audit doc "1 passed, 16 xfailed" / tst 12 / ui 2 / web 5 xfailed, lodestar page_hygiene 13, pyz 36, server 197, the app.css readers green.
ENV-ONLY (named): caption [3] / [40]; r10 [jarvis]. REBUILD NEEDED (expected): installer lockstep names exactly app.css, onepager.js,
onepager_compare.js, onepager_links.js. GATE: ruff "All checks passed!"; format "2069 files already formatted"; mypy "no issues found in 195 source
files"; bandit exit 0; node --check x4 ok.
QC-2: app.css comment, links.js header and section 4, both boot comments TRUE (a2 / a3 / a4; fix-r3's d5 probe for the controls). Only D3 is false.

FINDING for the lead (not a K = 1 DOM difference): app.css `.cf-frame:fullscreen .op-host,.cf-frame.cf-max .op-host{max-width:none}` (fix-v1-r1, for
v1's PRODUCT D2) changes K = 1's FULL-SCREEN picture on screens wider than ~1436 px (the slide now stands inside its frame; at H5 it hung past it).
No ruling names it; the brief says "At K = 1 nothing changes on screen". Reverting it re-opens v1's D2. RECORD / rule.
STAGE E (from my probes; Fable re-checks): NUMBERS N1 / N3 deck::test_the_pager_walks_the_deck, ::test_each_slide_paints_its_own_links; N2 same test
(Timeline headline K; Compare read-me K); N4 deck::test_print_gives_every_slide_its_own_marked_sheet[5], ::test_a_list_of_one_item…[2]; N5 page-space
(R-34 x3 + C3 + C9: 44 + 64 decks, 96 + 139 slides); N6 / N13 RECORD (my CA slide 2 "(continued)" box; sheets say the document's count "154 items").
LAW 1 L1-L3 deck::test_print_gives…; L2 no-attribute: ::test_a_host_without_a_source_prints_no_source_line; L4 / L5 ::test_the_slides_and_the_sheets_carry_
the_marks_as_text[3] (PDF text: my poppler run, LOCAL ONLY, sentinel 0); L6 ::test_the_slide_shown_survives…, ::test_every_arrival_removes_the_key…[2],
::test_each_of_the_pages_own_forms…[2]; L7 print test's /help leg; L8 ::…not_handed_to_the_translator + ::…catalog_rewrites…; ink ::…reads_on_white[4].
UNVERIFIED: a real print dialog / other browsers; CI's fonts and timing; PLAN-R and CONTRACT not read whole; the natural (non-seeded) path to an index
past the deck on the Timeline.
