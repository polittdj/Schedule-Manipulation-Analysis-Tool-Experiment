# Pj-v1-r1 RETURN (independent verifier of Pj after Pj-fix-v1-r1, G5) · 2026-12-08 04:28Z · VERDICT: FIX-NEEDED (0 PRODUCT, 3 TEETH, 0 TEXT)
wt/Pj @ H5 7c0fed12 (printed); import under wt/Pj/src (printed). I edited nothing there (status: the same six paths; diff --stat 454+/19-).
Notes notes/Pj-v1-r1.md; probes scratch/Pj-v1-r1/probes, printed lines scratch/Pj-v1-r1/out, shots beside them. No run alive. Nothing from memory used.
OWNS: app.css, onepager.js, onepager_compare.js, onepager_links.js, test_onepager_page_space_browser.py, NEW test_onepager_deck_browser.py — all Pj's.
Every changed line read (src diff 338 lines, the deck test file's 1901, the page-space diff). Every BUILD item of brief + addendum (A-F, LAST) +
R-33 / 36 / 44 / 45 / 49 / 52 is built; no STOP. v1's D1-D9 are fixed (checked by my own runs, below).

LENS A — THE PRODUCT HOLDS (my probes; the deck from the PYTHON seam on a session of its own; my cases, none of the tests' six)
- a1 "A1 ALL OK", 10 cases (timeline-107 K 3, -071 K 2 links [2,1], -122 K 3 links [0,1,0], -149, -114 K 1; compare-305 K 3, -053 K 2 links [1,2],
  -276 links [0,1], -158, -110 K 1): pager K, "Slide k of K", painted keys == seam page k, items, links (pred, succ, kind) per slide, subtitle; blob ==
  seam; headline K == K (Timeline), read-me K == K (Compare). Census by the seam: 44 + 64 decks, 96 + 139 slides (= the page-space test's numbers).
- a2 "A2 ALL OK" (print-media DOM + page.pdf page objects + local poppler; printed from the LAST slide): K 2 / K 3 / K 1 x2, UNCLASSIFIED, Spanish,
  both: sheets == K on Letter AND A4, each 792x612 / 842.88x595.92; per sheet the session's own marking x2, the served data-source x1; only the
  sheets print; the screen keeps its slide. WIDER THAN THE TESTS: A3, Tabloid, Legal, A5 and the dialog's scale 0.5-2.0: sheets == K, (2, 1) per
  sheet. The line's ink rgb(0,0,0) on white, 21:1, in four themes on a Timeline K 2, a Compare K 3 and a Compare K 1.
- a3 "A3 ALL OK" (both pages, from the last slide): /title, /today, /links add, /links remove keep it (store at document start = ONE integer,
  after boot none); plain reload, away and back, history back + forward, upload, Compare swap -> slide 1; a window leaving rows off -> clamped; a
  window that holds nothing -> no slide, key removed; "Show all dates" -> slide 1.
- a4 "A4 ALL OK" (my own marks list, TWO unselected sentinel columns, K 3 and K 1, both pages): no sentinel in any spelling in the print-media DOM
  (sheets and whole document) nor in pdftotext; five marks (task, swimlane, FILE NAME) whole as text, <b>/<i>/<script> 0; ONE line == served.
- c1 full screen at 1700x1000 (a width in no test), both pages: frame [1664, 1664], arrows and PageDown / PageUp page; K 1: no pager.
- LOOKED: an A4 sheet at the name cap (strip, slide whole, the line whole in 5 rows, strip); daylight Compare slide 2 with its pager under the frame.

DEFECTS (each a mutant of mine that CHANGES BEHAVIOUR and SURVIVES; scratch copy, restored)
"TEETH: PageUp / PageDown from INSIDE THE CHART FRAME are held by no test — mutant M1 (onepager_links.js keydown `if (full || (t && bar.contains(t))) step = …`: the `box.contains(t)` clause dropped) survives | mut copy `python -u -m pytest tests/web/test_onepager_deck_browser.py -q -p no:cacheprovider` -> "52 passed in 86.14s"; probes/b1_mut.py -> `[BUILD] M1 focus inside the chart frame (True): PageDown -> 'Slide 2 of 2'; PageUp -> 'Slide 1 of 2'` vs `[MUT] … PageDown -> 'Slide 1 of 2'; PageUp -> 'Slide 1 of 2'` | test_the_keys_page_only_where_they_should (both pages) focuses a control inside `.cf-frame` (e.g. `.cf-btn[aria-label="Zoom in"]`, focused, not clicked), presses PageDown then PageUp and asserts slide 2 then slide 1 by the painted keys; that mutant red by name."
"TEETH: 'a key is taken only when it changes the slide' (BUILD 3: preventDefault only when the key pages) is held for modifier chords only — mutant M4 (`if (step) { go(at + step); ev.preventDefault(); }`) survives | mut copy, the same command -> "52 passed in 87.52s"; b1_mut.py -> `[BUILD] M4 on the LAST slide ('Slide 2 of 2'), focus on the pager: PageDown -> scrollY 831; keys seen [['PageDown', False], ['ArrowRight', False]]` vs `[MUT] … scrollY 0; … [['PageDown', True], ['ArrowRight', True]]` | the keys test asserts through its own late keydown listener that an UNMODIFIED key that cannot change the slide is not defaultPrevented — → on the last slide, ← on the first, PageDown from the pager on the last slide (and the page then scrolls); that mutant red by name."
"TEETH (LAW 1, the source line whole): the line is judged DOWN the sheet only (`_on_paper`: scrollHeight) and the A5 PDF is only counted — mutant M2 (app.css `.op-print-source` without `overflow-wrap:anywhere`) survives | mut copy `… -k "print or sheet or source or name_cap or marks or translator or catalog"` -> "22 passed, 30 deselected in 35.19s" (whole file with M1+M2+M3+M4: "52 passed in 87.60s"); b1_mut.py -> `[MUT] … 'text': [2.66, 1420.48], 'scroll': [1420, 1017, 86, 86] … PAST the page's width` (build: `[2.66, 1010.77]`, inside); b2_a5.py by poppler -> `[MUT] A5 … (41.1, 562.0, 10.2, 'WWWWWWWWWWWW')`, the sheet reads "Prior: WWW…W · Current: MMM…M · 5 rows" with no ".xlsx" on either name (LOOKED shots/b2-MUT-A5-1.png: both names run off the right edge) vs `[BUILD] … 'MMMMMMM.xlsx'` | test_a_source_line_at_the_name_cap_prints_whole_on_one_sheet_per_slide also reads the line ACROSS, on every page shape and on an A5-wide one: `.op-print-source` scrollWidth <= clientWidth and its text's right edge (a Range's box) <= the page's width; that mutant red by name on the latin ids."
M3 (`textarea` dropped from the field selector) is EQUIVALENT on the product: `/onepager textarea 0 contenteditable 0`, `/onepager-compare … 0 … 0`.

LENS B — RED ON H5'S SCRIPTS BY NAME (scratch copy, the four static files from `git show H5:`)
- deck file: "49 failed, 3 passed in 491.86s"; the 3 = the one-slide census x2 + the blob that does not parse (the docstring's "green on H5 by
  design"; v1's MV3 gave the blob test its teeth). Every other id FAILED by name, the fixer's 17 new ids included.
- page-space re-pinned set: "9 failed, 1 passed, 34 deselected in 262.64s" (the 1 = [console-operator-var(--ink)-2-1], a one-slide pair).
- v1's three survivors, re-run by me: MV1 -> print_gives x5 "5 failed"; MV2 -> no_other_form x2 "2 failed"; MV4 -> the_keys_page_only x2 "2 failed".

RE-RUN ON THE BUILD (one pytest process per file, 87 files, out/musthold.out)
- deck file "52 passed in 83.43s" (4 whole green runs in all, no flake seen); page-space "44 passed in 394.47s".
- onepager_browser 4, compare_browser 9, links_browser 45, deck_page 19, source 25 passed; tripwire "22 passed"; axis_titles, dd_line_ledger, r11 (25),
  terminal_catch (8), accessibility, print_noprint, control census (59), inline handlers, airgap, csp, i18n, 17 guards, page_hygiene, lodestar_pyz
  (36), lodestar_server (197) green. Env-only (named, not chased): caption [3] / [40], r10 [jarvis].
- REBUILD NEEDED (expected): tests/installer `test_embedded_wheel_is_in_lockstep_with_the_source_tree` names exactly the four static files.
- GATE: ruff "All checks passed!"; format "2069 files already formatted"; mypy "no issues found in 195 source files"; bandit exit 0; node --check x3 ok.

QC-2 TEXT: every changed comment and docstring I could execute is TRUE at this head (list in my notes). NOTE, not a defect: the deck test's
docstring says of the blob test "no mutant was run against it" — true of the builder's phase it is dated to; v1's MV3 has since been red against it.

FOR THE LEAD (records, not Pj's defects)
- A submit that ANOTHER script cancels would leave the one-shot key (my instrument: the next plain reload then shows 'Slide 2 of 2'). No product
  path does it today: the only canceller is chrome.js's `form[data-sf-confirm]`, and the one such form is "Wipe all loaded schedules?".
- On a Compare sheet each file is named twice: once in the source line, once in the slide's own subtitle (H5's slide).
- Standing from v1 / the fixer: a One-Pager page with NO slide prints H5's whole page; a dark view's sheet prints dark; ← / → page also while the
  focus sits in a scrolling region that is not a field (R-36's rule as ruled).
UNVERIFIED by me: a real print dialog and any browser but this Chromium (100vh as the page's height; named pages); CI's timing; the fixer's
"184 px in the fallback" figure; PLAN-R and CONTRACT not read whole.
