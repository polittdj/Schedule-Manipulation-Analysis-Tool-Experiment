# WP3-RV RETURN — re-verify of WP-3 (tests only; LAW 1 print guards among them) — lead A186, session 20

Tree T = `build/wt/CLOSE` (detached 323e2c1). Mutants and experiments ran ONLY in the copy
`build/mut/WP3-RV/V` (`git archive 323e2c1`, `diff -rq` == T before any run; every mutated file
re-copied from T and its sha256 compared after each mutant; the copy's import path asserted on every
run). 2.2.1's src for E-17: `build/mut/WP3-RV/pristine/src` (`git archive 78685917 src`). Harness,
lists, logs: `build/runs/WP3-RV/` (`mut.py`, `ma.py` / `mb.py` / `mc.py`, `*.jsonl`, `mut-*.txt`,
`flake-*.txt`, `four_T.txt`, `T-c*.txt`, `chunks.log`, `probe_rewriter.py` + `.json`). Notes:
`build/notes/WP3-RV.md`. Nothing committed, nothing pushed, /home/user/b738 untouched.

**VERDICT: 0 PRODUCT. WP-3 holds: no src byte, no weakened assert, every witnessed row red BY NAME on
its mutant and green on the tree, the floor measured. Two test-side fixes made in T (one TEETH /
diagnostic, one TEXT), both proven. No lead ruling needed.**

## 0. Frozen bytes
- `git diff 419c1e0 323e2c1 --stat -- src lodestar/LODESTAR.pyz`: EMPTY; `lodestar/LODESTAR.pyz` in T
  sha256 `4f34c4f2…5cf1b` (the frozen value). My two edits are under `tests/` only (`git diff --stat`
  in T, tests + .github: 2 files, +13 / -3). `test_lodestar_pyz.py` green in the whole lodestar run.
- WP3's patch file == `git diff 419c1e0 323e2c1` over its 26 files (index lines aside).

## 1. Anti-weakening — every removed line (84 = 82 under tests/ + .github, and 2 in
`docs/STATE/AUDIT-2026-08-27-REPORT.md`, docs, not in my files)
| # (diff order) | file | removed | judged |
|---|---|---|---|
| 1-4 | ci.yml | comments ("ONLY these two modules"; the 456 = 97 + 133 / 38 + 188 sentence) | TEXT corrected; old figures kept in the comment |
| 5-6 | ci.yml | `-lt 456`, its error text 456 | floor RAISED to 485 (tightening), measured below |
| 7 | wiring guard | `MIN_PASSED = 456` | re-pinned by name, old value in a comment, 485 measured |
| 8-10 | wiring guard | old test name + docstring | RENAME, old name kept in the docstring; assert ADDED (`"::" not in calls[0]`) |
| 11-13 | round_site_ledger | FAMILIES description string | TEXT (FAMILIES is read only as a key set, lines 117/120) |
| 14, 15 | compare_headings, drawn_dates | docstring "commands in the builder's notes" | TEXT |
| 16-20 | print_sheets | `open_unheld` signature / docstring / init script line / `ctl` dict | HARNESS (new `init=`, `"refused"`, `times`; old callers unchanged) |
| 21 | restored_shading | docstring line | TEXT (+ asserts ADDED: title read back, scripted `/api/state` read) |
| 22-23 | schedule_page | WEIGHT comment | TEXT (WEIGHT_BYTES / WEIGHT_SWAP_S unchanged) |
| 24 | schedule_words | TABLE `compare_source: SLIDE_ROWS` | TEXT: new value still starts `plain:`, the only part any test reads (`startswith` / `split(":")[0]`, lines 1163, 1371) |
| 25-29 | schedule_words | old test name + docstring | RENAME, old name kept in the docstring; body unchanged |
| 30-32 | server | docstring | TEXT |
| 33-34 | status_date | header comment | TEXT |
| 35, 37 | date_runs | comment / docstring | TEXT |
| 36 | date_runs | worker's import line | HARNESS (extended; the worker now runs — E-17) |
| 38-47 | onepager_deck | module docstring, section comment, guard docstring | TEXT; the guard TIGHTENED (`assert skips == []`), its older asserts kept |
| 48-52 | deck_render | docstrings | TEXT (E-06-F2) |
| 53-59 | progress_layout | docstrings | TEXT |
| 60-62 | session_payload_bounds | docstring | TEXT |
| 63, 81, 82 | cui / non_chromium | `emulate_media(media=None)` | HARNESS fix (`"null"` = emulation off); red-first below |
| 64-68 | monolith | LAYER_ORDER comment | TEXT (the tuple unchanged) |
| 69 | deck_browser | `assert len(_deck(page, p)) == k` | the SAME assert on a named value |
| 70-71 | deck_browser | `_uploaded` docstring | TEXT |
| 72-73 | deck_browser | parametrize list / ids | EXTENDED (+ `compare-one-slide`), old ids unchanged |
| 74-75 | page_space | comment | TEXT |
| 76-79 | non_chromium | `_rewriter` body, `page.route(...)`, `return page` | HARNESS (WL-1); success path the same bytes; see TEETH-1 |
| 80 | non_chromium | `HOSTILE_PAGES` | EXTENDED (+ `/onepager?empty-window`) |
Nothing removed is a weakened check: nothing to revert.

