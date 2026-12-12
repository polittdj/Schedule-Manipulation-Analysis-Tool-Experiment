# Pj-v1-r2 notes (independent verifier, round 2)
- Tue Dec  8 06:10:24 UTC 2026 started. worktree HEAD = 7c0fed12 (H5) OK. status: 4 M src static, 1 M test, 1 ?? test. No predecessor notes.

- 06:25Z READ WHOLE: _COMMON-R4, RULINGS A178 (R-27..R-53), A177, A176, Pj.md, Pj-ADDENDUM (A-F, LAST), ATK-Pj-RETURN, ATK2-Pj-RETURN, ATK2-Pj-AMENDMENTS,
  G5-CRITIC-RETURN, G5-CRITIC2-RETURN, Ps-RETURN, STAGE-E-G5 Pj lines; Pj-RETURN, Pj-v1-RETURN, Pj-fix-v1-r1-RETURN, Pj-v1-r1-RETURN, Pj-fix-v1-r2-RETURN (testimony).
- EVERY CHANGED LINE READ: app.css (+40), onepager.js, onepager_compare.js, onepager_links.js (whole file), page-space test diff, deck test file whole (2113 lines).
- sha256 at start: deck test beb21f22 (== fixer r2's), app.css 464ec7c7, onepager.js 3b27be59, compare.js 60a06f68, links.js 832a9dec, page-space 5ef2c9db.
- OWNS check: 4 static + page-space test + NEW deck test: all Pj's (brief "You OWN"). OK.
PLAN (mine): gate; H5-scripts copy red-by-name; lens A probes a1 (pager/keys/links vs seam), a2 (print), a3 (one-shot), a4 (LAW 1 marks/sentinel); mutants (cap 4):
  V1 compare clamp dropped; V2 on-screen sheets display:none; V3 svg print-color-adjust dropped; V4 button title dropped / +1 tolerance.
- (clock note: the "06:25Z" above was a guess; real time then ~06:12Z.)
- 06:14Z IMPORT: /tmp/.../wt/Pj/src/schedule_forensics/__init__.py (under the worktree). GATE on the worktree: ruff "All checks passed!";
  format "2069 files already formatted"; mypy "Success: no issues found in 195 source files"; bandit exit 0; node --check x3 ok.
- 06:14Z scratch copies: $S/h5 (cp -r src tests pyproject; the 4 static files = `git show H5:` — blob hashes equal H5's, printed), $S/mut (cp -r).
- 06:14Z RUNNING (background, ONE process): h5 copy, deck file whole -> out/h5_deck.out. NEXT: page-space re-pinned subset on h5.
- probes written (not yet run): probes/lib.py, a1_numbers.py, a2_print.py, a3_oneshot.py, a4_law1.py, b1_mut.py, mutate.sh
  MUTANTS (cap 4): V1 Compare `arrival()` moved after the host check (key removed only when a slide is there) — F7 is tested on the Timeline only;
  V2 Compare clamp dropped (`at = P ? was : 0`); V3 sheets display:none on screen (F4 / ATK2 amendment 7: nothing asserts "laid out");
  V4 pager buttons' `title` dropped.
- 06:22Z LENS B red on H5's scripts BY NAME (h5 copy): deck file "49 failed, 3 passed in 458.00s" — the 3 = one_slide_has_no_pager x2 + blob_that_does_not_parse
  (green on H5 by design; teeth = builder's M1, v1's MV3). out/h5_deck.out lists the 49 by name.
- 06:28Z page-space re-pinned subset on h5: "9 failed, 1 passed, 34 deselected in 266.07s" (the 1 = [console-operator-var(--ink)-2-1], a one-slide pair). out/h5_ps.out.
- 06:30Z a1 (9 cases of mine, deck from the Python seam on its own session): 'A1 ALL OK 109 checks' — out/a1.out
- 06:31Z a2 (16 loads: K 3/3/1/1, UNCLASSIFIED, Spanish, 4 themes x2, Letter+A4, poppler local, DOM): 'A2 ALL OK 471 checks' — out/a2.out; / and /help portrait
- 06:31Z a3 (timeline-212 K 3, compare-312 K 3, from the LAST slide): 'A3 ALL OK 37 checks' — out/a3.out (title, data date, link add, link remove keep; reload, address, upload, swap, language, clear -> slide 1; empty window -> no slide, key found+removed)
- 06:32Z a4 (my marks list: 2 unselected sentinel columns, marks on the FIRST and LAST row, file named with marks; K 3 and K 1, both pages): 'A4 ALL OK 52 checks' — out/a4.out; poppler local: sentinel in no sheet
- 06:32Z b1 BUILD (out/b1_build.out): V1 site: Compare empty window from slide 3 -> store [] -> Show all dates -> 'Slide 1 of 3'. V2 site: window giving K 2 on
  compare-068 = (2026-12-13, 2029-09-14): from slide 3 -> 'Slide 2 of 2' painted. V3 site: sheets on screen ['block','hidden','fixed',960]; under a wider face
  the painter HELD [121 of 180, 99 of 157] texts to their cells. V4: title is moved by tooltips.js to data-sf-hint / data-sf-title (c1_title.py).
- 06:34Z TEXT probe c2_text.py (route rewrite, no file changed): comment "a button switched off under the focus would swallow the keys": hand-over REMOVED ->
  focus drops to body; arrows still page, PageUp from the (former) pager focus no longer pages. Loosely TRUE (the page keys are lost) — not a defect.
- 06:35Z MUTANT V1 SURVIVES: mut copy, deck file '52 passed in 110.67s'; behaviour (out/b1_V1.out): Compare, empty window from slide 3 leaves the key; Show all dates -> 'Slide 3 of 3' (build 'Slide 1 of 3'). TEETH defect.
- 06:38Z MUTANT V2 RED BY NAME: '1 failed, 51 passed in 140.94s' = test_each_of_the_pages_own_forms_keeps_the_slide_shown[compare] (behaviour: pageerror, no slide). The Compare clamp is held.
- 06:40Z V3+V4 in one copy: "1 failed, 51 passed in 109.78s" = name_cap[compare-full-width-k3] — NOT an assertion: `zlib.error: Error -5 ... incomplete or truncated stream`
  inside the TEST'S OWN `_pdf_paints` (regex `stream\r?\n(.*?)\r?\nendstream`: a deflate stream whose LAST byte is 0x0d loses it to `\r?`). => FINDING T-A.
- 06:45Z d1_zlib.py (BUILD, unchanged; the route's clock patched in memory; the test module's own _pdf_paints): 30 days from 2026-12-08, 540 page streams:
  RED on 2026-12-18 compare-068 Letter and on 2026-12-25 compare-039 A4 (2 of 540 ~ 1/256). The deck file's print tests read ~58 page streams a run.
- 06:46Z d2 (out/d2_clock.out): the BUILD's own test under pytest with only the route's clock moved in memory:
  clock 2026-12-18 -> "1 failed" test_print_gives_every_slide_its_own_marked_sheet[compare-k3] (zlib.error); clock 2026-12-25 -> "1 failed" [compare-k1];
  clock 2026-12-08 (today) -> "1 passed". DEFECT T-A confirmed (a test red by the calendar; ~1/256 per page stream, ~58 streams a run).
- 06:48Z MUTANT V4 SURVIVES: mut copy, deck file '52 passed in 111.91s'; behaviour: ‹ › lose [title -> data-sf-hint] (build 'Previous slide' / 'Next slide'; mutant None).
- 06:50Z MUTANT V3 SURVIVES on merit: mut copy with the instrument's zlib accident removed IN THE COPY: deck file "52 passed in 112.58s".
  Behaviour on the tests' OWN name-cap fixture, nothing injected (out/b2_V3.out vs out/b2_build.out): full-width n 130 per SHEET
  [texts, held, past the slide's right edge, px] BUILD [[159,1,0,-25] x2,[147,1,0,-25]] vs MUT [[159,0,1,441] x2,[147,0,1,441]]. TEETH defect (F4 / C7 untested).
- MUTANTS USED 4 of 4: V1 survive, V2 red by name, V3 survive, V4 survive. + T-A (instrument, red by the calendar).
- 06:51Z LOOKED (pdftoppm, shots/): unc-es-letter-2.png = an UNCLASSIFIED + Spanish Compare sheet 2: green "UNCLASSIFIED • NO CUI CONTROLS ASSERTED" strips top and
  bottom (English, the session's), the slide whole (dark view prints dark: the builder's record), the line black on white. marks-a4-1.png: the file names with
  the marks as text in the title and the line; purple CUI strips.
- 06:51Z RUNNING (background, one pytest per file): must-hold loop on the BUILD -> out/musthold.out (deck file, 4 POLARIS² browser files, deck_page, source,
  page, compare_page, links_resume, tripwire, static readers, audit, guards, hygiene, installer, standing rules, the 28 app.css readers, page-space LAST).
- DEFECTS SO FAR (all TEETH; product clean in lens A):
  T-A  `_pdf_paints` (deck test) loses a stream's last byte when it is 0x0d -> zlib.error -> red by the clock (d1, d2).
  T-B  V1: Compare's key removal on a no-slide arrival untested (F7 held on the Timeline only).
  T-C  V3: "sheets laid out off-screen" untested; on the test's own full-width pair the slide's subtitle runs 441 px off every sheet under the mutant.
  T-D  V4: the pager buttons' hint (title -> data-sf-hint) read by no test.
- QC-3 of MY OWN plan, what fell: (1) I assumed `title` stays an attribute — tooltips.js moves it to data-sf-hint/data-sf-title (c1_title.py) -> probe re-aimed.
  (2) I read the V3+V4 red as V3 caught — it was an instrument crash (zlib) -> separated: V4 alone, V3 with the reader mended in the copy.
  (3) "a button switched off under the focus would swallow the keys" I first read as false (keydown reaches the document) — the route-rewrite probe shows the
  focus drops to body and PageUp stops paging: loosely true, not reported.
- 07:13Z MUST-HOLD on the BUILD, one pytest per file, 62 files (out/musthold.out): deck "52 passed in 112.95s"; page-space "44 passed in 470.98s";
  onepager_browser 4, compare_browser 9, links_browser 45, deck_page 19, source 25, page 10, compare_page 18, links_resume 29 passed; tripwire "22 passed";
  dd_line_ledger 36, r11 25, terminal_catch 8, render_throw 10, chartframe order 8, print_noprint 1, control census 59, inline handlers 7, airgap 5, csp 5,
  i18n 17, monolith 88, accessibility 12, axis_titles "35 passed, 3 skipped", tooltips 6; audit tst "12 xfailed", doc "1 passed, 16 xfailed"; guards wp8 8,
  intake_manifest 12, browser_resolver 5, precommit_blocklist 179; page_hygiene 13, lodestar_pyz 36, lodestar_server 197, standing_rules 7; 23 other app.css readers green.
  ENV-ONLY (named, not chased): caption [3] / [40]; r10 [jarvis]. REBUILD NEEDED (expected): installer wheel lockstep names exactly app.css, onepager.js,
  onepager_compare.js, onepager_links.js ("content drifted").
- 07:15Z TEXT probe c3_controls.py: "Every control of these pages is a form post and a reload" (links.js :184) FALSE: /onepager 10 of 25 visible controls post
  nothing (DATA, EXCEL, ENLARGE, reset view, 4 frame buttons, 2 pager buttons); /onepager-compare 12 of 30. => TEXT defect.
- 07:15Z c4_enlarge.py (my own; ⛶ ENLARGE pressed by no test): both pages, 1440 and 1920: the pager is inside the enlarged panel, → shows slide 2 as the seam's,
  Escape leaves slide 2 and one svg, pageerrors []. Product holds.
- END STATE: wt/Pj status = the same six paths, HEAD H5, sha256 unchanged (I edited nothing there). No run of mine alive.
- 07:18Z RETURN written: notes/Pj-v1-r2-RETURN.md. VERDICT FIX-NEEDED (0 PRODUCT, 4 TEETH, 1 TEXT). DONE.
