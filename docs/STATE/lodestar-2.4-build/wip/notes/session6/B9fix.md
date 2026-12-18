# B9fix — close B9-verify's D1 (mutant V02: a re-keying `mapping` on CURRENT logged as two steps) — session 6

Worktree: /tmp/claude-0/s/860729141718/scratchpad/wt/B9fix (detached 24e70cb3 = f0f630b8 + dee654ae + 24e70cb3).
I may edit ONLY tests/lodestar/test_lodestar_schedule_actions.py. Commit nothing; no git write (git run with
--no-optional-locks; pytest -p no:cacheprovider; PYTHONDONTWRITEBYTECODE=1; ruff --no-cache).
Scratch: /tmp/claude-0/s/860729141718/scratchpad/build/B9fix/ (before/, logs/, probes/, mut/).

## Progress (written as I go)
- [x] read COMMON-S6, B9.md, B9-verify.md (V02, probes/probe_rekey.py, mut/mutate.py), S6-lead.md, the test file,
  lodestar_actions._mapping / perform / _schedule_loaded, lodestar_history (record/changed/capture), onepager_links
  (Link: labels + idents compare=False; rebind), builder's campaign (build/B9/campaign: M01-M28, no two-step mutant).
- [x] baseline copy BEFORE any edit: build/B9fix/before/{src,tests}
- [x] worktree HEAD 24e70cb3; 0 changed / 0 ignored files at start; lodestar_actions.py and the test file are
  byte-identical (sha256 313299bb… / 5fdb7d7f…) to wt/B9's, the tree the verifier ran V02 on.
- [x] import proof: `PYTHONPATH=<wt>/src python -c "import schedule_forensics as s; print(s.__file__)"` ->
  /tmp/claude-0/s/860729141718/scratchpad/wt/B9fix/src/schedule_forensics/__init__.py
- [x] QC-3 premises on the pristine tree + V02 copy
- [x] new test; docstring fix
- [x] red under V02 by name (scratch copy build/B9fix/mut/V02/src); green on the tree
- [x] gate: actions test file + tests/reports/test_record_2_2.py; whole-tree ruff check / ruff format --check

## QC-3 premises (before the first edit) — logs under build/B9fix/logs/
- P1 HELD (tree): the verifier's probe_rekey.py (copied to build/B9fix/probes/) on MY worktree's src -> link
  re-keyed ('993903541e3082af','92124a688711a50b') -> ('20816d3e756fe798','1dc467838fb9cd13'), links UNEQUAL across
  the mapping, new log entries ['CURRENT schedule fields changed'] (ONE), one undo: every content slot identical,
  doc back True, links back True (logs/probe_rekey_tree.txt). (First attempt rc 1: PYTHONPATH lacked <wt>/tests —
  lodestar_probe imports web.onepager_twin; my setup error.)
- P2 HELD: V02 re-created VERBATIM (old/new copied from build/B9-verify/mut/mutate.py) on a scratch COPY of my
  worktree's src -> build/B9fix/mut/V02/src (mut/make_mutant.py: anchor occurs exactly once, parse-checked, diff =
  the 2 inserted lines only; logs/make_V02.txt). Same probe under it: ['CURRENT schedule fields changed' x2], one
  undo -> doc back False, links back True = the half undo (logs/probe_rekey_V02.txt).
- P3 HELD: V02 SURVIVES the existing file: `cd <wt> && PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=mut/V02/src python -u -m
  pytest tests/lodestar/test_lodestar_schedule_actions.py -q -p no:cacheprovider --tb=line -rf` -> rc 0 "17 passed in
  24.05s" (logs/V02_existing_file.txt) -> a new test is needed.
- P4 (WHY, by reading + execution): Link's labels and idents are compare=False; History.record (not always) logs only
  when `changed()` (a is not b and a != b); in the existing mapping test the remap changes the links' LABELS only
  (keys are Unique-ID keys before and after) -> V02's second record sees equal links and logs nothing -> V02 is
  indistinguishable there in count AND identity. A re-key needs a link keyed by swimlane+name (an Excel list) and a
  schedule whose items are keyed by Unique ID once drawn (key_aliases maps the old key onto the new one).
