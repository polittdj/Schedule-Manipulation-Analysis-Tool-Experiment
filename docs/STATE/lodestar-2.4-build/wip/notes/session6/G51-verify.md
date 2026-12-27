# G51-verify — independent adversarial verification of sub-stage G51 (ruling 13), session 6, 2026-12-04

Verifier notes, written AS I GO. Worktree under test: /tmp/claude-0/s/860729141718/scratchpad/wt/G51 (detached bc5728d4).
Pristine: /tmp/claude-0/s/860729141718/scratchpad/wt/pristine (bc5728d4, clean: 0 status lines).
Scratch (mutants, probes): /tmp/claude-0/s/860729141718/scratchpad/build/G51-verify/
The worktree is NOT edited by me (read-only git only).

## Read (testimony, all of it)
- COMMON-S6.md, G51-brief.md, PLAN-COMMON.md (session5), CONTRACT.md rulings 12-14 (:88-98), G35 (:484-~520), G50, G51 (:660-680).
- builder's notes build/G51.md (testimony, not evidence).

## Check log
### Check 0 — import trap proven (outside pytest)
- `PYTHONPATH=<wt>/G51/src python -c "import schedule_forensics..."` -> /tmp/claude-0/s/860729141718/scratchpad/wt/G51/src/schedule_forensics/__init__.py (+ reports/schedule_read.py there)
- `PYTHONPATH=<wt>/pristine/src ...` -> .../wt/pristine/src/...; with NO PYTHONPATH -> /home/user/Schedule-Manipulation-Analysis-Tool-Experiment/src (the trap is real).
- pyproject [tool.pytest.ini_options] has NO `pythonpath`; tests/conftest.py inserts no src path -> PYTHONPATH governs.
- Main tree HEAD moved bc5728d4 -> c67e281f (CONTRACT.md only: rulings 12-14 recorded); the worktree is at bc5728d4 as briefed.

### Check 1 — only owned files changed  => PASS
- `git -C wt/G51 diff --name-status HEAD` : M src/.../reports/schedule_read.py ; M tests/lodestar/test_lodestar_schedule.py ; M tests/reports/test_schedule_read.py
- `git ls-files --others --exclude-standard` : tests/reports/test_schedule_task0.py (NEW). Ignored non-cache files: none. `.py` under docs/: none. Nothing staged.
- schedule_read.py hunks: LEFT_OUT_REASONS + its comment (vocabulary); Selection's docstring (describes left_out's name slot — the vocabulary's carrier; docstring only, borderline-in-scope); select() docstring + body. No other function touched.
- test_lodestar_schedule.py: only test_every_fixture_derives... (pin (29,2150)->(29,2141) + docstring). test_schedule_read.py: only test_a_task_left_out_for_two_reasons_is_named_under_both (LEFT_OUT_REASONS pin). test_onepager_schedule_model.py: unchanged.
- All four are in the brief's OWNED list; web/lodestar_schedule.py (B8's) untouched.

### Check 2 — red by name on pristine, green on G51 (import path proven INSIDE pytest by my plugin build/G51-verify/plug/g51v_where.py, which logs schedule_forensics/schedule_read/lodestar_schedule __file__ and exits on a mismatch; log runs/where.log)
Tests: tests/reports/test_schedule_task0.py (5) + test_schedule_read.py::test_a_task_left_out_for_two_reasons_is_named_under_both + test_lodestar_schedule.py::test_every_fixture_derives... + ::test_each_drawn_items_slack_is_the_engines_on_the_ssi_pair. All runs: cwd wt/G51, PYTHONDONTWRITEBYTECODE=1, -p no:cacheprovider.
- PRISTINE (`PYTHONPATH=wt/pristine/src:plug G51V_EXPECT=wt/pristine/src python -u -m pytest -p g51v_where ...`): rc 1 "6 failed, 2 passed" (runs/red_pristine.txt). WHERE = wt/pristine/src (proven). RED BY NAME with the expected cause:
  task0::test_a_flagged_project_summary_is_left_out_under_a_kind_of_its_own ([0,1,2,3] drawn); ::test_the_project_summary_is_known_by_its_unique_id_never_by_its_name ((0,'Whole project row') drawn);
  ::test_a_project_summary_left_out_for_other_reasons_too_is_listed_under_each_by_number ((0,<TITLE>,'lane')); ::test_the_document_derived_from_it_carries_no_title (items ['0','1','2','3']);
  test_schedule_read::test_a_task_left_out_for_two_reasons_is_named_under_both (5 kinds); test_lodestar_schedule::test_every_fixture_derives... ((29,2150) != (29,2141)).
  Green on pristine (expected): task0::test_an_unflagged_project_summary_is_neither_drawn_nor_listed (unchanged claim); test_each_drawn_items_slack_is_the_engines_on_the_ssi_pair (no pin moved).
