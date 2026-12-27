# WP2-RV notes (Opus re-verify of WP2-A + WP2-B; lead A186, session 20, stage E, WP-2)

Tree T = wt/WP2 @ 781091f + the fixers' working-tree edits. Fresh copy: mut/WP2-RV/M (src, tests, lodestar, tools
copied from T; everything else symlinked). Applier: mut/WP2-RV/apply.py (every mutant restores ALL touched files from
T first, then applies ONE). Runner: mut/WP2-RV/run.sh (PYTHONPATH=<tree>/src:<tree>/tests, PYTHONDONTWRITEBYTECODE=1,
private TMPDIR; each log's FIRST line prints the module path — the copy's for M runs, wt/WP2's for T runs).
Logs: runs/WP2-RV/*.log ; status files drive_nb.status, drive_br.status, drive_surv.status.
After every batch the copy was restored (`apply.py clean`) and `diff -rq` src/tests M vs T printed nothing (COPY_CLEAN).

## Read whole
EF-SCOPE.md (a) + B-TEETH-LAW; WP2-A-RETURN, WP2-B-RETURN, WP2-A.md, WP2-B.md, WP2-A-mutants.py, WP2-A-E10F1-repro.py;
the verifiers' own words: session15/verify/E-01/E-07/E-08/E-10/E-11/E-12/E-13/E-15-v1.json findings; STAGE-E-BACKLOG
rows JOIN-1, P-1, P-6; T's whole diff against HEAD (1,031 lines, 14 test files).

## Tests only — proved
- `git status --short`: only ` M tests/...` (14 files); `git diff HEAD --name-only | grep -v ^tests/` empty.
- Private GIT_INDEX_FILE (+ private GIT_OBJECT_DIRECTORY with the repo's objects as alternates, so nothing is written
  into any repo): read-tree HEAD; add -A; diff --cached --binary HEAD > patches/WP2-on-781091f.patch
  (55,235 B, sha256 2afc9f10...34ff45c). A second private index: read-tree HEAD; apply --cached patch; write-tree.
  Printed: "T tree (working tree, add -A): cb8f3274..." == "HEAD + patch tree: cb8f3274..." -> EQUAL.
- `tools/lodestar/build_lodestar.py --check` on T: "lodestar/LODESTAR.pyz is current (1,988,875 bytes)".
- Anti-weakening: `git diff HEAD | grep '^-'` -> exactly two removed lines, both `page.emulate_media(media=None)`
  (print_sheets_browser.py:206 harness, deck_browser.py:460) -> `"null"`. No assert deleted or changed.
- ruff 0.16.9 `check --no-cache` on the 14 files: "All checks passed!"; `format --no-cache --check`: "14 files already formatted".

## Green on T (all new witnesses, T's own module path printed)
- non-browser 11 node ids: "28 passed in 16.69s" (green_T_nb.log)
- browser 7 node ids: "1 failed, 33 passed in 45.94s" (green_T_br.log) — the 1 = landscape witness [pair]:
  "Letter: prints 1 sheets, not 3". Alone: "3 passed in 6.14s"; the 15 print_sheets/print_guard witnesses x3:
  "15 passed" x3. Race hypothesis (open_page returns before the deck is laid out) REFUTED by race_probe.py: under CDP
  CPU throttle 1/8/30 the state already holds 3 pages and #lsPager at open_page's return, and 3 Letter sheets print.
  Cause UNVERIFIED. See the end for the second full browser run.

## E-10-F1 — the fixer's PRODUCT claim: REPRODUCED (in-process and on the archive as a program)
- in-process (T): notes/WP2-A-E10F1-repro.py -> "shade_shows (code): False <- hand/ruling L-16/oracle: True";
  "progress_x None"; the tests' own oracle: "progress_x None where done_part 0.58 gives a span to x 115.887850".
- archive (mut/WP2-RV/e10f1_archive.py; T's lodestar/LODESTAR.pyz under python3.10 -I, PYTHON* env stripped, real HTTP):
  one task 3/2 08:00 .. 3/27 17:00 (25 drawn days), 50 %, Stop 3/16 12:00, uploaded via /onepager/upload; the Excel
  export from /export/xlsx/onepager carries part "0.56" (the only decimal cell); that cell edited to "0.58" (an Excel
  edit); restored via /onepager/restore/upload (303); with NO window progress_x 172.26 (0.58 restored: 0.56 drew 170.32);
  window 2026-03-16..2026-06-30 applied: "part 0.58: float product 14.499999999999998; hand half-up day 15 vs cut 14
  -> hand shows True; ARCHIVE progress_x None, legend 'Shaded' entries 0". Control 0.7: "hand shows True; ARCHIVE
  progress_x 139.21..., legend 'Shaded' entries 1".
- Scope (QC-2): reach = a hand-edited record only (the export writes on-grid parts; the restore checks no part against
  its row's dates — the docstring at onepager.py:3329-3331 says so). The "tie" exists in DECIMAL (the record's text
  "0.58"); the binary float 0.58 is 0.57999999999999996..., so "nearest whole day" of the FLOAT is 14. The docstring
  (:3331 "decided at its nearest whole day, half up"), L-16 as the oracle reads it (Decimal(repr(part)) half up) and
  the code disagree. Original verifier classed it TEETH ("Reach beyond a hand-edited record: none found"). Lead ruling:
  src fix (decide the off-grid part as Decimal(repr(part)) half up) vs docstring correction + disclosure. No witness
  added (a witness is red on T). Row OPEN.

## Per-row results (witness red BY NAME in the fresh copy; fixers' mutant + one of mine)
See WP2-RV-RETURN.md for the table. Own mutants (apply.py `rv_*`):
E13 zero-width mark on PDF pages 2..K (the clip with no width drops the named block: same red as M9) and the PowerPoint
Compare deck's LAST slide without marks; E15 PowerPoint mark ink from the place (tone kept); E01F1 Number() for
parseInt (dotted full version -> NaN); E01F2 entry read wrapped in an inner catch that LIFTS; E10F2 b from PRIOR's
finish (also caught by an existing test: test_the_compare_slide_shades_the_current_bar_only[matched-moved]); E10F3 the
Compare legend as its own literal; E11F4 zero clause that keeps a signed zero; E12F1 milestones counted from the list;
E12F2 MILESTONES +1 under a window (also caught by existing test_a_fitting_list_is_the_old_studio_plus_three_keys);
E12F3 the @page rule without size; E07T2 the shell's stopped_page always Unclassified (survives the server file: "197
passed, 2 deselected"); E08K1 deadline x10; JOIN1 a later @media print rule greying the bar ink (#444); P1 the screen
check counts any hit as the link; P6 the harness's media reset deleted.

## Survival re-checks (the witness's own file(s), the new witnesses deselected; subset of the fixers' sets)
drive_surv.status: A_m15 layout file "110 passed"; A_m7 "110 passed"; A_m8 "15 passed"; A_m13w "11 passed";
B_M12k "13 passed"; B_M21 "197 passed"; rv_E07T2 "197 passed"; B_M9 (deck_exports + deck_render + deck_page) "43
passed, 18 deselected"; (A_m15e / rv_E15 / rv_E13: see the RETURN).
E-10-F3 CLOSED-incidentally claim re-checked: A_m15 vs test_a_fitting_deck_exports_the_old_bytes: "2 failed, 1 passed"
([pptx], [pdf], each a SHA-256 mismatch on large-test-file-Honeycutt) — TRUE for those two exports only; the layout
file is "110 passed" under m15, so the words are pinned by name only by the new witness.

## Other observations
- NOTE: the same `emulate_media(media=None)` harness pattern (P-6's defect class) remains at
  tests/web/test_cui_marking_every_sheet_browser.py:724 (_bar_faults) and tests/web/test_print_guard_non_chromium_browser.py
  :663 and :839. Not B-TEETH-LAW rows; not edited.
- NOTE: E-08-K1's witness is wall-clock bound (cap 1.5 s + 4 s); green in 6 s here; UNVERIFIED under heavy load.
- Survival tail: A_m15e "43 passed, 18 deselected"; rv_E15 "43 passed, 18 deselected"; rv_E13_last_page_pptx_compare
  "43 passed, 18 deselected"; batch DONE, copy restored (COPY_CLEAN).
- Second full browser run on T (green_T_br2.log): "34 passed in 47.98s". Flake of [pair] seen once in two full runs.
- RETURN written: notes/WP2-RV-RETURN.md.
