# Pj-fix-v1-r2 RETURN (fixer of Pj after Pj-v1-r1; two agents — the first stopped by a container restart at ~04:42Z) · 2026-12-08 06:09Z
STATUS: FIXED — D1, D2, D3 (all three TEETH; tests only). Nothing refuted, nothing stopped, no OWNS-CHANGE.
wt/Pj @ H5 7c0fed12 (printed); import under wt/Pj/src (printed). FILE CHANGED BY THIS FIXER: tests/web/test_onepager_deck_browser.py ONLY
(52 tests, the same ids; sha256 beb21f22…). NO src byte: sha256 of the four static files == the pre-fix values. Nothing staged or committed.
Notes notes/Pj-fix-v1-r2.md; probes / outputs scratch/Pj-fix-v1-r2/ (probes/mutate.sh = every mutant; out/fix.diff = the fix).

RED FIRST (scratch copy `mut`, the PRE-FIX test file; re-seen by the second agent, out/pre_survive2.out): M1 and M4 -k "keys_page_only or
full_screen_pages" "9 passed, 43 deselected" each; M2 -k "name_cap or print_gives" "10 passed, 42 deselected".
GREEN on the build, final bytes: `python -u -m pytest tests/web/test_onepager_deck_browser.py -q -p no:cacheprovider` -> "52 passed in 117.82s",
"52 passed in 123.23s", "52 passed in 130.81s" (eight whole green runs in the session, none red, the other stage's pytest running beside me).

D1 (PageUp / PageDown from INSIDE THE CHART FRAME) — test_the_keys_page_only_where_they_should[timeline|compare]: the frame's toolbar is read
  from the page (`["Full screen", "Zoom out", "Zoom in", "Reset zoom"]`); the focus is PUT on each (never pressed) and from EACH PageDown shows
  slide 2 and PageUp slide 1 by the painted keys; then the deck is walked to its end from "Zoom in" and back from "Full screen"; and again zoomed.
  M1 (the verifier's) -> "2 failed, 11 passed" = both ids BY NAME (`AssertionError: Full screen / assert False is True`).
  Twins, each red by name: M1b pager clause dropped, M1c / M1d one key only, M1e the host not the frame, M1f not while zoomed, M1g on slide 1
  only, M1h from one button only, M1n not from two of the four buttons (keys x2 each); M1i page keys from anywhere, M1j PageUp from anywhere
  (keys x2 + full_screen x7); M1k full screen dropped (full_screen x7), M1l the fallback's (its 3 ids), M1m the browser's own (its 4 ids).
D2 (a key is TAKEN only when it changes the slide) — helpers `_LATE_KEYS`, `_taken`, `_scrolls_from`: EVERY arrow and page key the keys test, the
  full-screen test (7 ids) and the one-slide test (4 ids) press without a modifier is read by a late listener. Dead ends not taken: → last / ←
  first from the page AND from a button of the pager and of the frame; PageDown last / PageUp first from the pager and from the frame — and the
  page then scrolls (down from 0, up from 300); a page key from the body (PageDown on slide 1, PageUp on slide 2) scrolls and pages nothing; a
  key that pages IS taken and a page key that pages scrolls nothing.
  M4 (the verifier's) -> "9 failed, 4 passed" = keys x2 + full_screen x7 BY NAME (`assert _taken(page, "ArrowRight") is False  # no wrap`).
  Twins red by name: M4b arrows always, M4c page keys always, M4d at the last slide, M4e at the first, M4f a paging page key NOT taken, M4j a
  paging arrow NOT taken (9 ids each); M4g from the frame, M4h from the pager, M4l a dead-end key from a toolbar button, M4n a dead-end ARROW
  from a button (keys x2 each); M4i in full screen (full_screen x7); M4k / M4m at ONE slide the keys are taken (one_slide x4 each).
D3 (LAW 1, the source line whole ACROSS the sheet) — `_SHEETS.paper.across` + `_on_paper`: each strip and the line: scrollWidth <= clientWidth,
  overflow-x visible, the text's own edges (a Range's box) inside its box and inside the page's width — on EVERY sheet of EVERY print test;
  `_PAGE_PX` gains an A5-wide (688 x 454) and a Legal-wide (1238 x 710) page for the name-cap test.
  M2 (the verifier's) -> "3 failed, 21 passed, 28 deselected" = test_a_source_line_at_the_name_cap_prints_whole_on_one_sheet_per_slide
  [compare-latin-k1], [compare-latin-k3], [timeline-latin-k1] BY NAME: `(('A4', 0), 'source', 'is cut across the sheet', 1420, 1017, 'visible')`
  (the two full-width ids pass: ideographs break anywhere — "on the latin ids", as the defect says).
  Twins red by name: M2b nowrap, M2k nowrap set by the SCRIPT, M2f the line's box 1400 px (name_cap x5 each); M2m nowrap only on a page <= 700 px
  wide (name_cap x5, each at `('A5', 0) … 688`: the A5 page has teeth of its own); M2g a STRIP run off (name_cap x5, only on A5: 853 of 688);
  M2d overflow-x clip and M2h text-indent -300px (23 of the 24 print ids each). M2c overflow:hidden / M2e ellipsis: red (23 ids) — but by the
  OLDER down-the-sheet line, so they are no witnesses of the new reading.

HELD BEYOND THE THREE (the next verifier's mutants; each seen SURVIVING first — out/mut_pre_mine.out, mut_pre_mine2.out — then red by name):
  M4k at ONE slide no key is the page's (test_one_slide_in_full_screen_stands_inside_its_frame: the four keys in full screen and from a frame
  button); M1j PageUp from the body on a slide it could leave; M1n every button of the frame; M4n dead-end arrows from buttons.
QC-2, WHAT FELL: the first agent's sentence "_on_paper … on EVERY sheet of EVERY print test" was FALSE (2 of the 9 print sites read no sheet:
  marks_as_text x3, ink_on_white x4) -> both now call `_sheets` (the five-marks FILE NAME's line and each theme's sheets are read across too);
  my own module-docstring sentence ("each … under the verifier's named mutant") was false for the one-slide item -> reworded. Nothing else fell.
RE-RUN, one pytest process per file: tests/web/test_onepager_page_space_browser.py "44 passed in 455.43s"; the files that read a test file's
text — audit tst "12 xfailed", audit doc "1 passed, 16 xfailed", guards browser_resolver 5 / precommit_blocklist 179 / audit_report_wp8 8 /
intake_manifest 12 passed, standing_rules 7, windowless_subprocess 15, monolith_split 88, r11_panel_contract 25, render_throw 10,
ui_control_effect_census 59, no_inline_event_handlers 7 passed; `tools/browser_modules.py` lists both browser files.
GATE: ruff "All checks passed!"; format "2069 files already formatted"; mypy "no issues found in 195 source files"; bandit exit 0; node --check x3 ok.
REBUILD NEEDED: unchanged (the wheel lockstep names the four static files, as the verifier printed; no pyz member) — not re-run: no src change.
STAGE-E: no line moves; L1 / L2 (strips and ONE line per sheet) are now also read ACROSS in every print test. COST: the deck file runs 115-131 s
here under shared load (83-91 s before): the keys tests wait for each scroll to end.

NOT RE-RUN BY ME: the verifier's src-reading must-hold list (87 files, 04:05-04:26Z) beyond the files above, and tests/installer — the fix
changes no src byte and no other test file. The first agent's probe outputs (q1) were read; its premises were re-seen through the mutants.
UNVERIFIED: CI's timing for the scroll waits (green 8 of 8 here, load 0-5); the A5 PAPER itself (poppler is local only: the CI-run
stand-in is the print-media DOM on an A5-wide page); a real print dialog; any browser but this Chromium.
FOR THE LEAD (not held, not in my three defects, NOT judged equivalent by me): the handler's first clause `ev.defaultPrevented`; the `+ 1` px
tolerance of "wider than its frame"; `textarea` / `[contenteditable]` in the field selector (the verifier printed 0 of each on both pages).
MISTAKE OF MINE, no effect: a python3 one-liner (a text edit of my scratch mutate.sh) ran while my page-space pytest was alive. No run alive now.
