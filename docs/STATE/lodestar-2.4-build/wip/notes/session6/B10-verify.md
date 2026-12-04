# B10-verify — independent adversarial verification of stage B10 (bounds: G36 interning + four-schedule bound,
# cached_layout key on hit; G31 task / element caps; the measurements)

Verifier, session 6, 2026-12-04 (~17:15Z). Worktree under test: /tmp/claude-0/s/860729141718/scratchpad/wt/B10
(detached at 24e70cb3; NOT edited — read-only git only). Scratch: /tmp/claude-0/s/860729141718/scratchpad/build/B10-verify/
Builder's notes + return = TESTIMONY. Machine: 4 CPUs, load avg 0.14 at start (quiet).

## Check 1 — only B10-owned files changed; the baseline equals 24e70cb3's src
- `git -C wt/B10 status --short` -> 7 entries, ALL staged, none unstaged, no untracked:
  M schedule_read.py, M lodestar_history.py, M lodestar_schedule.py, M onepager_common.py, A tests/lodestar/test_lodestar_bounds.py,
  M tests/reports/test_onepager_fill_and_fit.py, M tests/reports/test_schedule_read.py. `git diff --stat` (unstaged) empty.
  `git status --ignored`: only .ruff_cache/ (+__pycache__). lodestar/LODESTAR.pyz untouched in the worktree.
