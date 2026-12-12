# PjAB RETURN — independent verifier of Pj (G5), Opus 5.5 · 2026-12-08 16:26Z · VERDICT: FIX-NEEDED (product clean; 3 TEETH, 2 TEXT)
Worktree wt/PjAB HEAD 7c0fed12 == H5 (printed); import under the worktree (printed). Notes notes/PjAB.md; probes / outputs scratch/PjAB/{probes,out}/.
H5 copy = cp -r of the worktree + `patch -R` of `git diff H5 -- src/` (diff -rq: exactly the 4 static files). Mutants in scratch/PjAB/mut, restored after each.
Not readable in my sandbox: ATK2-Pj-AMENDMENTS.md, STAGE-E-G5.md, G5-CRITIC2-AMENDMENTS.md (judged from R-52 + the addendum).

ALWAYS (1) changed files: app.css, onepager.js, onepager_compare.js, onepager_links.js, test_onepager_page_space_browser.py (M), test_onepager_deck_browser.py (new) — all in Pj's OWNS. (2) every changed line read.
(3) Brief + addendum A-F + R-33/R-44/R-45/R-49/R-52 items: all built as amended; nothing STOPPED.

LENS A (my own probes, real Chromium, the BUILD; the deck from MY call of onepager_deck / onepager_compare_deck + deck_json):
- pager: t005 K2 [58,52], t017 K2 links [1,0], t014 K2 links [0,1], c068 K3, c035 K2 links [1,0]: painted keys == seam page k, links == page k,
  "Slide k of K", subtitle "slide k of K", Timeline headline K == pager K, blob == seam, note gone; t008 / c039 K1: no pager, no blob. errors [].
- one-shot, both pages from the last slide: title / today / links add / links REMOVE keep it (store at document start = ONE integer, after boot []);
  reload -> 1; Swap -> 1; window that leaves rows off -> clamped; window that holds nothing -> key removed; Show all -> 1; Clear -> no slide, store [].
- print via page.pdf (real beforeprint): t005 2, c068 3, t008 1, c039 1, UNCLASSIFIED 2, Spanish c068 3, UNCLASSIFIED+Spanish t008 1 sheets — Letter
  792x612 / A4 843x596 every sheet; per sheet marking 2 + ONE line == served data-source (pdftotext, LOCAL ONLY); only #op(c)PrintPages shown under
  print; line ink rgb(0,0,0) on white, console/daylight/apollo/jarvis, both pages (21:1); strips print-color-adjust exact.
- LAW 1, my own list (file 'Lane & "Q" <b>'s v2.xlsx', marks task+lane, sentinel col G every row), timeline K3/K1, compare K3/K1: sentinel in no
  spelling in html / text / sheet html / sheet text (pdftotext S1: 0); sheet <b>/<script> 0; the file name whole in every line.
- normal page at 1280/1500/1920/2560 px: cf-scroll never overflows, → pages. PASS on every Lens A line.

LENS B: deck file H5 "32 failed, 3 passed in 448.46s" (the 3 = census x2 + blob test, green by design as the docstring says) -> build "35 passed in
65.44s". Page-space re-pinned set H5 "9 failed, 1 passed, 34 deselected" (passed: [console-operator-var(--ink)-2-1], K=1) -> build file "44 passed in 450.08s".
My mutants (4): MB note removed before the blob decides -> test_a_deck_blob_that_does_not_parse… RED BY NAME (the builder's untested teeth hold).
MA, MC, MD SURVIVE with a behaviour change (defects 1-3).

GATE: ruff "All checks passed!"; format "2069 files already formatted"; mypy "no issues found in 195"; bandit exit 0; node --check x3 ok; .catch( 0.
MUST HOLD, one process per file: 23 files green (deck_page 19, source 25, browser 4, compare 9, links 45, census 59, r11 25, dd_line 36, axis 35+3s,
guards 3, airgap, i18n, print_noprint, …); caption [3]/[40] ENV-ONLY; tripwire record_2_2 "22 passed"; installer wheel lockstep red naming exactly the 4
static files -> REBUILD NEEDED (expected; no pyz member).

DEFECTS
1 TEETH: dropping Alt / Meta from the key guard survives | mut: -k "keys_page or full_screen" -> "3 passed"; pG_alt: build Alt+→ / Meta+→ "Slide 1 of 2",
  mutant "Slide 2 of 2" (Alt+← is the browser's Back) | the keys test presses Alt+→ and Meta+→ (and Alt+← on slide 2) and asserts the slide does not change.
2 TEETH: widening the one-shot forms (KEEP = /^\/[a-z]+$/) survives | mut: -k "survives_one_form_post or own_forms_keeps" -> "3 passed"; pH_swap:
  c068 slide 2 + Swap: build "Slide 1 of 2", mutant "Slide 2 of 2" | a test posts Swap (Compare), Clear and the upload form's own submit button from
  slide k >= 2 and asserts the store at arrival is "[]" and slide 1 is shown.
3 TEETH: the overflow rule's threshold (+1 -> +200) survives | mut: same -k -> "3 passed"; pI_pan 900x900, one Zoom in, sw/cw 723/578: build → stays
  "Slide 1 of 2" (pans), mutant "Slide 2 of 2" | the zoom leg also runs where one zoom step overflows by well under 200 px (e.g. 900 px wide) and → pans.
4 TEXT: onepager_links.js header "EVERY print of either page is one marked landscape sheet per slide" and app.css "either page prints ONE MARKED
  LANDSCAPE SHEET PER SLIDE" are false on a page with no slide | pJ: a window that holds nothing prints 6 PORTRAIT sheets, marking [1,0,0,0,0,1]
  (same on H5) | the two comments say the sheets are built only when the page draws a slide; a page with none prints as before.
5 TEXT: onepager_links.js section 4 "nothing here counts, measures or words anything but 'Slide k of K'" | the key rule measures .cf-scroll
  (scrollWidth > clientWidth + 1) and the pager words "Previous slide", "Next slide", "Slides" | say what it does: no count or word of the deck's own.

FOR THE LEAD: (a) LAW 1, PRE-EXISTING at H5 and outside R-44's per-slide rule: the no-slide page (window holds nothing) prints 6 sheets whose middle 4
carry task names and NO marking strip — rule an owner (Pj, Pe or stage F). (b) builder's full-screen finding re-measured: overflow 32 px at 1500, 193 at 1920.
UNVERIFIED: the PDF text layer on CI (poppler local only); a real print dialog; browsers other than this Chromium.
