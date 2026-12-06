# B9-verify — independent adversarial verification of B9 (the actions) — session 6
Worktree under test: /tmp/claude-0/s/860729141718/scratchpad/wt/B9 (detached f0f630b8). READ-ONLY to me.
Scratch: /tmp/claude-0/s/860729141718/scratchpad/build/B9-verify/ (logs/, probes/, mut/).
Builder's notes + return = TESTIMONY.

## Progress (written as I go)
- [x] (0) baseline equals f0f630b8's src; import proof
- [x] (1) only B9-owned files changed
- [x] (2) new/changed tests green on wt; red by name on baseline (behavioural reason)
- [x] (3) >= 4 own mutants killed by name
- [x] (4) own HTTP probe: load pair, target, switches, swap, clear, undo, export, restore
- [x] (5) tripwire test_record_2_2 + test_lodestar_server green
- [x] (6) whole-tree ruff/format/mypy/bandit
- [x] (7) py3.10 scratch build + run edited archive member

## (0) baseline + import proof — PASS
- `git archive f0f630b8 src tests tools lodestar pyproject.toml | tar -x -C B9-verify/base_f0`;
  `diff -rq build/B9/before/src base_f0/src` -> rc 0 (IDENTICAL); same for tests -> rc 0.
- `PYTHONPATH=$WT/src python -c "import schedule_forensics as s; print(s.__file__)"` ->
  /tmp/claude-0/s/860729141718/scratchpad/wt/B9/src/schedule_forensics/__init__.py ; ACTIONS has mapping/slack/target.
  Baseline (PYTHONPATH=base_f0/src) -> base_f0/src/...; ACTIONS without them.
- Worktree hygiene before my runs: `git status --short --ignored` -> 0 ignored files, no __pycache__; I run with
  PYTHONDONTWRITEBYTECODE=1, pytest -p no:cacheprovider, ruff --no-cache, mypy --cache-dir in my scratch.

## (1) only B9-owned files changed — PASS
- `git status --short` (wt): M lodestar_actions.py, M lodestar_schedule.py, M tests/lodestar/test_lodestar_schedule.py,
  M tests/lodestar/test_lodestar_server.py, ?? tests/lodestar/test_lodestar_schedule_actions.py. Nothing else; 0 ignored.
- Every one is B9's in the plan's "Files owned" table (lodestar_actions.py own; lodestar_schedule.py own (additions);
  test_lodestar_schedule.py "may ADD tests"; test_lodestar_server.py "ids for B8's generation test"; the new file own).