- P5 CLASS BESIDE THE CASE (QC-3) — FOUND: the Timeline branch of _mapping re-binds st.onepager_links the same way.
  probes/probe_rekey_timeline.py (an Excel list on the Timeline, a link, the schedule dropped unmapped, its fields
  chosen): tree -> re-keyed, ONE entry, one undo identical (logs/probe_rekey_timeline_tree.txt). Mutant V02t (the
  Timeline's twin of V02: record after `st.onepager = now`, before re-captured) -> two entries, half undo
  (logs/probe_rekey_timeline_V02t.txt), and it SURVIVES the existing file: rc 0 "17 passed in 22.83s"
  (logs/V02t_existing_file.txt). No other test drives a Timeline mapping (grep '"mapping"' over tests/: only the
  server generation test's Compare id and a signature check). => the new test covers BOTH pages (parametrized).
- P6 HELD (the PLANNED witness, with the test file's OWN fixtures — CURRENT_XML, MAP — and an Excel list of the
  plan's tasks by swimlane+name: Engineering/Design 3/2, Engineering/Build 3/3, Verification/Test 3/5;
  probes/probe_plan_witness.py imports the test module itself): GET /api/state?page=<p> gives the linkable keys
  without a log entry; the drop says "Nothing is drawn yet"; after the drop items == () and the link is as drawn;
  the mapping re-keys it on BOTH pages to the keys the mapping's own `linkable` lists (Build re-keyed although it
  slipped a day: the alias, not the dates); tree: 1 entry, undo -> doc `is` held, links `is` links, every content
  slot identical, log back; redo -> the mapping's objects. V02: [compare] 2 entries + half undo, [timeline] fine.
  V02t: [timeline] 2 entries + half undo, [compare] fine (logs/probe_plan_witness.txt).
- Teeth mutants built for the identity assertions (count kept right): V02b (ONE entry, its 'before' re-captured after
  CURRENT's document moved -> undo gives back the links only) and V02c (ONE entry, its 'before' carrying the
  re-bound links -> undo gives back the document only) (logs/make_V02b.txt, make_V02c.txt).
- Docstring claims: only ONE place in the file claims a two-step mutant (line 405-406, the mapping test); the
  builder's campaign (build/B9/campaign M01-M28) holds no two-step mutant; its M09 (slack not re-derived) backs
  the OTHER claim in that docstring (red at :432) — to be re-run by me before I keep it.

## EDIT (DONE) — tests/lodestar/test_lodestar_schedule_actions.py only (git diff --stat: 79+, 2-)
- imports: HEAD (lodestar_probe), Link (reports.onepager_links, for the helper's type).
- LIST_ROWS: an Excel list of the plan's tasks by swimlane+name (Engineering/Design 3/2, Engineering/Build 3/3,
  Verification/Test 3/5) — CURRENT_XML's Build is 3/4 (slipped): re-keyed through the alias all the same.
- NEW test_a_mapping_that_re_keys_a_logic_link_is_one_step_and_one_undo_takes_both_back[compare|timeline]
  (placed right after the redraw test): Excel list(s) loaded; linkable keys read from GET /api/state?page=<p> (no log
  entry); link Design -> Build; CURRENT_XML dropped (Compare: on CURRENT, PRIOR an Excel list -> unmapped); asserts
  the drop says CHOOSE, items == (), the link as drawn; `mapping` (MAP); asserts the link RE-KEYED to the keys the
  mapping's own `linkable` lists, disjoint from the list's keys, and links UNEQUAL across (the test's own premise:
  if a change ever made them equal again, it fails here instead of passing toothless); then
  :510 `_log(live) == [*log, label]` (exactly ONE new entry); undo toast "Undid: <label>";
  :514 `back is doc and back_links is links` (identity); :515 every content slot `is` the captured one + log back;
  redo -> the mapping's own objects (identity) + one entry again.
- the redraw test's docstring: the false "Seen red ... under one that logs the document and the links as two
  steps" replaced by the truth (NOT red under V02: its links change only in labels and stored identities, which
  Link equality leaves out; the re-keying test below is the one red under it). Its other claim (red under a remap
  that does not derive the slack again) RE-VERIFIED by me: builder's M09 re-created verbatim on a scratch copy
  (mut/M09/src) -> the redraw test FAILED at :432 (every slack_days None vs the replica), "1 failed in 1.76s"
  (logs/M09_mapping_test.txt). Kept.
- whole-file ruff check / ruff format --check on the file: clean.

## RED / GREEN (one pytest at a time; cwd = worktree; PYTHONDONTWRITEBYTECODE=1; -p no:cacheprovider)
- GREEN on the tree: `PYTHONPATH=<wt>/src python -u -m pytest "tests/lodestar/test_lodestar_schedule_actions.py::
  test_a_mapping_that_re_keys_a_logic_link_is_one_step_and_one_undo_takes_both_back" -q -p no:cacheprovider` ->
  rc 0 "2 passed in 1.49s" (logs/new_test_tree.txt).
