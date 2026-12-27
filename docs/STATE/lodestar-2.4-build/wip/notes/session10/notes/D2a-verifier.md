# D2a verifier notes (A176 G1) — running
- started: read LEAD-RULINGS-A176, _COMMON-R, D2a brief, builder RETURN.
- import proven: PYTHONPATH=$W/src:$W/tests -> $B/wt/D2a/src/schedule_forensics/__init__.py ; HEAD cc165f5 (rev-parse)
- (1) diff read whole: 7 src + 5 test diffs + 2 new test files. _done_part == L-1+L-15 verbatim; shade_part == L-1.2 verbatim.
  Compare schedule flag = bool(doc.current_derived) (deviation, builder-declared). grep: OnePagerItem( built only in lodestar_schedule
  (shape/percent), session_payload (base, then replace w/ shape), onepager.py 1350 (Excel parse: positional 8 args, no percent/shape), risks.
- GAP found by reading: test_session_payload_done_part record test has NO summary (brief: CURRENT carries a COMPLETE summary and an
  in-progress summary; L-1.5 "live AND restored"). _plan's only summaries are UID 0 (project, left out) and 5 (unflagged). -> probe it.
- gate in tree: ruff "All checks passed!"; format "1816 files already formatted"; mypy "Success: no issues found in 195 source files"; bandit exit 0
- owned files in tree: progress_layout 72 passed; done_part 58; deck_fallback 28; schedule_model 6; window 15; record_2_2 22 (tripwire); session_payload_schedule 94; date_runs 92 passed 1 skipped
- old worktree $B/scratch/D2a/old (cc165f5 + builder TEST files): progress_layout 71 failed 1 passed (slack-status pin); done_part 43 failed 15 passed (percent round trips);
  deck_fallback 6 failed 22 passed; schedule_model 1 failed; window collection ERROR (ADDED_2_5_ITEMS missing); session_payload_schedule 2 failed 92 passed;
  date_runs moved pins: 2 failed 2 errors (switch_off fixtures need ADDED_2_5).
- LODESTAR_PRISTINE_SRC=old/src -k switch_off: 4 passed (pristine checkout compare). SHA unchanged e20e78d6...
- Z digests: builder's Z test on OLD src (op.ADDED_2_5=() injected): 3 passed -> Z1/Z2/Z3 equal pristine.
- raw-XML oracle (v/probes/rawwit.py, regex + Fraction, no reader): all 13 witness literals match; raw census 108/107/609, 162/117 summaries (both SSI).
- mutant worktree $B/scratch/D2a/v/mutwt = cc165f5 + git apply d2a.patch + 2 new test files (cmp identical to tree)
- MUTANTS (v/probes/mutate.py on v/mutwt; v/mutants.out): 20 mutants, EVERY one red by name (list in RETURN). worktree restored (cmp == tree).
- summaries probe (v/probes/summaries_rt.py -> v/summaries_rt.out): CURRENT complete summary + in-progress summary w/ Stop: done_part None live and
  restored at pptx/pdf/xlsx, compare layout restored == live, shaded only ['1','4']. BEHAVIOUR OK; the brief's record test lacks this case (test gap).
- old reader (cc165f5 src) vs new exports (v/exports): with a complete task -> pptx/pdf/xlsx all "wider than eleven cells"; with no complete task and no Stop -> restored.
- py3.10.20 probe (v/py310.out): shade_part/shade_shows/progress_x/extras_text/format_value_days '−1.50 d'/_done_part 0.6/_values_row 12 '0.6'/_values_of/_from_shapes OK
- NEXT: full regression set in background -> v/regress.txt
- regression set launched in background (LODESTAR_PYTHON310 set) -> v/regress.txt; waiting (no other python meanwhile).
- after it: twelve POLARIS² non-browser files; shape/derived equivalence probe; then RETURN + remove scratch worktrees old, mutwt.
- REGRESSION (tree): "3 failed, 4357 passed, 1 skipped, 2 deselected in 1346.66s" — pyz lockstep x2 (EXPECTED, 7 members named) +
  test_lodestar_schedule_page_browser::test_mutation_schedule_forms_left_to_navigate_are_counted "timed out: CURRENT loaded" (SAME as builder's run).
  Alone x3 in tree: "1 passed" x3. Now running tests/lodestar alone (bg) -> v/lodestar_dir.txt to see if it reproduces outside the full run.
- tests/lodestar alone in tree: "2 failed, 1872 passed in 826.06s" (pyz x2 only) -> browser test green there.
- old worktree restored to pristine cc165f5 (git show > file; new test files removed); full regression on PRISTINE in bg -> v/regress_pristine.txt
- PRISTINE full regression (old wt restored): "4227 passed, 1 skipped, 2 deselected in 1276.52s" — browser test GREEN there.
- new tests + deck_fallback + the browser test in one process: "159 passed" (not reproduced). Next: tests/reports + browser file (bg) -> v/iso2.txt
- RETURN written; worktrees old + mutwt removed; tree diff sha unchanged (ee13dd19...). VERDICT FIX-NEEDED (test gap + unresolved browser red).