- lodestar_schedule.py diff: ONLY `reuse_mapping` added + module docstring line — B2's functions untouched.
- test_lodestar_schedule.py diff: ONLY one test appended (test_a_mapping_is_reused_by_key_only_where_this_file_carries_its_fields).
- test_lodestar_server.py diff: confined to B8's generation test (`_SCHEDULE_ACTIONS`, `_meanwhile`, the parametrized
  test: ids 7 -> 10). Two asserts relaxed for the 3 new ids only: `after.derived != "schedule" or action in
  _SCHEDULE_ACTIONS` (needed: the slot holds the ACTION's schedule doc), compensated by a NEW `after.source !=
  "plan.mpp"` for all ids; `labels.count("CURRENT schedule loaded") == (action in _SCHEDULE_ACTIONS)` (== 0 for old ids
  = the old `not in`).
- onepager_actions.py (shared with POLARIS2) NOT touched; STATE_KEYS/OWNED test file not touched; committed
  lodestar/LODESTAR.pyz unchanged vs HEAD (sha256 1630ec6e53eef491...).

## (2) new/changed tests: GREEN on wt, RED by name on the baseline — PASS (with a classification note)
- GREEN (wt): `cd $WT && PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$WT/src python -u -m pytest
  tests/lodestar/test_lodestar_schedule_actions.py tests/lodestar/test_lodestar_schedule.py::test_a_mapping_is_reused_by_key_only_where_this_file_carries_its_fields
  "tests/lodestar/test_lodestar_server.py::test_a_result_whose_slot_changed_meanwhile_is_refused_never_committed"
  -q -p no:cacheprovider -rA` -> rc 0 "28 passed in 26.97s" (logs/green_new.txt; first line = the wt's __init__.py).
  Worktree still 0 ignored files afterwards.
- BASELINE = f0f630b8's src + the wt's 3 test files (B9-verify/red_base; PYTHONPATH proven = red_base/src):
  rc 1 "26 failed, 2 passed" (logs/red_base.txt) — BUT the 7 OLD server ids failed there only because my extract
  lacked 00_REFERENCE_INTAKE/ (`_MPP` is read from it inside a thread: "the .mpp never reached the converter",
  `first == []`). MY setup error, not the baseline's: symlinked the wt's 00_REFERENCE_INTAKE (read-only) and re-ran
  the server ids -> rc 1 "3 failed, 7 passed in 2.38s" (logs/red_base_server.txt) = the builder's figure.
- Classification of the baseline reds (by the failure line, not testimony):
  * new file, 17 tests: 15 red / 2 green. 14 red with 404 "no studio action named 'mapping'|'target'" (NON-behavioural:
    the action does not exist), 1 red for a BEHAVIOURAL reason —
    test_a_compare_pair_loaded_through_the_real_route_round_trips_field_equal_through_both_doors: AssertionError
    ('unmapped','xlsx') (restored SlackInfo vs live None = B4's P3). 2 green by design: the swap and clear PINS.
  * test_lodestar_schedule.py's new test: AttributeError no `reuse_mapping` (non-behavioural: no function yet).
  * server ids: [mapping] [target] [slack] 404 "no studio action named ..." (non-behavioural); 7 old ids green.
  => On the baseline, only ONE new test is red for a behavioural reason; for the others the behavioural red has to
     come from mutants (check 3). That is inherent to new actions (they cannot exist on the baseline), not a defect.

## (3) my OWN mutants — harness B9-verify/mut/mutate.py (exact single-occurrence replacement in the scratch copy
##     mut/tree, restored byte-for-byte from mut/src_pristine after each; parse-checked; results in mut/results.txt,
##     logs in mut/logs/<id>.txt). Control V00 (no mutation): rc 0 "28 passed".
- V01 KILLED (undo exact: a target's step records a 'before' taken after PRIOR moved = half undo) ->
  test_a_target_is_set_on_both_documents_and_a_refusal_is_kept_as_its_kind
- V02 SURVIVED — DEFECT D1 (undo exact / ONE step: `mapping` on CURRENT logs the document and the re-bound links as
  TWO steps). Green: new file 17/17; studio_api+schedule+restore_api+session_payload_schedule 144/144; server 173/173.
  NOT equivalent — proven by my probe probes/probe_rekey.py (my own MSPDI, Excel pair from lodestar_probe):
  Excel pair -> Compare link Design Review->Build on CURRENT -> my schedule dropped on CURRENT (unmapped: PRIOR is an
  Excel list, nothing reused) -> /api/mapping lane=Text1 include=Flag1: the link is RE-KEYED
  ('993903541e3082af','92124a688711a50b') -> ('20816d3e756fe798','1dc467838fb9cd13'), links compare UNEQUAL.
  REAL code: 1 log entry, ONE undo restores the exact prior content (doc AND links: identity) — correct.
  V02: log entries ['CURRENT schedule fields changed', 'CURRENT schedule fields changed']; one undo -> doc back: False,
  links back: True = a HALF undo (logs/probe_rekey_V02.txt). Why the tests miss it: in their scenario the remap only
  changes the links' labels/idents, which Link.__eq__ excludes (compare=False), so V02's second record is a no-op.
  The mapping test's docstring claims "Seen red ... under one that logs the document and the links as two steps":
  NOT true of this mutant, and the builder's campaign (build/B9/campaign, M01-M28) holds no such mutant.
  Product code correct; the gap is the test (a rule pinned only where a 2-step implementation is indistinguishable).
- V03 KILLED (mixed pair never SETS: a set writes the schedule doc it still holds) -> excel test (:882 "target"),
  restore test (:936: PRIOR restored + CURRENT re-dropped: the set must still be refused)
- V04 KILLED (mixed pair CLEARS: a clear empties CURRENT only) -> target test (:546), excel test (:886)
- V05 KILLED (swap: the state stays with the SLOT, not the document) -> swap test (:820)
- V06 KILLED (swap drops the state on a RESTORED pair only) -> swap test (:820)
- V07 KILLED (Compare load does not adopt) -> round trip ('unmapped','xlsx'), load-beside, target, restore, switches,
  AND server [slack] id (a switch on a stateless pair is a silent no-op: label None)
- V08 KILLED (adopt only beside a held document: the FIRST schedule of a pair holds no state) -> round trip
  ('unmapped','xlsx'), load-beside, switches
- V09 KILLED (B4's EXCEL carrier alone drops "show the change") -> round trip red at EXACTLY ('targeted','xlsx') with
  ('targeted','pptx') passing first => the test exercises JSON and the Excel carrier separately
- V10 KILLED (a target CLEAR applied but never logged) -> log test (:994 history[0]), target test, excel test
- V11 KILLED (mapping label carries the swimlane field's label) -> 12 tests by exact label
- V12 KILLED (a switch derives the target again: Refused on a restored pair) -> restore test (500 on /api/slack)
- V13 KILLED (reuse: a lane this file lacks still reuses the include flag) -> unit test (:903), second-schedule (:791)
- V14 KILLED (G39: setting a target resets both switches) -> target test (:520), switches test (:669)
- V15 KILLED (UID = any Unicode digit) -> target test (:536 '١٤')
- V16 KILLED (target written to PRIOR only, CURRENT not replaced) -> 8 new tests + server [target] id (the slot's
  generation did not move: plan.mpp's result committed) — B4's restore also refuses "two copies ... differ"
- V17 KILLED (mixed pair: switches not refused) -> excel test (:882 "slack")
- V18 KILLED (a no-op mapping still put in the slot) -> same-fields test (:501)
- TOTAL: 18 mutants, 17 KILLED (each by an AssertionError on behaviour or a 500 the rule forbids; no import/parse
  errors), 1 SURVIVED (V02) — proven NOT equivalent -> DEFECT D1. mut/tree verified pristine after the campaign.

## (4) my OWN probe through the real HTTP routes — PASS (probes/probe_http.py; logs/probe_http.txt)
- `cd B9-verify && PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$WT/src:$WT/tests python probes/probe_http.py $WT/tests`
  -> 28 PASS, "PROBE OK", rc 0. In-process real LodestarServer; every step over HTTP (multipart upload route,
  POST /api/<action>, GET /export/<fmt>/onepager-compare, POST /onepager-compare/restore/upload).
- Pair: tests/fixtures/test_projects/TP4_DataCenter_v2.xml (PRIOR) + _v3.xml (CURRENT) — NOT the builder's SSI pair;
  mapping lane std:Constraint Type, include std:Active, extras std:% Complete, bl:0:Finish, std:Remaining Duration.
- Checked: prior load holds a state (no target); CURRENT reuses PRIOR's mapping with all 3 extras (toast says so);
  target 26 -> both docs, each side's slack_days == driving_slack() computed in the probe from that side's own BYTES;
  identical state copies; absent UID 20 -> kind 'unknown' both sides, nothing valued; undo -> 26 again; switches
  show on / change on / off / on with the exact labels, values unchanged (paint only); swap x2 (identity exchanged
  and back); export pptx + xlsx; clear; undo -> the SAME objects; restore pptx and xlsx each -> documents == exported
  (but schedule/digest), and a re-export after the restore is MEMBER-FOR-MEMBER byte-identical to the export (pptx
  and xlsx) = the restored slide equals the one exported; after restore: target set refused naming both slots,
  mapping refused naming PRIOR, a switch works, a clear works; mixed pair (Excel list on CURRENT): set refused with
  the reason, clear accepted; no log label carries any of the 2 files' task names.
- TEETH (QC-1, red where the claim is false): same probe under my mutants (fresh copies mut/pr_<id>) —
  V08 -> FAIL "prior load: unmapped + no target"; V09 -> FAIL xlsx restored != exported, xlsx re-export differs
  (xl/worksheets/sheet8.xml), restored switch no-op; V05 -> FAIL swap identity x2.

## (5) tripwire + server — PASS
- `cd $WT && PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$WT/src python -u -m pytest tests/reports/test_record_2_2.py
  tests/lodestar/test_lodestar_schedule_actions.py tests/lodestar/test_lodestar_schedule.py
  tests/lodestar/test_lodestar_studio_api.py tests/reports/test_session_payload_schedule.py
  tests/reports/test_onepager_schedule_tables.py tests/lodestar/test_lodestar_restore_api.py -q -p no:cacheprovider`
  -> rc 0 "198 passed in 58.33s" (logs/gate1.txt; TRIPWIRE test_record_2_2 green; STATE_KEYS/OWNED/sixty-step log
  in test_lodestar_studio_api green). tests/reports/test_deck_fallback_schedule.py: does NOT exist (B5 not built).
- `... pytest tests/lodestar/test_lodestar_server.py -q -p no:cacheprovider -rs` -> rc 0 "173 passed in 41.85s",
  0 skipped (logs/gate2_server.txt).
- tests/lodestar/test_lodestar_pyz.py -> rc 1 "2 failed, 34 passed": ONLY test_committed_pyz_is_byte_identical_to_a_
  fresh_build and test_members_are_exactly_the_allowlist_and_each_is_its_source_verbatim (members not their source:
  ['schedule_forensics/web/lodestar_actions.py', 'schedule_forensics/web/lodestar_schedule.py']) = the expected
  lockstep reds until the lead's rebuild (logs/pyz.txt).

## (6) whole-tree static gate in the worktree — PASS (no cache written into the wt: 0 ignored files after)
- `ruff check --no-cache .` -> "All checks passed!" rc 0; `ruff format --check --no-cache .` -> "1567 files already
  formatted" rc 0 (logs/gate_ruff.txt).
- `python -m mypy --cache-dir B9-verify/mypy_cache src/` -> "Success: no issues found in 195 source files" rc 0.
- `bandit -q -r src` -> rc 0 (two nosec WARNINGs on web/system.py:186 — not failures) (logs/gate_bandit.txt).

## (7) archive members edited -> Python 3.10 from a SCRATCH build in a SCRATCH COPY — PASS
- copy: B9-verify/pyzcopy/{src,lodestar,tools/lodestar} from the wt. Builder invoked by the COPY's absolute path from
  B9-verify (cwd outside every tree): `python $V/pyzcopy/tools/lodestar/build_lodestar.py` -> "wrote
  lodestar/LODESTAR.pyz (1,580,542 bytes, 59 members)"; `--check` -> "is current" (logs/pyz_build.txt). Builder roots
  at parents[2] of its own file (ROOT/OUT) and reads only ROOT/src -> wrote only the copy.
- wt and MAIN-tree lodestar/LODESTAR.pyz sha256 1630ec6e53eef491 before AND after (logs/pyz_sha_*.txt).
- scratch archive: lodestar_actions.py and lodestar_schedule.py members == the wt files byte-for-byte; same 59 names
  as the committed archive; the committed one lacks reuse_mapping.
- `python3.10 -I -S -B probes/probe310.py pyzcopy/lodestar/LODESTAR.pyz $WT/tests/fixtures/test_projects` (Python
  3.10.20; actions imported FROM the pyz) -> TP4 v2/v3 through the archive's own HTTP server: load, mapping (CURRENT
  reuses), target 26 (Law-2: every item == the archive's driving_slack on the file bytes), both switches, swap x2,
  export pptx+xlsx, clear, undo (identity), restore pptx and xlsx (== live but schedule/digest), restored target
  refused, switch works, 12 undos to empty; census "modules loaded outside the std-lib and the archive: []";
  "PY310 B9-VERIFY PROBE OK" rc 0 (logs/py310.txt). (My first run flagged '__main__' = the probe itself — my census
  bug, fixed by excluding __main__; every functional assert had already passed.)
- TEETH: same probe on the wt's COMMITTED (pre-B9) archive -> rc 1 at the first behavioural assert (the PRIOR load
  holds no slack state) (logs/py310_teeth.txt).
- (added) V19 KILLED (a mapping refusal swallowed silently, no sentence) -> refuses test (:483)
- (added) V20 KILLED (Compare clear empties CURRENT only) -> clear pin (:845), refuses, load-beside, excel tests
- (added) V21 KILLED (a Compare mapping always remaps PRIOR: slot ignored) -> server
  test_a_result_whose_slot_changed_meanwhile_is_refused_never_committed[mapping] (:2149: CURRENT not replaced);
  [load] passed in the same run (control).
- FINAL TALLY: 21 mutants of my own, 20 KILLED by behavioural assertions, 1 SURVIVED (V02 -> DEFECT D1).
  Coverage: every one of the 17 new tests, the new unit test, and each of the 3 new server ids ([mapping] V21,
  [target] V16, [slack] V07) is red BY NAME under at least one of my behavioural mutants — this supplies the
  behavioural red the baseline cannot (check 2).

## extra adversarial probes (beyond the 7 checks)
- probes/probe_types.py — non-string JSON on /api/target (26), /api/slack (true), /api/mapping (a list), /api/target
  (null): each 400 "a request field is not a string", state AND log untouched (identity) -> task 1's claim re-verified.
- probes/probe_leftout.py — target 0 (TP4 project summary, left out: G51) through pptx and xlsx: both restore EQUAL;
  task 0's stored name 'TP4 - Data Center Fit-Out' in NO export member (UTF-8/UTF-16). Positive control
  (probe_leftout_control.py): drawn names 'Substantial completion', 'Integrated systems test' ARE found in both
  exports by the same grep -> the grep has teeth.

## UNVERIFIED (carried)
- G35 "a second slot's mapping reused by field id on MS Project's own XML": my survey of the repo's MSPDI files could
  not tell MS-Project-written from MPXJ-written ones (all carry the schemas.microsoft.com namespace; many SaveVersion
  14). Reuse is by key ext:<FieldID>; proven on MPXJ/TP files only. Not settled by me.
- B5's carrier census (tests/reports/test_deck_fallback_schedule.py) does not exist; my left-out grep stands in for
  what B9 writes only. Forms/markup/browser (stage C) not exercised.

## DEFECT
- D1 (test teeth; product code CORRECT): mutant V02 — `mapping` on CURRENT logged as TWO steps (the document, then
  the re-bound links) — SURVIVES the whole B9 gate (new file, studio_api, schedule, restore_api,
  session_payload_schedule, server: all green) yet is NOT equivalent: in a re-key scenario (a Compare link made on an
  Excel pair, a schedule dropped on CURRENT unmapped, then its fields chosen) it logs two entries and ONE undo leaves
  the new document with the old links (probes/probe_rekey.py; logs/probe_rekey_V02.txt). The real code logs one step
  and one undo restores both (same probe on the wt). Cause: the mapping test's links change only in label/ident,
  which Link.__eq__ ignores. Also its docstring's "Seen red ... under one that logs the document and the links as
  two steps" is not borne out (no such mutant in build/B9/campaign). FIX (B9-owned test file only): add the re-key
  scenario to test_a_mapping_change_redraws_from_the_schedule_and_is_undone_whole (or a new test): assert ONE new log
  entry and that one undo restores the document AND the links by identity; prove it red under V02.

## OBSERVATIONS (not defects)
- My first baseline run lacked 00_REFERENCE_INTAKE/ -> 7 old server ids red ("the .mpp never reached the
  converter"); a verifier's extract must carry the intake (test_lodestar_server.py reads _MPP from it in a thread).
- Open questions the builder lists (G23 state from the OTHER slot only; switches refused in a mixed pair; G34
  extras accepted; 10-digit UID cap; G51 picker is C's) are consistent with the contract text I read (D5's
  "section shown DISABLED ... save the clearing of a target") — rulings, not defects.

## VERDICT: PASS-WITH-ISSUES
Behaviour held every attack: checks 0-7 PASS (own HTTP probe on a different real pair, restored slide == exported
member-for-member in pptx AND xlsx; py3.10 from a scratch archive; whole-tree static gate; tripwire + server green;
only B9-owned files). ONE defect in the tests' teeth (D1, V02 survivor, proven non-equivalent, reproduced).
REBUILD NEEDED confirmed (only the 2 lockstep tests red, naming only lodestar_actions.py and lodestar_schedule.py).

## Worth remembering (for the main session to decide; learned in THIS verification, not from memory)
- LODESTAR's Link equality excludes labels/idents (compare=False): an undo/two-step mutant on a remap is invisible
  unless the remap RE-KEYS a link (Excel pair link -> schedule dropped unmapped -> fields chosen re-keys it via
  key_aliases).
- tests/lodestar/test_lodestar_server.py's slow-convert ids read 00_REFERENCE_INTAKE/mpp/Jacked Up Schedule 1.mpp;
  a baseline tree without the intake fails them for a non-behavioural reason.
