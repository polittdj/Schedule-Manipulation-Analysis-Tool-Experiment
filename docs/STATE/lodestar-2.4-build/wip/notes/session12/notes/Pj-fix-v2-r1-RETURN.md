# Pj-fix-v2-r1 RETURN (fixer of Pj after Pj-v1-r3 / Pj-v2; Opus 5.5 per R-54) · 2026-12-08 12:23Z · STATUS: FIXED (D1, D2, D3)
wt/Pj @ H5 7c0fed12 (printed); import under wt/Pj/src (printed). Nothing staged or committed. Notes notes/Pj-fix-v2-r1.md (two of its
times, "12:15Z" / "12:30Z", were guesses: the real clock is 11:52Z start, 12:23Z end). Scratch scratch/Pj-fix-v2-r1/{orig,mut,h5}.
Printed lines: mut_AB.out, mut_AB_why.out, mut_twins.out, h5_rp.out, deck_build.out, fix_test.diff. No run of mine alive. Memory: not used.
FILE CHANGED: tests/web/test_onepager_deck_browser.py ONLY (sha 35176609 -> fb632c02; 55 -> 57 tests). Every src file and the page-space
test are byte-equal to the start (sha256 printed). No OWNS-CHANGE. Nothing refuted.

D1 (TEETH, the clamp) — the Timeline's one-shot test seeds "2", "4", "7" (even and odd past a deck of two) -> slide 2, by painted keys.
  NEW test_a_kept_index_past_the_deck_lands_on_its_last_slide[timeline|compare] (K 2 and K 3, each page's own line): seeds 0->1, 1->2,
  K-1->K, K->K (one past), K+1->K, 2K->K (a modulo's slide 1), 1001->K; store empty after each arrival; slides judged by _shows.
  Named mutant A (onepager.js `was % P.length`), -k keys|kept_index|survives|own_forms: OLD file "5 passed" (survives) -> NEW file
  "2 failed": survives_one_form_post + kept_index[timeline], both :349 'Slide 1 of 2' == 'Slide 2 of 2'.
  NEXT-VERIFIER TWINS (scratch copy, OLD file -> NEW file): C compare modulo: red own_forms[compare] -> + kept_index[compare] ('Slide 1 of
  3' == 'Slide 3 of 3'); D timeline wrap-to-first: red -> red x2; E compare wrap-to-first: red -> red x2; F timeline off-by-one
  `Math.min(was, P.length)`: red -> red x2; G compare "any kept index -> last" (`was > 0 ? P.length - 1 : 0`): OLD "5 passed" (SURVIVED;
  a new hole found and closed) -> NEW red kept_index[compare] ('Slide 3 of 3' == 'Slide 2 of 3').
D2 (TEETH, R-45 / B6 on ←) — test_the_keys_page_only_where_they_should[timeline|compare]: still zoomed, Next to SLIDE 2, a click on an
  empty spot of the frame (asserted inside .cf-scroll, on no item; picks nothing), → not taken and pans (scrollLeft > 0), ← NOT taken,
  slide 2 stays by painted keys, ← pans back (scrollLeft falls); zoom reset: ← pages to 1, → to 2. Docstring says so.
  Named mutant B (links.js rule for ArrowRight only): OLD "5 passed" (survives) -> NEW "2 failed" keys[timeline], keys[compare] at :1086
  (`_taken(page, "ArrowLeft") is False`: True). TWIN H (rule for ArrowLeft only): red on OLD (:1026) and NEW (:1040) — both arrows held.
D3 (TEXT) — module docstring: on H5 every test fails except FOUR — census [timeline] / [compare] and the blob (BY DESIGN; teeth: the
  builder's "pager at one slide", v1's MV3 "notice removed before the blob parses", red by name) and the PDF-reader test (hand-written
  PDFs, no product; red on the reader it replaced). Plus a paragraph for this fix (each seen green under a named mutant, red after).
  PROBE scratch/d3_claim.py over the H5 run (h5 = git archive H5 + the NEW file, static files cmp == H5, -rp): "53 failed, 4 passed in
  443.75s", PASSED = exactly those four (my two new kept_index ids are among the 53 red). OLD docstring -> "CLAIM FALSE" exit 1; NEW ->
  "CLAIM TRUE" exit 0. "red on the reader it replaced" EXECUTED: the old pattern reader (fix-v1-r3's fix_test.diff :104-108) put back in
  a scratch copy -> test_the_pdf_reader_takes_a_stream_by_its_length "1 failed"; restored -> "1 passed".

GREEN ON THE BUILD: deck file whole "57 passed in 128.67s"; the three touched tests x3 more: "5 passed" each (32.5 s).
MUST HOLD my fix reaches (only the deck test changed; no file names it): tests/guards/test_browser_resolver.py "5 passed";
  tests/audit/test_audit_20260923_tst.py "12 xfailed" (as v1-r3); tools/browser_modules.py lists the file (1).
  NOT re-run (no byte of theirs or of src moved): page-space and the other 85 must-hold files — Pj-v2's 11:51Z run stands for them.
GATE: ruff check . "All checks passed!"; ruff format --check . "2069 files already formatted"; mypy "no issues found in 195 source
  files"; bandit exit 0; node --check onepager.js / onepager_compare.js / onepager_links.js ok (untouched). REBUILD NEEDED: unchanged
  from Pj-v2 (installer lockstep names app.css + the three .js; my change adds no src).
STAGE E: NUMBERS none new; LAW 1 none new (the store reads stay one integer; the new test asserts it empty after each arrival).
UNVERIFIED: a zoom-rule mutant keyed on vertical overflow or on a threshold far above +1 (the test zooms one step, > 100 px wider) —
  not run; the natural (non-seeded) path to an index past the deck on the Timeline (as v1-r3 / v2 said); CI's timing on the new
  zoomed-slide-2 block (3 local runs + 1 whole-file run green).
