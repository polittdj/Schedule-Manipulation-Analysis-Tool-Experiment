# B6fix — close the 3 test gaps the B6 verifier found (MV-G, MV-H, MV-I). Session 6, 2026-12-04.

Notes written AS I GO. Worktree: /tmp/claude-0/s/860729141718/scratchpad/wt/B6fix (detached 2e995b52 = bc5728d4 +
c67e281f rulings 12-14 + cdd083cc B6 + a281479a B8 + 2e995b52 G51). I may edit ONLY
tests/reports/test_onepager_schedule_tables.py. No git write. Scratch: build/B6fix/ (mut/, logs/, probes/).

## State at start
- HEAD 2e995b528ceadf52a596bef747ac7fa6bc755d45; `git status --porcelain --ignored`: clean.
- import path: PYTHONPATH=wt/B6fix/src -> wt/B6fix/src/schedule_forensics/__init__.py (proven).
- test file: 855 lines, sha256 81236e0fcece3caf (== the verifier's measured B6 file: unchanged by B8/G51).

## Read
- COMMON-S6.md, B6-verify.md (MV-G/H/I survivors), brief B6.md.

## Product sites re-read on MY worktree (B8/G51 landed after the verifier's copies) — every anchor exactly once
- Timeline tableset onepager.py:3840 `held.get(key) or None for key, _label in doc.extra_fields)` (rows), :3863
  `*(label for _key, label in doc.extra_fields),` (headers).
- Compare tableset onepager_compare.py:2439-2440 `for key, _label in doc.extra_fields` / `was.get(key) or None,
  now.get(key) or None` (rows), :2539 `*extras_headers(doc.extra_fields),` (headers).
- Drawers lodestar_studio.py:902 `fields = view.extra_fields` (Timeline, header+cells), :939 `_extras` `or "—"`;
  :979 `fields = cdoc.extra_fields` (Compare), :991 `_td(was.get(key) or "—") + _td(now.get(key) or "—")`.
- WHY MV-H/MV-I are observable at all: schedule_read.display() returns "" for a task that stores nothing, so a
  missing value is HELD as (key, "") — `held.get(key)` is "" (not None) without the `or`. xlsx._row_xml: None ->
  no <c>; "" -> `<c ... t="inlineStr"><is><t></t></is></c>`.
- Export actions onepager_workbook / compare_workbook keep the tableset's items table FIRST (sheet1).

## QC-3 plan premises — probe probes/premise_probe.py (test module's OWN helpers, Text3 renamed "Stage" in-memory,
## task 5 stripped of both fields, task 6 of Stage), run on the tree -> logs/premise_tree.json, rc 0
- P1 labels "Phase (Text2)" / "Stage (Text3)" (label = f"{alias} ({raw})", schedule_read:798) HOLDS.
- P2 c.extra_fields == ((STAGE,..),(PHASE,..)) — the document keeps the SELECTION order; p's (PHASE, STAGE) HOLDS.
- P3 a missing value held as "" (5: both, 6: Stage) HOLDS.
- P4 surfaces on the tree: Timeline head tail (Stage, Phase), 5 -> (None, None) no <c>, 6 -> (None, "P6");
  Compare tail (Prior Stage, Current Stage, Prior Phase, Current Phase), 5 -> None x4 (no <c>), 6 -> (None, None,
  P6p, P6); drawers the same with "—". HOLDS.
- PREMISE DIFFERENTIAL on the 3 composite mutant copies (mut/run_b6fix_mutants.py --apply-only: 13 copies of MY
  worktree's src, every anchor found exactly once; probe on each -> logs/premise_MV-*.json):
  MV-G: every surface reorders headers AND cells to (Phase, Stage) — tasks 1-4 and 6 differ (5 is all-missing).
  MV-H: only the tablesets: 5 -> ('','') / ('',)*4 and sheet `<is><t></t></is>` where the tree has NO <c>; 6's Stage too.
  MV-I: only the drawers: 5 -> '' where the tree shows "—"; 6's Stage too.
  => the fixture SEPARATES the three: a test reading tasks 1-4 by position kills MV-G alone; tests locating columns
  by HEADER and reading 5/6 kill MV-H (sheets) / MV-I (drawers) alone.

## Plan (survived the probes above)
- helpers (default-preserving, PROVE byte-identity): `_defs()` builds `_DEFS` (same bytes); `APART` = Text3 as
  "Stage"; `_mspdi(..., defs=_DEFS)`; `_task(..., stores=(TEXT2, TEXT3))`.
- `_extras_pair()`: APART pair, target 4, prior (PHASE, STAGE) tagged p, current (STAGE, PHASE); 1-4 both; 5 none;
  6 Phase only.
- NEW test A (MV-G) test_the_extras_keep_the_current_slots_selection_order_not_the_key_order: header tails + 1-4 by
  position, 4 surfaces. NEW test B (MV-H) test_a_field_a_task_stores_no_value_for_is_an_empty_excel_cell: sheet1 of
  Timeline/Compare tableset + both export workbooks, by header; then the table cells. NEW test C (MV-I)
  test_a_field_a_task_stores_no_value_for_is_an_em_dash_in_the_drawers.

## Helpers proven default-preserving (probes/helpers_identity.py): old vs new module side by side
- `IDENTICAL over 13925 calls` (_DEFS; _task over the file's whole keyword grid x 3 uids; _chain_tasks/_chain;
  _mspdi EIGHT/TEN/default) — and the new knobs DO move the bytes (stores=(), defs=APART), so it could see one.

## !! FINDING (pre-existing, NOT mine): the file is RED on the tree at HEAD 2e995b52 — G51 made two SSI pins stale
- First green run of my edited file: "2 failed, 13 passed" — test_on_the_ssi_pair_each_slack_cell_is_the_replicas_
  and_each_change_its_difference `(2125, 783, 731) == (2126, 783, 731)` and test_the_comparison_as_plain_data_dumps_
  whole_with_each_slack_a_float `2125 == 2126`. Neither touches my helpers (_ssi() reads the committed .gz files).
- BISECT with the ORIGINAL committed file (sha 81236e0f, `git archive HEAD` into build/B6fix/origtree, read-only) and
  `git archive <c> src` (build/B6fix/srcs/<c>), whereami proving each import:
  cdd083cc (B6): "12 passed in 12.89s"; a281479a (B6+B8): "12 passed in 12.93s"; 2e995b52 (+G51): "2 failed, 10 passed
  in 4.86s" (assert 2125 == 2126). logs/orig_on_*.txt. => G51's carry-in (ruling 13: task 0 left out) moved it;
  G51.md:149 itself records "ssi_uid152 ... drawn 2125, task 0 [(0,'','project')]". The lead pushed 2e995b52 with it.
- WHAT G51 MOVED on the SSI pair (probes/ssi_rows.py at a281479a vs 2e995b52, logs/ssi_rows_*.json): the Excel
  tableset 2126 -> 2125 rows, gone ['0'] ("USA OTB Master IMS", the project summary), new [], the 2125 common rows
  IDENTICAL; compare_json rows differ only in prior_row/current_row, every one shifted by exactly -1 (task 0 was the
  first drawn item; compare_json has no product caller). valued 783 / changed 731 unchanged.
- PIN FIX (my file): 2126 -> 2125 in both tests + task 0 asserted absent (tableset keys; compare_json uids) + the Law-2
  test's docstring "(every task drawn ...)" made true. probes/task0_teeth.py: the membership checks are TRUE at
  a281479a (task 0 drawn) and FALSE at HEAD; uid is a str -> not vacuous.

## Edited file on the tree (GREEN)
`cd wt/B6fix && PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=wt/B6fix/src:B6fix/plugins python -u -m pytest -p whereami
tests/reports/test_onepager_schedule_tables.py -q -p no:cacheprovider -s` -> rc 0, whereami = wt/B6fix/src,
"15 passed in 12.28s" (logs/green2.txt). ruff check / format --check on the file: clean.

## Mutants (mut/run_b6fix_mutants.py: fresh copy of wt/B6fix/src each, anchors exactly once, ONE pytest each over the
## whole file, whereami = the copy; logs/mut_<id>.txt)
- MV-G (6 sites sorted by key): KILLED "1 failed, 14 passed in 13.01s" — test_the_extras_keep_the_current_slots_
  selection_order_not_the_key_order :879 AssertionError ('Unique ID',…'Stage (Text3)') == ('Unique ID',…'Phase (Text2)')
- MV-H (or None dropped, both tablesets): KILLED "1 failed, 14 passed in 13.40s" — test_a_field_a_task_stores_no_value_
  for_is_an_empty_excel_cell :922 "AssertionError: the Timeline tableset"
- MV-I (or "—" -> .get(key,"—"), both drawers): KILLED "1 failed, 14 passed in 12.83s" — test_a_field_a_task_stores_no_
  value_for_is_an_em_dash_in_the_drawers :939
- Single-site mutants (each surface's pin has teeth ALONE; logs/mut_MV-*.txt), every one KILLED, whereami = its copy:
  MV-G1_tl_rows "2 failed, 13 passed" (order test :881 Timeline cells; + empty-cell test, header/cell mismatch);
  MV-G2_tl_head "2 failed" (:879 Timeline headers); MV-G3_cmp_rows "2 failed" (:890 Compare cells); MV-G4_cmp_head
  "2 failed" (:888 Compare headers); MV-G5_drawer_tl "1 failed, 14 passed" (:883); MV-G6_drawer_cmp "1 failed" (:892);
  MV-H1_tl "1 failed" (:922 "the Timeline tableset"); MV-H2_cmp "1 failed" (:922 "the Compare tableset");
  MV-I1_drawer_tl "1 failed" (:939); MV-I2_drawer_cmp "1 failed" (:944). :922 is the SHEET assertion (_sheet_cells).
- More red witnesses (edited file): on a281479a src (task 0 still drawn) "2 failed, 13 passed" — exactly the two 2125
  pins (:459 (2126,783,731)==(2125,783,731), :489 2126==2125); on c67e281f src (== bc5728d4 src, pre-B6) "15 failed"
  — my 3 at :879 AssertionError (no extras header), :337 ValueError in _sheet_cells (no "Stage (Text3)" column),
  :939 KeyError 'Stage (Text3)'. logs/edited_on_*.txt.
- _sheet_cells regex checked on synthetic XML (self-closing <c/> -> "" = a cell present; absent -> no key; AA3 parsed;
  escaped "</c>" inside text kept) and the test module's OWN _column: A Z AA AB AZ BA ZZ AAA.

## GATE (worktree, PYTHONPATH=wt/B6fix/src, whereami proven each run)
- test file: rc 0 "15 passed in 11.53s" (logs/green_final.txt)
- tripwire tests/reports/test_record_2_2.py: rc 0 "22 passed in 2.91s" (logs/tripwire.txt)
- `ruff check .` (0.16.9, whole tree): rc 0 "All checks passed!"; `ruff format --check .`: rc 0 "1565 files already formatted"
- no src change -> mypy/bandit not owed; NO archive member touched -> NO rebuild.
- final state: `git status --porcelain --ignored` = ` M tests/reports/test_onepager_schedule_tables.py` + `!! .ruff_cache/`;
  "1 file changed, 197 insertions(+), 25 deletions(-)"; file sha256 964f26095b633371; HEAD 2e995b52; no .py under docs.

## Grep (read-only) for other 2126 pins G51 might have staled: none of a DRAWN count — the rest are the file's READ
## count (test_lodestar_server.py:2200/2204, B8-verify's open ruling question), luminance 0.2126, prose. NOT RUN.

## Fallen premise / for the lead
- "the file passes on the tree" was FALSE at the pushed HEAD 2e995b52: G51's carry-in left task 0 out of the SSI pair
  and B6's two SSI count pins (2126) went red; the carry check ran G51's files, not B6's. Fixed here, proven (bisect,
  row diff, red at a281479a). LESSON candidate (LESSONS Part VIII): a stage carried in AFTER another must re-run the
  earlier stage's test files on the combined tree — a later ruling can shrink a population an earlier pin counts.
- Memory: nothing read from memory bears on this task (index notes are about context walls / handoffs).