## 2. Mutants — each RED BY NAME on its mutant (copy), green on the tree
All 41 RED-BY-NAME (`ma.jsonl`, `mb.jsonl`, `mc.jsonl`), failure reasons read:
- **PRT-V's ten + 3 of mine**: J1d, J1a -> `test_a_deck_of_two_slides_…` (both at the FIRST print,
  "the sheet reads …" slide 1 alone); J4, C6 -> `…print_the_notice_alone[cui]` and `[unclassified]`;
  C2c -> `…moves_or_hides…[body-descendants-moved]` + `[body-children-moved]`; C5d -> `[body-descendants-moved]`;
  C3b -> `[body-descendants-invisible]`; J14 -> `test_a_refused_answer_…` ("1 asks"); J18 -> same ("[0.02,
  0.02, 0.01] s apart"); J20b -> `test_a_held_deck_asks_once…` + `test_a_one_slide_page_never_asks…`.
  Mine: `1000*tries` -> `250*tries` red ("[0.29, 0.51, 0.76] s"); `BOOT_RETRIES = 4` red ("5 asks").
- **P-3** ci.yml node id -> `test_the_print_job_runs_the_four_print_modules_and_only_them`.
  **P-4** launch swap -> `first_script…[/launch]`; shell swap -> `[/onepager]` + `[/onepager-compare]`.
  **P-6** each helper back to `media=None` -> `test_the_bar_check_hands…`, `…helpers_hand…[hostile]`,
  `[force-show]` ("the page was left in print media").
- **Floor**: ci.yml `-lt 484` and `MIN_PASSED = 486` -> `test_the_print_job_fails_unless_enough_tests_passed`.
- **R-1** `{1,1}` and (mine) `{1, _ESCAPES_PER_MATCH // 4}` -> `test_w15m_the_rest_of_a_string_…`.
  **R-2** `_MAX_PADDED_CELLS + 1` -> `[plain]` + `[numbered]`; (mine) `>=` at the numbered reader -> `[numbered]`.
  **R-5** A15 -> `test_w15m_a_scan_that_never_ends…` ("the scan did not end within 30 s").
  **R-6** the depth check off at the server call -> `test_w12`, PDF -> `test_w14[1100]` + `[3000]`, PPTX alt
  text -> `test_w11[record gone]`, record -> `test_w10`.
- **RS-2** `set_title` / `set_compare_title` no-op -> `…[timeline-title]` / `…[compare-title]`.
- **E-03-F1** observer off in `onepager.js` / `onepager_compare.js` -> `test_a_translated_slide_…` by the NEW
  assert ("labels wider than their cell").
- **E-04-T2** (WP-3 had no mutant; mine): the Compare page of ONE slide prints no source line
  (`if (source && (P || prefix !== "opc"))` in `onepager_links.js`) -> `…marks_as_text[compare-one-slide]`
  only (the other three ids green): the new id has teeth the old three lack.
- **E-17-F1** `BAR_F 0.68 -> 0.69` -> `test_switch_off_is_the_pinned_2_2_population` AND
  `test_switch_off_is_the_pristine_checkout` (648 of 648 differ); unmutated with `LODESTAR_PRISTINE_SRC` set:
  both PASSED (110 s) — the pin is 2.2.1's own layout. Unset: the pristine test SKIPS (as CI).
- **E-18-F2** ghosts / arrows / bars stripped on slides 2+ -> `test_a_compare_deck_paints_…` ("(2, 'painted shapes')").
- **E-19-T1** stage-Pa skip line put back -> `test_the_skip_lines_are_the_only_switches`.
- **WL-1** handler without `try` -> `test_a_rewrite_that_fails_is_named…` (a 30 s goto timeout + a teardown error).
- **WL-2** both force copies removed -> 32 ids of `test_a_page_print_rule_cannot_hide_the_bars_or_the_notice`, 8 of
  them `/onepager?empty-window-*` (red by extension: no mutant breaks the empty-window page alone).