- `git diff HEAD --stat` -> "7 files changed, 763 insertions(+), 13 deletions(-)".
- Ownership, read hunk by hunk:
  * schedule_read.py: two constants beside MAX_SCHEDULE_BYTES, a NEW class `_Census` (the refusals), `_parse_document`'s
    docstring + its two handler lines. Nothing else. (brief: ONLY `_parse_document` + the caps' constants and refusals) OK.
  * onepager_common.py: `cached_layout` only (docstring + one line `cache[page] = (key, hit[1])`). OK.
  * lodestar_schedule.py: module docstring (3 lines re-worded to name `bound`) + ADDED MAX_HELD, Values, bound(). OK (additions).
  * lodestar_history.py: owned whole (module docstring, import of lodestar_schedule, SLOTS, record/undo/redo call _bound,
    History._bound, _key). OK.
  * tests: test_lodestar_bounds.py NEW; test_schedule_read.py +146/-0; test_onepager_fill_and_fit.py +17/-0 (additions only). OK.
- Baseline: `git archive 24e70cb3 src | tar -x -C B10-verify/base24` then
  `diff -r -q -x __pycache__ base24/src build/B10/before/src` -> rc 0 (identical; 195 .py each). The builder's baseline HOLDS.
- Context (read-only): the MAIN tree is now at b7a2c58e (B5 committed on 24e70cb3) with B10's seven files STAGED and
  LODESTAR.pyz modified — the lead's integration, not this worktree; not touched by me.
- PYTHONPATH proof: `cd wt/B10 && PYTHONPATH=wt/B10/src python -c "import schedule_forensics as s; print(s.__file__)"`
  -> /tmp/claude-0/s/860729141718/scratchpad/wt/B10/src/schedule_forensics/__init__.py ; with PYTHONPATH=B10-verify/base24/src
  -> .../B10-verify/base24/src/schedule_forensics/__init__.py (the baseline runs are the baseline's code).
RESULT check 1: PASS.

## Check 2 — new/changed tests GREEN on the worktree, RED BY NAME on the baseline (behavioural reasons)
- GREEN: `cd wt/B10 && PYTHONPATH=wt/B10/src python -u -m pytest tests/lodestar/test_lodestar_bounds.py
  tests/reports/test_onepager_fill_and_fit.py::test_a_hit_serves_the_same_slide_and_keeps_the_state_it_was_asked_for
  tests/reports/test_schedule_read.py::{test_a_file_past_the_task_cap_is_refused_by_name,
  test_a_project_of_tiny_elements_past_the_element_cap_is_refused_by_name, test_no_tracked_schedule_comes_near_either_cap}
  -q -p no:cacheprovider -rA` -> "14 passed in 5.66s" (B10-verify/green_new.out).
- RED on the pristine baseline (same test files, PYTHONPATH=B10-verify/base24/src) -> "13 failed, 1 passed in 2.18s"
  (B10-verify/red_base.out). Reasons, by name:
  * test_sixty_alternating_re_uploads_keep_two_schedules_alive: AssertionError "timeline" (_alive != 2) — behavioural.
  * test_the_same_file_dropped_twice_is_a_new_document_holding_the_held_schedule: "the held schedule object is taken" — behavioural.
  * test_the_same_file_on_both_compare_slots_holds_one_schedule: prior.schedule is not current.schedule — behavioural.
  * test_a_fifth_schedule_drops_the_oldest_captures_schedule_and_keeps_its_documents: assert 5 == 4 — behavioural.
  * test_undone_to_a_pair_that_lost_its_schedules_a_target_asks_for_both_files: assert 6 == 4 — behavioural (the bound).
  * test_a_slots_schedule_is_never_let_go: 6 == 4; test_a_cache_entry_that_alone_holds_a_fifth_schedule_is_dropped: 5 == 4.
  * test_a_cache_hit_lets_go_of_the_first_keys_document: the key still `is` the FIRST document — behavioural (M2's S11).
  * test_the_walk_runs_after_an_undo_and_a_redo_and_counts_the_redo_list: "undo" (7 alive) — behavioural.
  * test_a_hit_serves_the_same_slide_and_keeps_the_state_it_was_asked_for (POLARIS² side): key is the first doc — behavioural.
  * the 3 cap tests: AttributeError (no MAX_SCHEDULE_TASKS / _ELEMENTS) — NOT behavioural, so re-run on base24c =
    the baseline + the two constants ONLY (no enforcement):
    `PYTHONPATH=B10-verify/base24c/src pytest <the 3 cap tests>` -> "2 failed, 1 passed in 3.87s" (red_base_constants.out):
    task cap -> "Failed: DID NOT RAISE ScheduleError" (line 2137); element cap -> "DID NOT RAISE" (line 2178) — behavioural.
    test_no_tracked_schedule_comes_near_either_cap PASSES there: it is a VALUE guard (constants vs the tracked corpus); its
    teeth are a value mutant (check 3), not the baseline. Not a defect (the builder's "seen red: the reader as it was"
    was the AttributeError kind — testimony slightly overstated).
  * test_a_document_that_differs_only_in_its_digest_is_a_change_and_a_let_go_one_is_not: PASSES on the baseline — a pin
    of today's behaviour (builder says so); its teeth = a changed()-mutant (check 3).
RESULT check 2: PASS (12 of 14 red on behaviour on the baseline / constants-only baseline; the 2 pins are mutant-proven below).

## Check 3 — the verifier's OWN mutants (scratch copies B10-verify/mut/<id>/src; tests run from the worktree's files
## with PYTHONPATH=<copy>, PYTHONDONTWRITEBYTECODE=1; runner B10-verify/tools/mutate.py, spec tools/mutants_v.json -> mut_v.json)
| id | rule attacked | tests run | result |
|---|---|---|---|
| V1 | a cap's refusal SENTENCE at its real value: both lose the thousands separator ("200000", "5000000") | test_schedule_read.py, test_lodestar_bounds.py, test_lodestar_intake.py | SURVIVED (rc 0) |
| V2 | the task census sees every carrier: a plain (un-namespaced) `<Task>` no longer counted | test_schedule_read.py | SURVIVED |
| V2b | same, the plain `<Tasks>` table never opens the count | test_schedule_read.py | SURVIVED |
| V3 | the bound's census sees every carrier: a layout-cache key's FIRST value only (`_key` -> entry[0][:1]) | test_lodestar_bounds.py, test_onepager_fill_and_fit.py | SURVIVED |
| V11 | a cache entry dropped only when ALL its docs are past the bound (`stays`: all -> any) | same | SURVIVED |
| V4 | the claimed bound: MAX_HELD 4 -> 5 | test_lodestar_bounds.py | KILLED by name: fifth_schedule…, undone_to_a_pair…, slots_schedule_is_never_let_go, cache_entry_that_alone…, walk_runs_after_an_undo… |
| V5 | "refused as it ARRIVES": the element counted at its END | test_schedule_read.py | KILLED: test_a_project_of_tiny_elements_past_the_element_cap_is_refused_by_name (assert 52 == 50) |
| V6 | nothing of the file in the sentence: the task refusal quotes the element's tag | test_schedule_read.py | KILLED: test_a_file_past_the_task_cap_is_refused_by_name (exact sentence) |
| V7 | interning keeps the HELD object: the FRESH one made canonical (slots looked at first) | test_lodestar_bounds.py | KILLED: test_the_same_file_dropped_twice…, test_a_cache_hit_lets_go… |
| V18 | the walk's place: run BEFORE the new step is appended | test_lodestar_bounds.py | KILLED: same_file_dropped_twice…, fifth_schedule…, slots_schedule…, cache_entry_that_alone… |
Survivors were then run against the BROAD suite (tools/mutants_broad.json -> mut_broad.json; see below) and attacked for
equivalence through the REAL route with my probe (check 4) — NONE is equivalent:
- V3 and V11: scenario B of probe/srvprobe.py (Compare laid out with PRIOR=EVM1, CURRENT=Project2; an undo made from the
  TIMELINE page puts CURRENT back to EVM2 without laying Compare out; Project5 and jacked_up_schedule_2_with_deadline dropped
  on the Timeline clear the redo list -> Project2 is held by Compare's cache key ALONE): worktree -> gc=4 walk=4, the entry
  dropped; V3 -> "gc=5 walk=5; compare key present=True; key docs holding a schedule=['EVM1…','Project2…']"; V11 -> the same.
  Reachable through the real server, five schedules alive, every test green => DEFECT (test gap): no test pins the walk
  over a MULTI-document (Compare) cache key; the hand-built walk test puts its stray doc at key[0] only.
- V2 (and V2b): both the product importer (`importers.mspdi.parse_mspdi_text`) and the reader READ an un-namespaced
  `<Project>` (probe/nsprobe.py: 3 tasks each), so it is a real input class (G14). Scenario D1 through the real route,
  cap patched to 50: worktree refuses 51 un-namespaced tasks by the sentence; V2 -> "Read crafted.xml: 51 tasks." (read,
  committed). Every tracked MSPDI is namespaced (census below), and every cap test builds `<Project xmlns=…>` (`_doc`'s
  default root) => DEFECT (test gap): the plain-tag branch of the task census is pinned by nothing.
- V1: at the real cap the operator-facing sentence would read "more than 200000 tasks" / "5000000 XML elements"; the tests
  patch the caps to 3 / ~200 / 50, where `:,` is invisible, and no test or archive probe pins the sentence at the real value
  => DEFECT (minor; test gap on the words at the real number).
- BROAD runs of the survivors (tools/mutants_broad.json -> mut_broad.json):
  * VA = V1+V2+V2b on test_schedule_read, test_schedule_slack, test_onepager_schedule_model, lodestar intake/server/schedule/
    schedule_actions/restore_api/bounds/mpp_bridge -> "14 failed, 922 passed in 450.00s". The 14 are ENVIRONMENTAL: an
    UNMUTATED scratch copy of wt/B10/src (mut/CONTROL, `diff -r` == the worktree's) fails the SAME 14 ids -> "14 failed in
    282.86s" (control_scratch_src.out): the vendored .mpp converter is not found from a src outside the checkout ("The .mpp
    converter was not found: there is no mpxj folder beside LODESTAR"). So V1, V2, V2b SURVIVE the broad suite.
  * VB = V3+V11 on every tests/lodestar file but pyz/browser + fill_and_fit + test_onepager_page + monolith contract ->
    "2 failed, 520 passed in 103.71s"; the 2 are among the control's environmental 14. V3, V11 SURVIVE the broad suite.
  * (slip, owned: the control run overlapped VB for about 1.5 min — two pytest processes of mine at once; pass/fail only,
    no timing taken from either; the control's 14 equal VA's 14 exactly.)
- More own mutants, KILLED by name (tools/mutants_v8.json -> mut_v8.json; a symlink farm B10-verify/farm for the TEST's census):
  * V8  element cap 4,800,000 (a tenth < 484,889) -> RED test_no_tracked_schedule_comes_near_either_cap (+ the value pin).
  * V8b task cap 21,000 (a tenth < 2,126)        -> RED test_no_tracked_schedule_comes_near_either_cap (+ the value pin).
  * V9  the test's census blind to gzipped files  -> RED test_no_tracked_schedule_comes_near_either_cap ("assert 18 >= 29").
  * V10 the test's census blind to 00_REFERENCE_INTAKE -> RED same test ("assert 0 >= 14").
  (farm control, unmutated copy: "1 passed in 4.92s".)
- My OWN census of tracked schedules (probe/census.py -> probe/census.out; `git ls-files` over the WHOLE tree, plain / gzip /
  every zip member, root `<Project>` by the std-lib parser): 43 schedules = 29 under tests/fixtures + 14 under
  00_REFERENCE_INTAKE, none elsewhere, none inside a zip, NONE un-namespaced; max elements 484,889 (Large_Test_File_Leveled),
  max tasks 2,126; densest 35,303 el/MiB (TP5) -> 2,259,407 at 64 MiB; densest file > 1 MiB 22,850/MiB -> 1,462,401;
  densest tasks 1,342.9/MiB (TP5) -> 85,944 at 64 MiB (builder: 85,950 — rounding, immaterial). The builder's census HOLDS.
RESULT check 3: 16 own mutants; 11 killed by name; 5 SURVIVED and none is equivalent (V1, V2, V2b, V3, V11) => DEFECTS
(test gaps; the code itself is right on each — shown by the probe), listed in the return.
