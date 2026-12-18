# B4fix notes — closing B4-verify's gaps (session 6, wave 3)

## State (update as I go)
- worktree: /tmp/claude-0/s/860729141718/scratchpad/wt/B4fix, detached at f0f630b8 (expected)
- scratch: /tmp/claude-0/s/860729141718/scratchpad/build/B4fix/ (mut/<id>/src, logs/, probes/)
- may edit ONLY: reports/session_payload.py, tests/reports/test_session_payload_schedule.py,
  tests/reports/test_session_payload_uid.py, tests/lodestar/test_lodestar_restore_api.py, (task 8 only) reports/xlsx.py
- B9 is beside me in wt/B9 (web/lodestar_*.py, onepager_actions.py, server.py): touch none.
- read so far: COMMON-S6, S6-lead, B4.md, B4-verify.md, brief B4.md
- import proof: `cd wt/B4fix && PYTHONPATH=wt/B4fix/src python -c "import schedule_forensics as s; print(s.__file__)"`
  -> /tmp/claude-0/s/860729141718/scratchpad/wt/B4fix/src/schedule_forensics/__init__.py
- HEAD f0f630b8, git status empty at start. BEFORE-copy (pristine src+tests) made FIRST: build/B4fix/before/{src,tests}
- archive members (tools/lodestar/build_lodestar.py MODULES): session_payload.py AND xlsx.py -> REBUILD NEEDED if touched.
- premise (task 7) read: lodestar_schedule.document() sets percent=task.percent (schedule_read Task.percent: float,
  0.0 when the file has no <PercentComplete>, clamped 0..100) and shape "milestone"/"task" -> never None / "".
