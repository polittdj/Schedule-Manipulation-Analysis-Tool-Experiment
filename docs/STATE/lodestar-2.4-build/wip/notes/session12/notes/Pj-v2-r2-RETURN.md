# Pj-v2-r2 RETURN (second independent verifier of Pj, after Pj-fix-v2-r2; Opus 5.5 per R-54) · 2026-12-08 14:28Z · VERDICT: PASS (0 PRODUCT, 0 TEETH, 0 TEXT)
wt/Pj @ H5 7c0fed12 (printed); import under wt/Pj/src (printed). Edited nothing there: sha256 of the six paths equal at start and end
(scratch/Pj-v2-r2/sha_start.txt). Notes notes/Pj-v2-r2.md; probes / printed lines / shots scratch/Pj-v2-r2/{probes,out,shots}. No run alive. Memory: not used.
OWNS (status + diff --stat 461+/19-): app.css, onepager.js, onepager_compare.js, onepager_links.js, test_onepager_page_space_browser.py, NEW
test_onepager_deck_browser.py — all Pj's. Every changed line read (src diff whole, the deck test's 2471 lines, the page-space diff). Every BUILD item
of brief + addendum (A-F, LAST) and R-33/34/36/44/45/49/52 is built; no STOP.

MY ORACLE (probes/mine.py; sessions of MY rows through load_list / load_compare / edit_links; expected values from the Python seams onepager_deck /
onepager_compare_deck (deck_json), timeline_source / compare_source, _cui_marking — never the page's blob):
TA Timeline K2 [68,57], "Ground Segment Integration" continued on slide 2, links [1,1] + one ACROSS 1->2; CA Compare K3 [45,45,43], a swimlane
continued on slides 2 and 3, a REMOVED and a NEW row, links [1,0,1] + one across 1->3; TM Timeline K2: FILE `Area & "Team" <b>'s.xlsx`, a swimlane
and a task named with the five marks (+ `</script>`), a sentinel in an unselected column; T1 / C1 K = 1.
- A1 drive.py (out/drive1.out, "523 ok 0 bad" + T1/C1 "74 ok 0 bad"): blob == seam; served data-source == oracle line; note served iff K >= 2 and
  removed; pager after .cf-frame, "Slides", ‹ "Previous slide", "Slide 1 of K", › "Next slide"; EVERY slide by Next, by ←, by →, PageUp/PageDown
  from the pager: painted keys, items, subtitle lines ("slide k of K"), title, lane lines incl. "(continued)", links (pred, succ, kind) == oracle
  page k; no wrap; a pick FROM on slide 1, TO on slide K: rings [1,0] -> [0,0] -> [0,1] -> back [1,0], a middle slide [0,0], both selects set;
  four themes walked on TA and CA (LOOKED: CA daylight slide 3, TA jarvis slide 2 — pager legible under the frame, off the slide).
  PRINT from the LAST slide: only #op(c)PrintPages shown, K sheets, strip / slide / source / strip, strips == _cui_marking with data-no-i18n,
  ONE line == oracle source in rgb(0,0,0), no rings, sheet k == oracle page k; page.pdf Letter AND A4: K page objects, every MediaBox landscape;
  pdftotext (LOCAL ONLY) per sheet: marking x2, the line x1, "slide k of K", no sentinel; after print no sheets, the screen keeps slide K.
  ONE-SHOT: title post from slide K -> slide K == oracle (store at document start [[key, "K-1"]], none after); reload -> slide 1.
  TM LAW 1: sentinel in no byte of the response, DOM, sheets, pdftext; marks whole as TEXT on the last slide and the last sheet only; no b/script
  element made; every sheet's line holds the marked FILE name whole.
- RED of my oracle: H5's four static files served by route -> TA "BAD pager after frame / pager words / note removed"; T1/C1 "41 ok 38 bad"
  (no sheets; PDF portrait, 2 / 5 / 4 sheets) — out/drive_h5_red*.out.
- K = 1 SCREEN DOM, H5's scripts vs the build's, same server, warm GET, no pointer (probes/k1dom.py, out/k1dom.out): T1, C1, timeline-008,
  compare-039, empty Timeline, empty Compare, a window holding nothing (no slide), a window cutting CA to ONE slide: element count, outerHTML and a
  19-property computed style of EVERY element EQUAL in all 8. The method's teeth: TA K2 / CA K3 differ by exactly the note removed + the pager.
  K = 1 full screen (native, fallback) and ENLARGE at 1920x1080 (k1full.py): measures equal to H5's (host capped 1400 px; svg 1835 @242).

LENS B — TEETH
- H5 copy (git archive + the deck test): "49 failed, 8 passed in 451.42s", PASSED == pdf_reader, census x2, blob, one_slide_in_full_screen x4:
  the module docstring's "EIGHT" is TRUE (out/h5_deck.out).
- My mutants (scratch copy, restored by cmp), each RED BY NAME: Va markAgain before the repaint -> a_link_is_picked_across_slides[timeline],
  [compare]; Vb afterprint listener dropped -> print_gives…[timeline-k2]; Vc the count without data-no-i18n -> …not_handed_to_the_translator.
- EQUIVALENT (not a defect): keydown's `ev.defaultPrevented` clause — no script loaded on these pages prevents an arrow / page key (grep of the 25).

RE-RUN ON THE BUILD (one pytest per file): deck "57 passed in 134.47s"; page-space "44 passed in 425.33s"; 66 must-hold files (out/musthold.out):
tripwire record_2_2 "22 passed"; onepager_browser 4, compare_browser 9, links_browser 45, deck_page 19, source 25, page 10, compare_page 18,
links_page 41, resume_review 46, surface_uid 29, links_resume 29, terminal_catch 8, inline handlers 7, airgap 5, csp 5, print_noprint 1, control
census 59, render_throw 10, chartframe order 8, i18n 17, dd_line_ledger 36, r11 25, monolith 88, lodestar_pyz 36, lodestar_server 197, the 29
app.css readers, guards 12/5/8/179, standing_rules 7, audit "12 xfailed" / "1 passed, 16 xfailed", page_hygiene 13. ENV-ONLY (named): caption
[3]/[40], r10 [jarvis]. REBUILD NEEDED (expected): installer lockstep names exactly app.css, onepager.js, onepager_compare.js, onepager_links.js.
GATE: ruff "All checks passed!"; format "2069 files already formatted"; mypy "no issues found in 195 source files"; bandit exit 0; node --check x3 ok.
QC-2 TEXT: app.css comment (deck-only full-screen rule; K = 1 keeps the old hang — measured 2077/1884 at 1920; no-slide page prints whole),
links.js header + section 4, both boot comments, the deck test's docstrings (EIGHT on H5), the page-space C9 docstring: TRUE by my runs.

STAGE E (Fable re-checks; my probes agree): NUMBERS N1/N3 deck::test_the_pager_walks_the_deck, ::test_each_slide_paints_its_own_links; N2 same
test (Timeline headline K; Compare read-me K); N4 deck::test_print_gives_every_slide_its_own_marked_sheet[5], ::test_a_list_of_one_item…[2],
::…name_cap…[5]; N5 page-space (R-34 x3 + C3 + C9: 44 + 64 decks, 96 + 139 slides, none dropped); N6 RECORD; N13 RECORD (every sheet says the
DOCUMENT's count: "125 items" on TA's sheets of 68 and 57). LAW 1 L1-L3 deck::test_print_gives…; L2 ::test_a_host_without_a_source…; L4/L5
::test_the_slides_and_the_sheets_carry_the_marks_as_text[3] (PDF text: pdftotext LOCAL ONLY); L6 ::…survives_one_form_post…, ::…every_arrival…[2],
::…own_forms…[2], ::…kept_index…[2]; L7 the print test's /help leg; L8 ::…not_handed_to_the_translator + ::…catalog_rewrites…; ink ::…reads_on_white[4].
RECORDS (standing, not Pj's defects): K = 1 full screen keeps H5's sideways hang past ~1436 px; a no-slide page prints H5's whole page; a dark
view's sheet prints dark; a Compare sheet names each file twice (line + slide subtitle); a cancelled submit would leave the one-shot key.
MISTAKE of mine, no effect: one python3 text-edit one-liner (writing mutant copies in scratch) ran while my H5 pytest was alive.
UNVERIFIED: a real print dialog / other browsers; CI's fonts and timing; PLAN-R / CONTRACT not read whole.