- RED BY NAME, same command with PYTHONPATH=build/B9fix/mut/<ID>/src:
  * V02 (B9-verify's, verbatim) -> rc 1 "1 failed, 1 passed in 1.41s": FAILED ...[compare] at :510 (the count:
    two entries); [timeline] PASSED (logs/new_test_V02.txt).
  * V02t (the Timeline's twin, the class beside the case) -> rc 1 "1 failed, 1 passed in 1.28s": FAILED
    ...[timeline] at :510; [compare] PASSED (logs/new_test_V02t.txt).
  * V02b (ONE entry, undo gives back only the links) -> rc 1 "1 failed, 1 passed in 1.28s": FAILED [compare] at :514
    (`back is doc` False) (logs/new_test_V02b.txt).
  * V02c (ONE entry, undo gives back only the document) -> rc 1 "1 failed, 1 passed in 1.29s": FAILED [compare] at
    :514 (`back_links is links` False) (logs/new_test_V02c.txt).
  * identity alone vs V02: a scratch COPY of tests/ (mut/teeth_no_count) with the count assertion removed -> tree
    "2 passed in 1.26s"; V02 -> "1 failed, 1 passed in 1.44s", FAILED [compare] at the identity assert (:513 there)
    (logs/teeth_no_count.txt).

## FINAL (on the final file, sha256 70a9415349ecf865…; logs under build/B9fix/logs/)
- LIST_ROWS comment reworded once more after the first runs (comment only, same line count); the new test's
  docstring gained its "Seen red" sentence after the first runs (+3 lines: :510 -> :513, :514 -> :517). Every
  run below is on the FINAL file.
- GATE: `cd <wt> && PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=<wt>/src python -u -m pytest
  tests/lodestar/test_lodestar_schedule_actions.py tests/reports/test_record_2_2.py -q -p no:cacheprovider` -> rc 0
  "41 passed in 29.61s" (gate_pytest_final.txt; TRIPWIRE green). Whole tree: `ruff check --no-cache .` -> "All checks
  passed!" rc 0; `ruff format --check --no-cache .` -> "1567 files already formatted" rc 0 (gate_ruff_final.txt).
- RED BY NAME on the final file (final_new_test_<ID>.txt):
  V02  -> FAILED ...one_undo_takes_both_back[compare] at :513 (count: two entries); [timeline] PASSED. "1 failed, 1 passed"
  V02t -> FAILED ...[timeline] at :513; [compare] PASSED. "1 failed, 1 passed"
  V02b -> FAILED ...[compare] at :517 (`back is doc` False). "1 failed, 1 passed"
  V02c -> FAILED ...[compare] at :517 (`back_links is links` False). "1 failed, 1 passed"
  count assert removed (scratch copy mut/teeth_no_count, from the final file): tree "2 passed in 1.51s"; V02 ->
  FAILED [compare] at the identity assert (:516 there) "1 failed, 1 passed in 1.79s" (teeth_no_count_final.txt).
- WHOLE FILE under the survivors (before the docstring-only edits; assertion code identical): V02 -> "1 failed, 18
  passed in 24.59s", only [compare] red; V02t -> "1 failed, 18 passed in 26.32s", only [timeline] red
  (whole_file_V02.txt, whole_file_V02t.txt). Before my edit both were "17 passed" (V02_existing_file.txt,
  V02t_existing_file.txt).
- Stability: the new test 5 times on the tree -> "2 passed" x5 (new_test_repeat5.txt).
- Docstring claims checked by EXECUTION (probes/probe_docstring_claims.py -> logs/probe_docstring_claims.txt):
  (a) the redraw test's remap: keys/kind same, labels changed, stored identities changed ('engineering' ->
  'phase1'), links EQUAL -> "change only in their labels and stored identities" true; (b) the re-keyed ends ==
  the Unique-ID keys of tasks 1 and 2 (item_keys' uid form), != the list's keys; the list's keys == the plan's
  name keys (the alias route) -> "its items are keyed by Unique ID" true.
- HYGIENE: worktree = ONLY tests/lodestar/test_lodestar_schedule_actions.py modified (79+, 2-), 0 ignored files (no
  __pycache__/.ruff_cache/.pytest_cache), src identical to build/B9fix/before/src (diff -rq). No commit. One
  caveat: my very FIRST git call (`git status --short --ignored`) ran without --no-optional-locks and may have
  refreshed the worktree's index stat cache (no content change); every later git call used --no-optional-locks.
- NOT RUN (outside the named gate): mypy / bandit (no src change); test_lodestar_server.py and the other LODESTAR
  files (unchanged; the new test shares no state with them: its own live server per test).
- REBUILD NEEDED: NO (a test file; not an archive member — tools/lodestar/build_lodestar.py MODULES carry src only).

## FALLEN / FOUND
- FALLEN (inherited claim): the redraw test's docstring "Seen red ... under one that logs the document and the
  links as two steps" — never run (no such mutant in build/B9/campaign) and FALSE (V02 green on it). Corrected.
- SURVIVED re-check: the same docstring's "Seen red under a mapping that does not derive the slack again" (M09,
  re-run by me: red at :432).
- FOUND (class beside the case): V02t, the Timeline's twin of V02, ALSO survived every B9 test (17 passed) — not
  in B9-verify's notes. Now killed by the same test's [timeline] case.
## STATUS: DONE. Return sent.