- G51 AS DELIVERED (`PYTHONPATH=wt/G51/src:plug G51V_EXPECT=wt/G51/src`): rc 1 "3 failed, 5 passed" (runs/green_g51_asdelivered.txt). WHERE = wt/G51/src (proven).
  RED, all by `ValueError: A flagged task is left out for one of the reasons lane, undated, inactive, nameless or reversed.` at web/lodestar_schedule.py:192 (schedule_sentences):
  task0::test_the_document_derived_from_it_carries_no_title; test_lodestar_schedule::test_every_fixture_derives...; test_lodestar_schedule::test_each_drawn_items_slack_is_the_engines_on_the_ssi_pair
  NOTE the SSI test is GREEN on pristine and RED on G51 as delivered: a REGRESSION G51 introduces on its own (boundary words missing — disclosed by the builder; B8's file).
- G51 + the builder's 2-line boundary patch, in MY scratch copy build/G51-verify/words/src (cp -a of wt/G51/src, `patch -p1 < build/G51/boundary_words.patch`; `diff -r` shows ONLY the 2 lines; schedule_read.py sha256 bead81d3... identical to wt/G51): rc 0 "8 passed" (runs/green_words.txt). WHERE = words/src (proven).
=> Check 2: PASS for select()'s side (every new test red by name on pristine, green on G51); FAIL-AS-DELIVERED for the derivation (3 red without the boundary patch, incl. 1 regression).

### Check 4 — my OWN mutants (build/G51-verify/mut/make_mutants.py; each ONE exact-match edit, asserted to occur once, to a scratch COPY of words/src = wt/G51/src + boundary patch; `diff` of each copy shows only its edit)
Command per mutant (one pytest at a time; WHERE proven = mut/<id>/src every run, mut/where_mut.log):
`cd wt/G51 && PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=mut/<id>/src:plug G51V_EXPECT=mut/<id>/src python -u -m pytest -p g51v_where -p no:cacheprovider -q -rf --tb=no tests/reports/test_schedule_task0.py tests/reports/test_schedule_read.py tests/lodestar/test_lodestar_schedule.py`
- M0 control (words/src, unmutated): rc 0 "298 passed" (mut/run_M0_control.txt).
- V2_first_task (`project = task is schedule.tasks[0]`): KILLED rc 1 "19 failed" — test_schedule_read::test_a_task_or_status_date_this_reader_does_not_read_is_said_never_passed_over, ::test_a_flag_is_stored_true_as_the_product_reads_a_custom_flag, ::test_an_inactive_flagged_task_is_left_out_for_that_alone, ::test_select_leaves_out_a_nameless_task_and_one_that_finishes_before_it_starts, ::test_a_task_left_out_for_two_reasons_is_named_under_both, test_lodestar_schedule::test_every_fixture_derives... (+13). NOTE: no test of test_schedule_task0.py kills it (its task 0 is always first).
- V3_outline0_summary (`project = task.summary and task.outline_level == 0`): KILLED rc 1 "3 failed" — test_schedule_task0::test_a_flagged_project_summary_is_left_out_under_a_kind_of_its_own, ::test_the_document_derived_from_it_carries_no_title, test_lodestar_schedule::test_a_one_day_task_keeps_its_shape_and_a_marked_milestone_its_own.
- V4_withhold_if_title (uid rule kept; name withheld only when == schedule.title): KILLED rc 1 "1 failed" — test_schedule_task0::test_the_project_summary_is_known_by_its_unique_id_never_by_its_name.
- V5_drawn_and_listed (`if not reasons or reasons == ["project"]: chosen.append`): KILLED rc 1 "4 failed" — task0::test_a_flagged_project_summary_is_left_out_under_a_kind_of_its_own, ::test_the_project_summary_is_known_by_its_unique_id_never_by_its_name, ::test_the_document_derived_from_it_carries_no_title, test_lodestar_schedule::test_every_fixture_derives....
- V7_withhold_only_project_entry (name kept under the other reasons, "" only under "project"): KILLED rc 1 "1 failed" — task0::test_a_project_summary_left_out_for_other_reasons_too_is_listed_under_each_by_number.
- V1_row_id (`project = task.id == 0`, the ROW ID instead of the Unique ID): SURVIVED rc 0 "298 passed".
- V6_only_named_t0 (`project = task.uid == 0 and bool(value(task, "std:Name"))`): SURVIVED rc 0 "298 passed".
Survivors are NOT equivalent — reproduced with mut/survivors.py (hand-built XML; run per src):
- File A (Unique ID 0 on row ID 1, Unique ID 9 on row ID 0): G51 -> drawn [(9,'Row zero task')], left_out ((0,'','project'),); V1 -> drawn [(0,'PROBE-TITLE-7f3e')] (THE TITLE DRAWN), left_out ((9,'','project'),).
- File B (flagged task 0 storing no name): G51 -> ((0,'','nameless'),(0,'','project')); V6 -> ((0,'','nameless'),) (no kind of its own; nothing leaks).
=> The implementation is right on both files; the TESTS cannot tell the Unique-ID rule from a row-ID rule (every test's task 0 carries <ID>0</ID>, every other task no ID 0), nor pin "project" for a nameless task 0. Test-coverage gaps (nit), not code defects. 5 of 7 killed by name; >=3 required: MET.

### Check 3 — MY OWN population probe (written from scratch; not the builder's): build/G51-verify/pop/
- enum_mspdi.py: EVERY tracked file of the tree (`git ls-files`: 2,504), any extension, bytes sniffed raw / gunzipped / zip members for an XML whose first start tag is <Project>: 64 candidates (52 raw, 11 gzip, 1 zip member). The reader (`read_mspdi`) reads 43 and refuses 21 — all 21 are .py/.md sources quoting XML (and one .py inside the evidence zip), none an MSPDI. => "29 fixtures + 14 intake = 43" HOLDS by an independent sweep.
- probe.py, one process per tree (PYTHONPATH asserted = the tree's src): every include select() accepts (kind flag|bool) x every lane-like text field (custom text/outline code + std:Name/WBS/Outline Number) = 3,766 (file, lane, include) combos. "Flagged" oracle = MY raw-XML reading of task 0 (ElementTree, not the reader), cross-checked against pristine select() (drawn or listed): 0 disagreements.
  Commands: `PYTHONPATH=<tree>/src python -P probe.py <tree>/src wt/G51 enum.json pop_<tree>.json doc` for pristine, wt/G51 (as delivered), words (G51 + boundary patch); `python -I compare.py .` (compare.py output above in pop/).
- RESULTS (compare.py): files read 43; task 0 present 42 (NEGFLOAT none), a summary 42/42, row ID 0 in 41 (commercial_construction: no <ID>); name == Title 25 (19 fixtures + 6 intake); no OTHER task named (or containing) the Title in any file.
  task 0 flagged in 1,058 combos (41 files); DRAWN before 262 combos (41 files) -> AFTER 0 combos (0 files).
  "project" listed in exactly the 1,058 flagged combos, reasons == pristine's + ["project"] in 1,058/1,058 (262 drawn before -> "project" alone; 796 left out before -> old reasons kept + "project"). Unflagged task 0 listed: 0.
  Task-0 entries' name after: "" in every entry (0 violations); Title in repr(Selection): 962 combos before -> 0 after.
  EVERY OTHER TASK identical: sha256 of (drawn uids+lanes, left_out entries, ready) for uid != 0 equal in 3,766/3,766; whole left_out (task 0 names masked, "project" removed) equal in 3,766/3,766 (order kept).
  B2's own mapping (b2map.py: std:Active, lane first Text/WBS/Name): task 0 drawn in 12 files -> 0; items fixtures 2,150 -> 2,141, intake 514 -> 511.
- DERIVED DOCUMENT (lodestar_schedule.document, source "upload.xml" so the file name cannot confound) for every combo where task 0 is flagged by MY oracle (1,058):
  * G51 AS DELIVERED: document() RAISES `ValueError: A flagged task is left out for one of the reasons lane, undated, inactive, nameless or reversed.` in 1,058/1,058 — NO document can be derived for any schedule whose task 0 is flagged (41 of 43 files: std:Active flags task 0 in 41 files and document() raises in all 41; std:Summary 41, std:Critical 24; no custom Flag field flags task 0).
  * G51 + boundary patch (words): Title in repr/str/every field but `schedule` (repr=False, held for the page) of 0/1,058 documents; pristine: 230/1,058 (the check can fail: every drawn combo whose task 0 is named the Title). Task 0 in items/rows: 0. doc.left_out task-0 pairs == [(0, r) for r in reasons] in all. Other tasks' items, rows and left-out pairs identical to pristine (sha256) in 1,058/1,058; item count = pristine - 1 exactly where task 0 was drawn, unchanged elsewhere.
  * My check "Unique ID 0 named in doc.problems" flagged 12 combos (LTF files, hundreds left out): the sentence spells out 10 Unique IDs then "and N more" (B2's _NAMED cap) — an over-strict check of mine, NOT a defect.
- The builder's fallen premise F1 CONFIRMED: the brief's "left out with the new kind exactly where it was drawn before" is false; "project" appears wherever task 0 is FLAGGED (796 combos were already left out for lane).
=> Check 3: PASS at the selection level; at the document level PASS only with the boundary patch, FAIL as delivered (document() raises for every flagged task 0).

### Check 5 — the identification predicate is the reader's existing one, not a name rule  => PASS
- select(): `project = task.uid == 0` (wt/G51 schedule_read.py:1643); the name is used only to WITHHOLD (`name = "" if project else value(task, "std:Name")`), never to identify; no `title` in select()'s code (grep: only its docstring).
- The reader's own rule: `_read_task` `summary=flag("Summary", False) or uid == 0` (:1187) and `_refuse_unread_blank_row` `... or _int(element, "UID", where) == 0` (:945); the product importer `is_summary=_bool(task_el,"Summary",default=False) or uid == 0` (importers/mspdi.py:809, comment :910 "a UID-0 project-summary row"). No other project-summary predicate exists in the reader (grep).
- Mutant V8 (`project = bool(schedule.title) and value(task,"std:Name") == schedule.title`, a name rule): KILLED rc 1 "1 failed" — test_schedule_task0::test_the_project_summary_is_known_by_its_unique_id_never_by_its_name (mut/run_V8_name_is_title.txt). Also V3 (outline-level summary) and V2 (first task) killed (check 4).
- Population: uid 0 is a summary in 42/42 files carrying it; the predicate changed nothing for any uid != 0 task in 3,766 combos.
- Caveat (check 4): V1 (`task.id == 0`, row ID) survives every test — the code uses the Unique ID, but no test distinguishes the two.

### Check 6 — tripwire + test_lodestar_schedule.py (and the brief's gate files)
- G51 AS DELIVERED, one pytest: `PYTHONPATH=wt/G51/src:plug ... pytest tests/reports/test_schedule_task0.py tests/reports/test_schedule_read.py tests/reports/test_onepager_schedule_model.py tests/lodestar/test_lodestar_schedule.py tests/reports/test_record_2_2.py tests/reports/test_schedule_slack.py` -> rc 1 "3 failed, 450 passed" (runs/gate_g51_asdelivered.txt), WHERE wt/G51/src:
  FAILED test_schedule_task0::test_the_document_derived_from_it_carries_no_title; test_lodestar_schedule::test_every_fixture_derives...; test_lodestar_schedule::test_each_drawn_items_slack_is_the_engines_on_the_ssi_pair (all the boundary ValueError).
- G51 + boundary patch (words/src): same files rc 0 "453 passed" (runs/gate_words.txt).
- TRIPWIRE tests/reports/test_record_2_2.py alone: G51 "22 passed", pristine "22 passed" — GREEN both ways; no Excel list's world moved.
=> Check 6: tripwire PASS; tests/lodestar/test_lodestar_schedule.py FAIL AS DELIVERED (2 red), PASS with the patch.
- Lockstep (expected): tests/lodestar/test_lodestar_pyz.py on wt/G51 rc 1 "2 failed, 34 passed" (runs/pyz_g51.txt): test_committed_pyz_is_byte_identical_to_a_fresh_build, test_members_are_exactly_the_allowlist_and_each_is_its_source_verbatim — each naming ONLY schedule_forensics/reports/schedule_read.py. REBUILD NEEDED confirmed (schedule_read.py is build_lodestar.MODULES:56; lodestar_schedule.py :69 will need it too once B8 adds the words).
- `git -C wt/G51 status --short` after all runs: unchanged (the same 4 entries) — my runs wrote nothing tracked (PYTHONDONTWRITEBYTECODE=1, -p no:cacheprovider).

### Check 7 — whole-tree gate in wt/G51 (caches redirected outside the worktree)  => PASS
- `ruff check . --no-cache` rc 0 "All checks passed!" (ruff 0.16.9); `ruff format --check . --no-cache` rc 0 "1562 files already formatted".
- `PYTHONPATH=wt/G51/src python -m mypy src/ --cache-dir G51-verify/mypycache` rc 0 "Success: no issues found in 194 source files".
- `bandit -q -r src` rc 0 (0 issues printed).
- worktree status after: unchanged.

### Check 8 — select() under Python 3.10 (my own probe: build/G51-verify/py310/arch.py + probe310.py)  => PASS (select); document() raises on 3.10 too as delivered
- arch.py copies EXACTLY build_lodestar.MODULES' 36 members (parsed from the tree's tools/lodestar/build_lodestar.py with ast) into a scratch dir = the archive's view; probe310.py runs under `/root/.local/share/uv/python/cpython-3.10-linux-x86_64-gnu/bin/python3.10 -I -S -B` (isolated, no site-packages, no bytecode) with only that dir on sys.path.
- arch_g51 (wt/G51/src): rc 0 "PY310 VERIFY OK" — Python 3.10.20; EVM1 (B2 mapping) drawn 14, task 0 [(0,'','project')]; TP5 drawn 120, [(0,'','project')]; ssi_uid152 Large_Test_File.gz (WBS/Active) drawn 2125, [(0,'','project')]; Title absent from repr(Selection) in all three; non-std modules loaded: []. document() on EVM1 RAISES ValueError (boundary) on 3.10 as well.
- arch_words (G51 + patch): same OK; document() derives 14 items, Title not in repr, problems ('1 flagged task left out: Unique ID 0 (the project summary task).',).
- arch_pristine: rc 1 AssertionError LEFT_OUT_REASONS has no "project" — the probe can fail.

### Extra A — the 29 tracked NATIVE .mpp, converted in MY scratch by the vendored MPXJ (`java -cp "tools/mpxj/classes:tools/mpxj/lib/*" MpxjToMspdi <mpp> G51-verify/mpp/<name>.xml`, all rc 0, 1-5 s each; worktree untouched)
- Same probe + compare.py (G51-verify/mpp/): 29 read, 5,550 combos; task 0 present 29/29 and NAMED THE TITLE 29/29; flagged 1,212 combos; drawn before 282 -> after 0; "project" in exactly the 1,212 flagged (reasons = pristine + project); other tasks identical 5,550/5,550; Title in repr(Selection) 1,212 -> 0.
- document(): G51 as delivered RAISES in 1,212/1,212; with the patch Title in 0/1,212 docs (pristine 282). (Only my over-strict "Unique ID 0 in the sentence" check fired, 21x, the 10-ID cap again.)
- So on the native-.mpp path (MPXJ) the premise "task 0 carries the Title" holds in 29/29, and G51's select() closes it. (MS Project's OWN XML: still UNVERIFIED — MPXJ is not MS Project.)

### Extra B — a Compare document whose driving-slack TARGET is task 0 (extra/target0.py; EVM1, Project2; B2 mapping; pair SlackInfo(0, True, True, "", 0, "", ()))
- pristine: slack.target_name = 'Project Schedule' / 'Commercial Construction' (THE TITLE, task 0 drawn) -> Title in doc True.
- G51 as delivered: document() RAISES (boundary). G51 + patch: target_name '' (task 0 never a drawn row, G49's rule), Title in doc False. G51 closes this path too.

### Extra C — teeth of the unflagged test: mutant V9 (task 0 listed "project" BEFORE its flag is read): KILLED rc 1 "5 failed" — test_schedule_task0::test_an_unflagged_project_summary_is_neither_drawn_nor_listed, ::test_a_project_summary_left_out_for_other_reasons_too_is_listed_under_each_by_number, test_schedule_read::test_select_takes_the_flagged_tasks_and_names_every_one_it_leaves_out, ::test_nothing_is_selected_until_the_mapping_names_two_fields_of_this_file, test_lodestar_schedule::test_no_left_out_name_and_no_property_of_the_file_enters_the_document.

### Extra D — my own EXPORT smoke on REAL fixtures (extra/exports_smoke.py; the product's export doors act.onepager_pptx / onepager_pdf / render_xlsx(onepager_workbook); every zip member and inflated PDF stream grepped for the Title UTF-8/UTF-16LE/BE, control = a drawn task's name)
- G51 + patch: Project2 ('Commercial Construction'), TP5 ('SYNTH - Large IPMR Look-alike'), Hard_File ('Customer Service Ramp Up'): Title hits 0 in pptx / pdf / xlsx; control 2 / 2 / 2.
- pristine: Title hits 2 / 2 / 2 in each (task 0 drawn by the Title) — the grep can fail. No exporter reads doc.schedule (grep of pptx/pdf/xlsx/session_payload/onepager_actions/onepager).

### Extra E — the page helper (B8's left_out_named) after G51 (extra/page_names.py, words, Project2 WBS/Active)
- doc.left_out task-0 pair (0, 'project'); left_out_named -> (0, 'Commercial Construction', 'project') = THE TITLE on the (local) page. So under reading R1 (G35's page rule) the page names task 0 by the Title; under R2 (the reason only) B8/B11 must blank it. Nothing more leaves the machine under either (exports verified above). UNVERIFIED which the operator meant — not a select() defect.

## VERDICT: PASS-WITH-ISSUES
select() side REFUTATION FAILED (it holds): new kind "project" (appended last), predicate `task.uid == 0` (the reader's / importer's own), task 0 drawn 0 times after across 43 MSPDIs (3,766 combos) + 29 MPXJ-converted .mpp (5,550 combos), every other task identical, Title out of the Selection, documents and exports (with the boundary words), py3.10 OK, whole-tree ruff/format/mypy/bandit green, tripwire green, only owned files.
ISSUES (each reproduced):
1. IMPORTANT (as delivered): document() raises ValueError for EVERY schedule whose task 0 is flagged (1,058/1,058 + 1,212/1,212 combos; 41/43 MSPDIs under std:Active) — 3 gate tests red incl. a REGRESSION (test_each_drawn_items_slack_is_the_engines_on_the_ssi_pair green on pristine). G51 cannot land without B8's 2-line words patch (build/G51/boundary_words.patch; verified: with it 453 passed). Disclosed by the builder; the brief told it to stop at that boundary.
2. NIT (test gap): mutant V1 `task.id == 0` (row ID) survives all 298 tests of the 3 files; non-equivalent (mut/survivors.py file A: draws task 0 by the Title).
3. NIT (test gap): mutant V6 (project only for a NAMED task 0) survives; non-equivalent (file B: no "project" for a nameless task 0; nothing leaks).
4. NIT (doc): Selection's docstring says task 0's name "is the schedule's Title" — false in 17 of the 42 MSPDIs carrying task 0 (TP1-TP4 x2, commercial_construction); select()'s own docstring says "often" (right).
5. EXPECTED: REBUILD NEEDED (test_lodestar_pyz 2 red, naming only schedule_read.py; lodestar_schedule.py too once B8's words land).
UNVERIFIED: "named on the page only" R1 vs R2 (page-only difference); MS Project's own XML naming task 0; whole suite; the browser page.