## 3. The floor — CI's own command, in T
The job's exact pytest line over the four modules, `-p no:cacheprovider -rs`: **485 passed in 620.27 s,
0 skipped, rc 0** (`four_T.txt`; import path T's). ci.yml floor = 485 = `MIN_PASSED` = 485 PASSED. (Per-module
split 98 + 152 + 45 + 190 not re-collected: WP3's, UNVERIFIED by me; the total is.)

## 4. Flake check — 5 consecutive runs of WP-3's new browser witnesses (copy == T bytes)
83 selected each time (`flake.py`: the sheets / guard / cui / non-chromium / deck-browser new tests,
the 16 empty-window hostile ids among them): **83 passed x 5** (101.6-103.3 s), no failure. Timing
margins for CI's slower runner (NOTE): the refused-answer test waits up to >= 12 s for 4 asks that come
~6 s apart nominally (2x); the gap checks are lower bounds only.

## 5. Findings and fixes made in T (tests only)
- **TEETH-1 (diagnostic; fixed)** — WL-1 made `_rewriter` ABORT a stylesheet whose rewrite failed and keep the
  failure on the handler; only `_open` (non-chromium module) reads it. `test_onepager_deck_browser._guarded_print`
  shares `_rewriter` and never read it. MEASURED (probe in the copy, a rewrite whose anchor is gone): before the
  fix the deck twin ran on with `base.css` aborted and reported **"prints 3 sheets, not one", "no notice on any
  sheet"** — a LAW-1-looking print fault for what is a moved anchor (red, but not by its cause; under 419c1e0 it
  was a 30 s goto timeout). FIX: `_guarded_print` keeps its handler and, after `goto`, raises
  `the page's rewrite failed: AssertionError('the force rule is not where the mutation expects it…')`. Probe
  after the fix: that message, 1.2 s. Success path: the 5 guarded-print / twin tests green; the file whole green.
  Lead note: a harness change in a test helper; no assert removed.
- **TEXT-1 (fixed)** — `test_a_deck_of_two_slides_…` docstring said J1a "keeps a deck of two from ever loading
  its slides: the wait below times out and says so". MEASURED: J1a is red at the FIRST print check (line 879,
  slide 1 alone) and never reaches the wait (`mut-J1a.txt`). Docstring corrected; no code changed.
- **NOTE-1** — J20b's red on `test_a_held_deck_asks_once…` is a 30 s `wait_for_function` timeout (the Print that
  hangs IS the defect named in the docstring), not the assert's message. Red by name; left.
- **NOTE-2** — the ci.yml error TEXT ("fewer than its 485") is pinned by no test (WP3's own NOTE; cosmetic).
- **NOTE-3** — WL-2 / the empty-window ids are red only by extension (a mutant that reds all four pages).
- Carried, not mine to close: P-5 (s1/s2/s5/g4a-d UNVERIFIED), E-20-F2 (needs a ruling on NUM-038),
  DD-RV1 V1 (a reading). Not re-run: P-1 (WP-2's).

## 6. Gate
- `ruff check .` (whole tree): All checks passed. `ruff format --check .`: 2,647 files already formatted
  (re-run on both edited files after the edits: clean).
- Whole runs in T, Python 3.13, in the background in chunks (`chunks.log`, `T-c*.txt`), AFTER both fixes:
  - the 9 touched files outside lodestar / guards (6 reports, monolith, deck_browser, page_space), whole:
    **622 passed, 1 skipped** (the E-17 pristine test, `LODESTAR_PRISTINE_SRC` unset — as CI), 1,194 s;
  - **tests/guards + tests/desktop + tests/installer: 598 passed, 2 skipped** (`test_loopback_allowlist.py:309`,
    two URL-round-trip skips, pre-existing), 95 s;
  - **tests/lodestar WHOLE (55 modules, 4 chunks): 3,024 passed, 0 skipped, 0 failed** (332 + 702 + 634 +
    1,356; 211 / 373 / 494 / 720 s). `test_lodestar_py310.py` ran (python3.10 on PATH), the .mpp modules
    ran (no "LODESTAR is stopping" flake met), `test_lodestar_pyz.py` green.
  - The four print modules (cui + non-chromium whole among them): 485 passed (section 3).
  - Final `git diff --stat` in T over src + LODESTAR.pyz + tests + .github: only my 2 test files; pyz sha
    unchanged; ruff check / format whole tree clean.
  Nothing is called green here that CI has not judged: read CI off the pull request.

## 7. UNVERIFIED
- Python 3.11 (CI's) runs of the new tests; CI's runner speed; the per-module split of 485.
- The guards / lodestar runs read docs that WP-4 / WP-5 were editing in T at the same time: a doc-reading
  test's verdict is of the docs as they stood at that minute.