- premise (task 8) read: xlsx_read reads <is><t> text through expat as is (no _x000D_ decoding, no strip on inline).
- BASELINE gate (untouched wt): the 4 files + tripwire, one process: rc 0 "152 passed in 8.54s" (logs/base_gate.txt)
- mutant tooling: build/B4fix/mut/{mutants.py (verifier's 15 re-created; all anchors found exactly once in this
  tree), mine.py (B4fix's own), make.py (fresh copy of wt src per mutant)}; probes in build/B4fix/probes/.
## QC-3 premises, EXECUTED on the pristine worktree and the verifier's mutants re-created here
- T1 (p1_g49.py): _pair targets 6 / 12 (UNFLAGGED: neither drawn nor left out) and 99 (absent; refusal "unknown"):
  writer writes name '' both sides. Tampered "Tampered Name" in both copies: wt REFUSES at JSON door ("the record's
  current driving-slack state names a target the slide does not draw") and Excel door (prior's sentence: settings
  are read in LIST_SHEETS order); V04 ACCEPTS all six. HELD.
- T2 (p2_title_grep.py): TP1 Timeline (27 drawn, task 0 left out lane+project) and TP4 v1->v2 Compare, slide title
  "": wt 0 hits for the Title(s) and task 0's name in every layer (file, each ZIP member, each PDF stream inflated;
  UTF-8 / XML / JSON / PDF-literal / UTF-16BE / hex forms); V06: slide1.xml, customXml/item1.xml, the PDF's inflated
  record stream, the XLSX settings sheet (sheet4 / sheet8). HELD.
- T3 (p3_tp1_fields.py, p3_v10.py): TP1 lane std:WBS (no Text field), include std:Active -> 27 drawn; std:Actual Finish
  blank on 22/27. Six extras (Duration, % Complete, Outline Level, Priority, bl:0:Finish, Actual Finish): values sheet
  rows read 11 wide, _sheet_rows trims to [10, 11]; wt xlsx restore EQUAL, V10 NOT (sixth pair lost); JSON equal both.
- T4 (p4_v12.py): hand-built 3 drawn + 12 no-lane (UIDs 20..31, left out "lane") and Hard_File_updated (lane
  ext:188744380, std:Active: 5 drawn, 138 left out, 0.07 s): wt xlsx EQUAL (order kept), V12 NOT (both). HELD.
- T5 (p5_v15.py): TP4 v2 FieldMapping() -> 0 items, rows = headings only, left_out (), note "Nothing is drawn yet...";
  pptx/pdf refuse ("load a one-pager list first"); wt xlsx + JSON EQUAL (Compare adopted too); V15: derived '',
  mapping None (the sheet parser's list) at both doors. HELD.
- T6 (p6_v09.py): <PercentComplete> 33.25 / 12.125 / 66.66666666666667 / 0.5 read exactly (reader ACCEPTS a non-whole
  percent; whether MS Project ever WRITES one is UNVERIFIED); wt: written '33.25' '12.125' '66.66666666666667' '0.5',
  EQUAL at pptx/pdf/xlsx; V09: '33.2' '12.1' '66.7' '0.5' -> not equal (0.5 alone survives V09: needs the others). HELD.
- T7 (p7_population.py): 28 MSPDI fixtures x (std:Active + every Flag field) = 102 documents, 2164 drawn items: 0 with
  percent None or a shape outside (task, milestone); 0 values rows with '' percent/shape -> "no export writes one" HELD.
  Today's reader: tampered shape '' on row 2 (Design, one day) -> ACCEPTED, milestone True (a diamond; live a bar);
  percent '' -> ACCEPTED, percent None (live 100.0).
- T8 (p8_cr.py; FIX8 = the planned _esc change on a COPY, mut/mine.py): hand-built MSPDI, name "Pour&#13;slab", lanes
  "Lane&#13;&#10;B" / "Lane&#13;B", extra (Text2) "P&#13;1": wt pptx/pdf EQUAL, xlsx NOT (every CR back as LF); the
  writer/reader pair alone: "x\ry" -> "x\ny". FIX8: xlsx EQUAL; "x\ry" -> "x\ry", "x\r\ny" -> "x\r\ny". So expat keeps
  a character reference (no end-of-line normalisation of &#13;) and xlsx_read does no _x000D_ decoding. HELD.
## PLAN (after the probes, before the first edit) and its QC-3 attack
- tests 1-6 (V04 V06 V10 V12 V15 V09): new tests in tests/reports/test_session_payload_schedule.py on the tree's
  CORRECT code; red under each re-created mutant (mut/<id>/src). Fixtures: _pair targets 6 + 99; TP1 (Timeline) and
  TP4 v1->v2 (Compare) with a POSITIVE control in the Title grep (a drawn task's name IS found in every carrier, so
  the grep cannot pass by seeing nothing); TP1 six extras; hand-built 12 + Hard_File_updated 138; FieldMapping();
  percents 33.25 / 12.125 / 66.66666666666667.
- task 7: _values_of refuses '' percent ("carry no percent complete") and '' shape ("carry no shape"); _SHAPES ->
  (task, milestone). Tests: two CORRUPT cases (JSON door) + an Excel-door test blanking the cells. Red first on the
  tree as it is (= build/B4fix/before), then my own mutants M7P / M7S (each check removed) on the final tree.
- task 8: xlsx._esc writes "\r" as "&#13;" (FIX8's text). Test: the CR round trip at all three doors + the writer/
  reader pair alone. STOP RULE: run the 170 test files that mention xlsx (build/B4fix/xlsx_files.txt; the lockstep
  test_lodestar_pyz.py apart) in ONE process with a differential plugin wrapping xlsx._esc: for every string written,
  the pristine _esc (loaded from build/B4fix/before) vs the new one must give the same text whenever the string holds
  no CR; strings holding a CR are listed with their test ids. Any pinned byte that moves for a CR-free input -> STOP.
- assumptions attacked: A1 the six survive on THIS tree and are non-equivalent (T1-T6 executed: each differs); A2 no
  export writes '' percent/shape (population: 0 of 2164; code: Task.percent float, shape from a bool); A3 the reader
  keeps &#13; as CR (FIX8: yes); A4 a CR-free string cannot move (by construction; to be shown by the plugin over
  the real population, and the pinned tests' teeth by a byte-moving mutant of _esc on the tripwire); A5 B9's files
  untouched (I edit none of web/*).
## TESTS 1-6 WRITTEN (tests/reports/test_session_payload_schedule.py, new section at the end; imports gzip io re
## zipfile zlib Path added) — GREEN on the tree: "12 passed, 74 deselected in 1.44s"
- RED under each re-created mutant (mut/run.py survivors_newfile, the new file alone, one process per mutant;
  logs mut/survivors_newfile.<id>.log):
  V00 control "86 passed"; V04 "2 failed" ::test_a_name_for_a_target_the_slide_does_not_draw_is_refused_whatever_
  kept_it_off[unflagged|absent] (Restored where the sentence was due); V06 "2 failed" ::test_the_schedules_title_is_
  in_no_byte_of_any_export_when_the_slide_title_is_empty[timeline|compare] (record title = the Title); V09 "3 failed"
  ::test_a_percent_that_is_not_whole_round_trips_exactly[pptx|pdf|xlsx] ('33.2' for '33.25'); V10 "1 failed"
  ::test_a_values_row_is_eleven_cells_where_its_last_extra_is_blank (document differs); V12 "2 failed"
  ::test_a_numbered_settings_series_of_ten_or_more_is_read_in_number_order[twelve, hand-built|Hard_File_updated, 138]
  (left_out order); V15 "2 failed" ::test_a_schedule_with_nothing_drawn_round_trips_without_the_sheet_parser[json|xlsx].
- TEETH of the carrier grep ALONE (teeth/test_title_carriers_only.py = the test with its two record-JSON asserts
  removed): under V06 "2 failed" at the pptx carrier assert (('TP1 - Riverside Community Library', 'pptx'),
  ('TP4 - Data Center Fit-Out', 'pptx')); on the tree "2 passed". Plus the in-test control: an operator title IS
  found in slide1.xml + customXml/item1.xml, an inflated PDF stream and a worksheet.
## TESTS 7 + 8 WRITTEN FIRST — RED on the pristine src (logs/red_before_t7_t8.txt): "6 failed, 88 passed in 3.21s"
- CORRUPT[no percent], CORRUPT[no shape] (JSON door); ::test_a_values_row_with_no_percent_or_no_shape_is_refused_by_
  name_at_the_excel_door[percent|shape]; ::test_a_carriage_return_in_a_schedules_text_survives_every_door[xlsx]
  (pptx, pdf green: must-holds); ::test_the_workbook_writer_keeps_a_carriage_return_and_nothing_else_moves.
## TASK 7 CODE (session_payload._values_of): '' percent -> "…carry no percent complete"; '' shape -> "…carry no
## shape"; _SHAPES = ("task", "milestone"); percent typed float (never None from a schedule row); docstrings of
## _percent_text / _values_of / _SHAPES say why. New file after it: the 4 task-7 tests GREEN, the 2 task-8 still red.
## TASK 8 CODE (reports/xlsx.py _esc): ... .replace("\r", "&#13;") after & < > (so the & of the reference is not
## re-escaped); docstring says why (XML 1.0 2.11). New file: "94 passed in 4.05s". ruff check/format clean on the 3 files
## (SIM105 -> contextlib.suppress; two long lines formatted).
- STOP-RULE instrument: probes/xlsx_esc_diff.py (pytest plugin): wraps xlsx._esc (every text the writer emits: cells
  via _row_xml, sheet names via _esc_attr) and compares, per string written, the tree's _esc with the PRISTINE one
  loaded from build/B4fix/before (never retyped). TEETH (ESC_DIFF_TEETH=1: every 'e' written as &#101;) on the tripwire
  + test_exports.py: "17 failed, 22 passed" — the tripwire red BY NAME (it pins the sha256 of render_xlsx's own output:
  "the input the pins were taken on moved", and every carrier), plugin: 447 strings moved without a CR. Normal (teeth
  0) on the same two files: "39 passed", 21,446 strings written, 0 holding a CR, 0 moved.
- (in flight) the 170 files that mention xlsx (xlsx_files.txt), one process, plugin on: logs/escdiff_wide.{txt,json}
- docstrings made strictly true (no unverified provenance of the fixtures; task 0 "named for the project"; the claim
  "what loading a schedule sets" checked: lodestar_actions._schedule_loaded sets onepager_title / _compare_title "").
- WHOLE TREE (worktree, after tasks 7+8 code): `ruff check .` "All checks passed!" rc 0 (ruff 0.16.9);
  `ruff format --check .` "1566 files already formatted" rc 0; `python -m mypy src/` "Success: no issues found in 195
  source files" rc 0; `bandit -q -r src` rc 0 (only "Test in comment"/nosec warnings, logs/bandit.txt).
## PYTHON 3.10 (DONE) — build/B4fix/py310/
- SCRATCH archive from the worktree's own build_lodestar.build() (bytes returned, written to py310/LODESTAR-B4fix.pyz;
  59 members; session_payload.py and xlsx.py members == worktree files: True; the worktree's lodestar/ untouched).
- `python3.10 -I -S probe310.py LODESTAR-B4fix.pyz` -> "python 3.10.20"; (1) CR through the Excel door restored equal;
  (2) writer/reader keep x\ry and x\r\ny; (3) empty percent / shape refused by name; (4) non-whole percents exact;
  (5) twelve left-out entries in number order; no module outside the std-lib and the archive; "PY310 B4FIX PROBE OK".
- teeth: same probe on the committed archive (f0f630b8) -> "AssertionError: a CR lost at the Excel door", rc 1.
- verified: an Excel list's item has shape '' and percent None (T._twin_excel()) -> the _SHAPES comment is true.
- CORRUPT test docstring amended for the two new cases (their reader was B4's, until this fix).
- (15:14) wide STOP-rule run 31% (started 14:52; other agents' suites share the CPUs); 0 F so far.
## NEXT (resume here if cut off): wait for logs/escdiff_wide.{txt,json} -> any red: re-run THAT file on before/src
## to classify; strings with CR listed in the json. Then mutant campaign on the FINAL tree: `cd build/B4fix/mut &&
## python make.py V00..V15 M7P M7S M8 && python run.py final V00 ... M8` (gate files). Then the gate (4 files + tripwire,
## one process), test_lodestar_pyz.py (expect 2 red naming session_payload.py + xlsx.py = REBUILD NEEDED), return.
## STOP-RULE RESULT (task 8 KEPT): no pinned byte moved for any input without a CR
- `PYTHONPATH=<wt>/src:probes python -m pytest -p xlsx_esc_diff $(cat xlsx_files.txt) -q -p no:cacheprovider` (170 files,
  every test file that mentions xlsx but the lockstep test_lodestar_pyz.py; ONE process; logs/escdiff_wide.txt):
  "5 failed, 3764 passed, 1 skipped, 87 xfailed in 2528.76s (0:42:08)".
- the differential (logs/escdiff_wide.json): 125,416 strings written through xlsx._esc by 89 of those files (the
  plugin's `writers`: the tripwire, test_exports, test_record_2_2, test_onepager*, the LODESTAR server/studio/intake/
  restore tests, 60+ web export tests ...); 125,404 hold no CR -> 0 MOVED; 12 hold a CR -> ALL from B4fix's own two
  new tests (no pre-existing test feeds the writer a CR).
- the 5 reds, re-run on the PRISTINE src (build/B4fix/before/src; logs/wide_reds_on_pristine.txt): the SAME 5 red with
  the SAME values -> pre-existing/environment: test_pdf_export.py ::test_pdfdetach_lists_the_attachment_and_saves_the_
  same_bytes + ::test_the_reader_agrees_with_pdfdetach_on_the_hand_built_variants (this pdfdetach quotes the name; the
  pair STAGE-RULES names), test_onepager_caption_browser.py ::test_the_data_date_captions_box_clears_the_last_band_on_
  both_pages[3] and [40] (box_top 495.98 < band_y1 496.5), test_r10_performance_contract.py ::test_panelkit_click_
  drives_a_performance_tile[jarvis] ([20, 19]).
## MUTANT CAMPAIGN on the FINAL tree (mut/final.out, mut/final.<id>.log; fresh src copy per mutant; gate files =
## the 4 named test files + the tripwire, ONE process each): TREE "172 passed"; V00 control "172 passed";
- V01 3 red, V02 15 red, V03 2, V04 2 (the new G49 test [unflagged|absent]), V05 2 (B4's slack-note round trip + the
  new [unflagged]: the writer now names an unflagged target), V06 2 (the new Title test [timeline|compare]), V07 17,
  V08 13, V09 3 (new percent test x3), V10 1 (new eleven-cells test), V11 1, V12 2 (new series test x2), V13 1, V14 1,
  V15 2 (new nothing-drawn test x2); B4fix's own: M7P 2 (CORRUPT[no percent] + excel-door[percent]), M7S 2
  (CORRUPT[no shape] + excel-door[shape]), M8 2 (CR at the xlsx door + the writer test). 0 survivors, 0 anchor misses.
## FINAL GATE (worktree final state)
- the 4 files + tripwire, ONE process: `PYTHONPATH=<wt>/src python -u -m pytest tests/reports/test_session_payload_
  schedule.py tests/reports/test_session_payload_uid.py tests/lodestar/test_lodestar_restore_api.py tests/reports/
  test_record_2_2.py -q -p no:cacheprovider` -> "172 passed in 7.55s" (baseline before the fix: 152).
- xlsx-pinning files: the 170-file differential run above ("5 failed, 3764 passed, 1 skipped, 87 xfailed"; the 5 red on
  pristine too).
- whole tree: ruff check . "All checks passed!"; ruff format --check . "1566 files already formatted"; mypy src/
  "Success: no issues found in 195 source files"; bandit -q -r src rc 0.
- LOCKSTEP (expected): tests/lodestar/test_lodestar_pyz.py "2 failed, 34 passed" — ::test_committed_pyz_is_byte_
  identical_to_a_fresh_build and ::test_members_are_exactly_the_allowlist_and_each_is_its_source_verbatim, naming
  session_payload.py and xlsx.py ONLY -> REBUILD NEEDED (both archive members). Builder never run in the main tree.
- files changed: src/schedule_forensics/reports/session_payload.py, src/schedule_forensics/reports/xlsx.py,
  tests/reports/test_session_payload_schedule.py (test_session_payload_uid.py / test_lodestar_restore_api.py: no change
  needed). B9's files untouched. Nothing committed.
## UNVERIFIED
- whether MS Project itself ever writes a non-whole <PercentComplete> (every tracked fixture states whole ones).
- how Excel / LibreOffice SHOW a cell holding a CR read from &#13; (no office app here); this program's reader keeps it.
  Before the fix a conformant XML reader (this program's) read a CR in ANY product workbook back as a line feed; now
  as the CR itself — the population run found no existing test that feeds the writer a CR.
- the whole suite (only the 170 xlsx files + the gate + the lockstep file were run).
## STATUS: DONE. Return sent.
