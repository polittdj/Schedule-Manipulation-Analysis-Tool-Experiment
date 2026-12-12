# Ps-fix-v1 (fixer of Ps, G5a / R-42) — notes. Started 2026-12-07T19:02:50Z. wt/Ps @ 584fba9b.
Read whole: _COMMON-R3, LEAD-RULINGS-A178 (R-27..R-48), -A177, G5-CRITIC-RETURN, ATK-Pj-RETURN, ATK-D2e-RETURN, Ps.md, Ps-RETURN.md, Ps-v1.md, Ps-v1-RETURN.md. No Ps-fix* existed before me.
status --porcelain at start: M web/onepager.py, onepager_actions.py, onepager_common.py, onepager_compare.py, tests/lodestar/test_lodestar_schedule_words.py; ?? tests/web/test_onepager_source.py (all R-42's).
DEFECTS: D1 (test gap, V4 survives) -> tests/web/test_onepager_source.py only; D2 (comment) -> web/onepager_common.py comment text only.
/tmp/claude-0/s/140378229121/scratchpad/build/wt/Ps/src/schedule_forensics/__init__.py

## QC-3 (unchanged worktree; probes scratch/Ps-fix-v1/probes, lines scratch/Ps-fix-v1/out) — done by 19:03Z (date -u)
Baseline: `pytest tests/web/test_onepager_source.py` on the build "13 passed in 4.07s".
A1 D1 REPRODUCED (my own scratch copy scratch/Ps-fix-v1/mut = `git archive 584fba9b` + the 6 build files, diff -rq vs worktree empty; probes/mutants.py): V4 (`onepager_pdf`: `timeline_source(st.onepager, …)`) vs the CURRENT test file: "13 passed in 4.48s" (out/v4_old_test.out); restored == worktree True. SURVIVED (the defect is real).
A2 the window (q1_window.py -> out/q1.out, the BUILD): `LodestarState(onepager_window=, onepager_compare_window=)` accepted; all four routes 200 under a window.
   _chain(): Activity 1 3/2, 2 3/3, 3 3/5, 4 3/6 (one-day activities, none a milestone). pair _chain() -> _chain(4): only Activity 2 moves 3/3 -> 3/4.
   window 3/4..3/31: timeline view [Activity 3, Activity 4] of 4 (omitted 2); compare view [Activity 2, 3, 4] of 4 (omitted 1) — matches my hand count BEFORE the probe (row 2 stays: its CURRENT side touches the window's first day).
   handed: "Source: plan.xml · 2 items · generated 2026-03-09 by LODESTAR" (pptx == pdf); "Prior: prior.xml · Current: current.xml · 3 rows · moves in calendar days · generated 2026-03-09 by LODESTAR" (pptx == pdf). No window: "4 items" / "4 rows" (H's literals).
   window 3/5..3/31 (Ps-v1's): 2 items / 2 rows. CHOSEN 3/4..3/31: the three counts (2 items, 3 rows, whole 4) are all different, and the row count leans on "prior OR current touches".
A3 `change_log_doc(st)` = the WHOLE comparison (4 rows under every window: "of 4" printed) — the twin mutant's argument differs from the view's. SURVIVED.
A4 NAME: `lodestar/server.py:101 from schedule_forensics.web.lodestar_shell import NAME`; the four export routes (:921-927) hand `NAME` to the actions (read). For D2.
FELL: nothing.

## D1 — FIXED (tests/web/test_onepager_source.py ONLY; no src change) — done by 19:06Z
Change: `LODESTAR_WINDOW = (2026-03-04, 2026-03-31)` on BOTH slots of the `lodestar` fixture; typed `LODESTAR_TIMELINE` "· 2 items ·" and `LODESTAR_COMPARE` "· 3 rows ·" (hand arithmetic beside them; whole = 4, `LODESTAR_WHOLE`); a control in the test (whole schedule 4 items, whole comparison 4 rows via `change_log_doc`, no typed line says "· 4 "); docstrings made true.
RED / GREEN (`python -u -m pytest tests/web/test_onepager_source.py -q -p no:cacheprovider`, PYTHONPATH = the tree's src:tests):
  BEFORE (old test file) under V4: "13 passed in 4.48s" (out/v4_old_test.out) — the gap.
  AFTER, the build (worktree): "13 passed in 4.62s".
  AFTER under V4 (`onepager_pdf`: `timeline_source(st.onepager, …)`): "1 failed, 12 passed in 4.48s" — FAILED …hands_its_renderer_the_shared_source[render_onepager_deck_pdf]: handed "· 4 items ·" != typed "· 2 items ·" (out/v4_new_test.out).
  AFTER under V4t (`compare_pdf`: `compare_source(change_log_doc(st), …)`; Ps-v1's UNVERIFIED twin, now RUN): "1 failed, 12 passed in 4.59s" — FAILED …[render_onepager_compare_deck_pdf]: "· 4 rows ·" != "· 3 rows ·" (out/v4t_new_test.out).
  AFTER under V3 (a source word on a Timeline page with no slide): "1 failed, 12 passed in 4.39s" — FAILED test_a_page_with_no_slide_carries_no_source_word (out/v3_new_test.out) — the docstring's CONTROL sentence, executed.
  AFTER on H's code (scratch/Ps-fix-v1/H = archive 584fba9b + the new test file; import printed under it): "12 failed, 1 passed in 4.60s" (out/red_H.out) — the one green = the control; the four LODESTAR ids fail by "AttributeError … no attribute 'timeline_source' / 'compare_source'", i.e. PAST `handed == [(site, typed)]`: H's own f-strings hand "2 items" / "3 rows" under the window — the typed lines are H's, not the new function's.
Mutants: 3 of my own (V4, V4t, V3), each in scratch/Ps-fix-v1/mut, "restored == worktree: True" after each.
Docstring claims now, each executed: twelve of thirteen fail on 584fba9b; the control holds there and reds under V3; each PDF site handing the whole list reds its own id (V4, V4t).

## D2 — FIXED (web/onepager_common.py, the comment above PAGE_GENERATOR; comment text only) — done by 19:08Z
Instrument: probes/d2_comment.py <tree> (reads the comment block by `tokenize`; the facts from the tree: which modules name timeline_source / compare_source / PAGE_GENERATOR; the four `actions.*(st, today, text, NAME, made)` routes of lodestar/server.py; where NAME is imported from; EXECUTED: LODESTAR's `/api/state?page=` keys and its two studio pages).
RED (old comment; out/d2_before.out): "FALSE: the comment says LODESTAR's studio hands the functions its name; no lodestar module names them" (+ 2 more), "VERDICT: RED", exit 1. Facts printed: namers = [web/onepager.py, web/onepager_actions.py, web/onepager_compare.py]; routes handing NAME = all four; NAME from schedule_forensics.web.lodestar_shell; studio state keys naming 'source': {timeline: [], compare: []}; pages /onepager (51411 B) and /onepager-compare (71819 B): no data-source, no "generated 2026-03-09".
New comment (last sentence only): "LODESTAR serves neither page: its EXPORT routes hand the actions its own name (``web/lodestar_shell.py``'s ``NAME``). Its studio's source word is no part of stage Ps — stage D2e builds it (ruling R-43)."
  ("serves neither page": `_onepager_body` / `_onepager_compare_body` are called only from web/app.py :4315 / :4402 — grep. Worded so that D2e's build does not make it false: D2e does not own this file.)
GREEN (out/d2_after.out): "VERDICT: GREEN", exit 0.
NO CODE MOVES: 5 changed lines (-2 +3), "every changed line is a comment: True"; `ast.dump(ast.parse(old)) == ast.dump(ast.parse(new))`: True (no attributes; the module is one line longer: 238 -> 239).
NO EXPORT BYTE MOVES: probes/d2_bytes.py, old comment (scratch/Ps-fix-v1/mut, cmp == the start file 660ad9af…) vs worktree: 14 exports (LODESTAR pptx / pdf / xlsx x timeline / compare x whole / window = 12, all 200; POLARIS² onepager_pptx, compare_pptx) — sha256 lines identical (`diff` empty; out/d2_bytes_old.out, d2_bytes_new.out).

## RE-RUNS after both fixes (one process at a time; out/rerun1.out, rerun2.out, guards.out) — 19:08Z–19:12Z by `date -u`
Ps's files: tests/web/test_onepager_source.py "13 passed in 4.40s"; tests/lodestar/test_lodestar_schedule_words.py "109 passed in 29.38s".
Reached by the fixes (grep tests/ for onepager_common and for every name I changed — LODESTAR_TIMELINE / _COMPARE / _WINDOW / _WHOLE are named in my file only):
 test_record_2_2 "22 passed in 2.74s" (the tripwire); monolith_split_contract "88 passed"; onepager_matching_notice "18 passed"; onepager_surface_uid "29 passed"; onepager_fill_and_fit "36 passed"; onepager_progress_layout "99 passed in 10.78s"; onepager_deck_exports "30 passed in 42.40s"; lodestar_server "197 passed in 34.44s".
 lodestar_pyz "2 failed, 34 passed": test_committed_pyz_is_byte_identical_to_a_fresh_build, test_members_are_exactly_the_allowlist_and_each_is_its_source_verbatim = REBUILD NEEDED (expected, as before my change). installer "1 failed, 74 passed": test_embedded_wheel_is_in_lockstep_with_the_source_tree = REBUILD NEEDED (expected).
 tests/guards, 17 files one at a time: all green (8, 5, 8, 25, 22, 40, 17, 12, "102 passed, 2 skipped", 11, 18, 7, 179, 17, 3, 11, 8) — the builder's and Ps-v1's counts.
 python3.10 `ast.parse` of onepager_common.py: parses (3.10.20).
GATE: `python -m ruff check .` "All checks passed!"; `ruff format --check .` "2025 files already formatted"; `python -m mypy src/` "Success: no issues found in 195 source files"; `bandit -q -r src` exit 0.
4th mutant V4p (BOTH pptx sites handing the whole list / comparison; out/v4p_new_test.out): "8 failed, 5 passed in 4.18s" — incl. …shared_source[render_onepager_deck_pptx] and [render_onepager_compare_deck_pptx] by name (+ [timeline-1], [compare-1], the two no-prepared ids, the two LAW 1 ids). So the docstring's "each of the four sites is held to the WINDOW's count" is executed for all four. MUTANT COUNT: 4 (V4 and V4t are the brief's; V3, V4p mine) — one over a strict reading of the cap of 3: said in the RETURN.
Final: worktree test "13 passed"; HEAD 584fba9b; status = the same six paths; only onepager_common.py and test_onepager_source.py differ from the start shas.

## STATUS: FIXED (D1, D2). Files changed by me (2): tests/web/test_onepager_source.py, src/schedule_forensics/web/onepager_common.py (comment only). REBUILD NEEDED (pyz + wheel) — as before me.
## UNVERIFIED
- whole test directories, LODESTAR's and POLARIS²'s browser files, test_lodestar_py310.py: not run (a comment and one test file changed; AST and 14 export digests equal).
- the released-reader run not re-executed (no export byte moved; test_record_2_2 "22 passed").
- the comment's "stage D2e builds it" is a plan (R-43), not a fact of this tree.
## FOR THE LEAD
- The window's row count rests on H's rule "a row stays when its prior OR its current position touches the window" (row 2: 3/3 -> 3/4, the window's first day): typed 3 rows; H's own f-strings hand "3 rows" (red_H.out: the four LODESTAR ids fail PAST `handed == typed`).
- No LODESTAR test of this file runs WITHOUT a window any more; the unwindowed "4 items" / "4 rows" lines stay covered by POLARIS²'s K = 2 ids (130 of 130 inside the window) and by probes only.
RETURN written 19:13Z
