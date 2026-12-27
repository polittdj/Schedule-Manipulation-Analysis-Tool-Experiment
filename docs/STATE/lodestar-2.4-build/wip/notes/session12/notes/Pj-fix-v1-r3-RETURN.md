# Pj-fix-v1-r3 RETURN (fixer of Pj after Pj-v1-r2; Opus 5.5 per R-54) · 2026-12-08 ~10:24Z
STATUS: FIXED — D1, D2, D3, D4 (TEETH), D5 (TEXT). Nothing refuted, no OWNS-CHANGE. Must-hold re-run INCOMPLETE (see below).
wt/Pj @ H5 7c0fed12 (printed); import under wt/Pj/src (printed). Nothing staged/committed. Notes notes/Pj-fix-v1-r3.md (its times 10:30-11:28Z
were guesses; real clock ~10:00-10:24Z); scratch/Pj-fix-v1-r3/{probes,out,mut,orig}; out/fix_test.diff, out/fix_src.diff.
FILES CHANGED: tests/web/test_onepager_deck_browser.py (52 -> 55 tests); src/.../static/onepager_links.js (section-4 COMMENT only, sha 1230e8ac).
app.css 464ec7c7 / onepager.js 3b27be59 / onepager_compare.js 60a06f68 / page-space test 5ef2c9db UNCHANGED.

D1 (reader red by calendar): `_pdf_stream` takes a content stream by its own /Length (indirect resolved), from the file's bytes, endstream asserted
  after it, inflated by decompressobj with eof and no unused_data required. NEW test_the_pdf_reader_takes_a_stream_by_its_length (hand-built PDFs,
  stream ending 0x0d and 0x0a, LF/CRLF, direct/indirect Length; Length +-1 refused): RED on the old reader (scratch copy, zlib.error) -> green.
  Verifier's line: clock 2026-12-18 [compare-k3] and 2026-12-25 [compare-k1]: "1 failed" (zlib.error) before -> "1 passed" each after.
  Verifier's d1_zlib.py, 30 clock days on my reader: 540 streams, 0 raise (out/d1_30days.out).
D2 (F7 on Compare): NEW test_every_arrival_removes_the_key_also_one_that_draws_no_slide[timeline|compare]: from slide K, a window holding nothing
  (no host), a window leaving ONE slide (no pager), a key seeded then Clear (no list) — store at doc start = one integer, after none; Show all
  dates -> slide 1 by painted keys. Mutants (scratch, out/d2_mutants.out) each RED BY NAME: V1 compare -> [compare]; V1 timeline -> [timeline]
  + survives_one_form_post; V1b "arrival only when a deck" compare -> [compare]; timeline -> [timeline] + survives + own_forms[timeline].
D3 (sheets laid out off-screen): `_print_starts` now reads the sheets under SCREEN media after beforeprint (box hidden + displayed, 960 px wide,
  right <= 0; each sheet and sheet svg displayed, with a box, left of window) — every print test; `_on_paper`: every text of a sheet's slide ends
  inside its svg; print test + name cap: sheet 0's text[textLength] count == the screen slide's. Mutants: V3 (verifier's) "24 failed" incl.
  print_gives x5 + name_cap x5; V3b sheet display:none, V3c left dropped, V3d visibility dropped, V3e sheet svg display:none: print_gives x5 red
  each. Effect check alone (screen check cut in a COPY): V3 -> name_cap[compare-full-width-k1|k3] red "texts run off the slide" (295/337 px).
D4 (pager hint): `_PAGER` reads title || data-sf-hint; asserts "Previous slide"/"Next slide". V4 (title dropped) and V4b (title = glyph) ->
  test_the_pager_walks_the_deck[timeline|compare] red by name.
D5 (TEXT): links.js :184 now: the controls that change what the slide draws (title, dates, data date, links, upload, Clear, Compare's Swap) are
  form posts followed by a reload; the frame's buttons, the panels' DATA/EXCEL/ENLARGE and the pager post nothing and do not reload; Reset reloads
  with no post. Probe probes/d5_controls.py (out/d5_controls.out): OLD claim FAIL both pages (10/25, 12/30 not in a form); every NEW clause PASS
  (POST forms listed, title post reloads, pager/zoom/DATA/EXCEL send no POST and no navigation, Reset = GET navigation -> slide 1).

GREEN on the build: deck file whole "55 passed in 115.07s" (before the D5 comment and the docstring edits; not re-run whole after them — the
  later edits are a JS comment and test docstrings/comments + ruff format). GATE: ruff check . clean; ruff format --check . "2069 files already
  formatted"; mypy "no issues found in 195"; bandit exit 0; node --check every static .js ok.
MUST-HOLD (one per file) — RUN: terminal_catch 8, r11 25, dd_line_ledger 36, accessibility 12, axis_titles "35 passed, 3 skipped".
  NOT RUN (the structured-output call came first; runs stopped): the rest of chunk A (links_page, deck_page, source, page, compare_page, inline
  handlers, airgap, csp, i18n, print_noprint, control census, tooltips, monolith, links_resume, lodestar_pyz, page_hygiene, standing_rules, the
  four guards, audit x2, installer — EXPECTED "REBUILD NEEDED" naming onepager_links.js) and the browser files (deck file final bytes,
  page-space, onepager/compare/links browser, render_throw, chartframe order). UNVERIFIED until the next verifier runs them.
STAGE E: NUMBERS none new. LAW 1: the one-shot store (one integer at document start, none after) is now held on BOTH pages incl. no-slide
  arrivals — deck_browser::test_every_arrival_removes_the_key_also_one_that_draws_no_slide.
NEXT-MUTANT NOTES: the screen check is shared by every print test; the full-width name cap is the only witness of the EFFECT of an unmeasured
  sheet. Memory: not used.
