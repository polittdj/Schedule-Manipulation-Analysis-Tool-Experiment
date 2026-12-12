# B4-verify — independent adversarial verification of LODESTAR 2.5.0 stage B4 (the record, format 4)

Verifier, session 6, 2026-12-04. Worktree under test: /tmp/claude-0/s/860729141718/scratchpad/wt/B4
(detached at 2e995b52; NOT edited — read-only git only). Scratch: /tmp/claude-0/s/860729141718/scratchpad/build/B4-verify/
Builder's notes (build/B4.md) and return = TESTIMONY.

## State (written as I go)
- read: COMMON-S6.md, brief B4.md, STAGE-B-PLAN.md §B4 (+ intro/ownership), CONTRACT rulings 8,9,11,12-14,
  G23, G24, G26, G27, G29, G34, G35, G38-G45, G49, G51, D4; builder notes B4.md.
- baseline: `git archive 2e995b52 src tests | tar -x -C B4-verify/base` ;
  `diff -r -q B4-verify/base/src build/B4/before/src` -> IDENTICAL (also tests/): the builder's before-copy IS 2e995b52.

## (1) only B4-owned files changed — PASS (with the builder's stated deviation)
- `git -C wt/B4 status --short` -> M session_payload.py, M onepager_actions.py, M tests/lodestar/test_lodestar_restore_api.py,
  M tests/lodestar/test_lodestar_surface_uid.py, M tests/reports/test_session_payload_uid.py, ?? tests/reports/test_session_payload_schedule.py.
  No other file (lodestar/LODESTAR.pyz untouched; no docs/ .py).
- AST diff per top-level def (probes/funcdiff.py, base = git archive 2e995b52):
  onepager_actions.py CHANGED: imports, _is_export_workbook, _record, _with_record, read_list (export branch only, read),
  restore_export; ADDED _export_record (helper of _is_export_workbook); CHANGED onepager_pptx / onepager_pdf / compare_pptx /
  compare_pdf (3 lines each: `recorded = _record(...)`; `if isinstance(recorded, str): return recorded`) = the DEVIATION the
  builder states (brief lists _record only; those actions were already `-> Download | str`). NOT touched: _payload_from_deck,
  _from_shapes (B5), onepager_workbook / compare_workbook / table builders (B6).
  session_payload.py: wholly B4's. Tests: uid.py 4 pins (one renamed), restore_api 1 pin, surface_uid ONLY the FORMATS pin (+comment).

## (2) red/green
- PYTHONPATH proof: `cd wt/B4 && PYTHONPATH=wt/B4/src python -c "import schedule_forensics as s; print(s.__file__)"`
  -> /tmp/claude-0/s/860729141718/scratchpad/wt/B4/src/schedule_forensics/__init__.py (base: .../B4-verify/base/src/...).
- GREEN, the brief's 8 files, one process, worktree src: rc 0 "293 passed in 19.63s" (logs/gate_wt.txt).
- RED on the PURE pre-B4 src (B4-verify/base/src), new file + 3 moved-pin files: rc 1 "85 failed, 68 passed in 6.12s"
  (logs/red_base.txt) — but most new-file reds there are TypeError (no schedule_sentences kw) / AttributeError: NOT behavioural.
- So my OWN signature shim (probes/make_shim.py, written independently of build/B4/before_shim): the pre-B4 src + the new
  NAMES (SCHEDULE_FORMAT, DERIVED, SCHEDULE_SHEETS, SLACK_REFUSALS, export_refusal()->"" , _positional=None) and the
  schedule_sentences keyword accepted-and-ignored on restore_payload / restore_export; FORMATS stays (1, 2).
  Same 4 files: rc 1 "82 failed, 71 passed in 7.01s" (logs/red_shim.txt). Failure classes: AssertionError 35, assert 19,
  KeyError 23 (no 'values'/'slack'/'left_out'/'derived' key = the claim false), OverflowError 3 (inf/1e400/-inf), Failed 1
  (DID NOT RAISE), PayloadError 1 ("format 4; reads 1 and 2") — ZERO TypeError/AttributeError: every red is behavioural.
  New file: 70 red, 4 green on the shim: operators-text (needs its mutant), inf[nan] (pre-B4 already "names no record format"),
  list-slot-2.9 (green today, has its in-test mutant), excel-list-unchanged (must-hold). Moved pins: 12 red on the shim
  (FORMATS (1,2), [4], 7x sentence, later-format sentence, restore_api sentence, surface_uid FORMATS); reads[1],[2] green (must-hold).

## (3) the verifier's OWN mutants (mut/mutants.py, mut/run.py; a fresh copy of wt/B4/src per mutant, every anchor
## asserted to occur exactly once; the 8 gate files, ONE pytest process per mutant; logs mut/V??.log, mut/campaign.out)
- V00 control: rc 0 "293 passed".
- V01 format 3 accepted silently (sentence kept): KILLED, 3 red by name — uid::test_any_other_format_is_refused_by_name[3],
  uid::test_an_excel_export_in_a_later_format..., restore_api::test_mutation_a_record_with_the_wrong_format_is_refused.
- V02 format 1 refused (sentence kept): KILLED, 19 red (uid::test_this_program_reads_formats_1_2_and_4[1], 2.1 record pins,
  restore_api round trips...).
- V03 the sheet door ROUNDS the format cell: KILLED, 2 red — S::test_a_format_number_that_is_not_whole_is_refused_by_name_at_both_doors,
  S::test_mutation_a_sheet_door_that_refuses_a_fraction_reads_the_export_as_a_list.
- V04 G49 READER: a named target refused only when LEFT OUT (an unflagged / absent target may be named): **SURVIVED** rc 0
  "293 passed" — non-equivalence probe below.
- V05 G49 WRITER (B2's _with_state takes the name whatever): KILLED, 3 red — S::test_the_round_trip_carries_a_slack_note_and_a_left_out_target
  (the B4 reader refuses it: defence in depth works), B2's test_a_targets_name_is_carried_only_while_it_is_drawn, ..._no_left_out_name...
- V06 TITLE: build_payload prefills an EMPTY slide title with the schedule's Title (G35 "its title never prefills the slide's"):
  **SURVIVED** rc 0 "293 passed" — the B4 sessions that round-trip set a slide title ("Plan — Q1", "Pair"); the only
  schedule sessions with an EMPTY title (the mixed pair at test lines 882 and 900) assert nothing about the title; and no B4
  test greps a carrier for the Title. B8's schedule load sets the title "" — the default path is unpinned.
- V07 Excel door loses the include key: KILLED, 11 red (S:: round trip [xlsx-*], six extras, twins, ...).
- V08 a milestone written as task: KILLED, 9 red (S:: round trip x6, no-target, slack-note, eight-refusals).
- V09 a non-whole percent written to one decimal: **SURVIVED** rc 0 "293 passed".
- V10 positional reader's widths — a values row padded to TEN, not eleven: **SURVIVED** rc 0 "293 passed".
- V11 G38 the target's NAME only while shown: KILLED, 1 red — S::test_the_slack_data_leaves_with_the_switch_off.
- V12 G44 a numbered settings series read in TEXT order ("10" before "2"): **SURVIVED** rc 0 "293 passed".
- V13 a list row longer than six CUT, not refused: KILLED, 1 red — S::test_a_row_is_padded_to_its_width_and_a_longer_one_refused.
- V14 G45(d) the long sentence kept for a format-4 workbook on a list slot: KILLED, 1 red — S::test_a_format_4_workbook_on_a_list_slot...
- V15 a schedule's list with NO values row (nothing drawn) falls back to the sheet parser: **SURVIVED** rc 0 "293 passed".
- Tally: 15 mutants + control; KILLED 9 (V01 V02 V03 V05 V07 V08 V11 V13 V14); SURVIVED 6 (V04 V06 V09 V10 V12 V15).

### Each survivor's (non-)equivalence, EXECUTED (logs/ under B4-verify)
- V04 NOT equivalent (probes/g49_equiv.py; TP4 v1->v2, include std:Active): a record whose target is (a) a task made inactive
  in both files (unflagged: neither drawn nor left out; target 11, refusal "inactive") or (b) a UID absent from both (33,
  "unknown"), with "Tampered Name" put in both copies. Worktree: "REFUSED: the record's current driving-slack state names a
  target the slide does not draw" (both). V04: "ACCEPTED the tampered name" (both) — logs/g49_wt.txt, g49_V04.txt.
  The only G49 reader test (S::corrupt[the name of an undrawn target]) uses target 7, a LEFT-OUT task. => TEST GAP (defect).
  (Also shown: the writer writes name '' for an unflagged and an absent target — G49's safe default holds in the code.)
- V06 NOT equivalent (probes/roundtrip_real.py run on src_V06): 108 FAILs — the Title in the record JSON, ppt/slides/slide1.xml,
  customXml/item1.xml, the PDF's inflated content stream and the XLSX settings sheet, for every real fixture slide with an EMPTY
  operator title (what B8's schedule load sets). Worktree: 0 FAILs. No B4 test asserts the Title's absence from any carrier.
  => TEST GAP (defect): "the Title never in the record" is not pinned by the B4 gate (B5's planned carrier census is the
  natural home; until B5 lands nothing pins it).
- V09 NOT equivalent on the reader's domain (probes/widths_equiv.py): TP1 with <PercentComplete>N.25</PercentComplete> on 5
  tasks (the reader accepts it; that MS Project itself writes only integers is UNVERIFIED here): worktree restores equal at
  both doors; V09 "percents equal:
  False (0.2 vs 0.25)". => minor TEST GAP (a non-whole percent is never round-tripped).
- V10 NOT equivalent (probes/widths_equiv.py): TP1, SIX extras whose sixth (std:Actual Finish) is blank on 22 of 27 drawn rows:
  worktree xlsx restore equal; V10 xlsx "extras equal: False" (the 6th pair ('std:Actual Finish', '') lost). The B4 test with
  six extras (test_six_extras_survive_the_excel_door) has its sixth extra (Outline Level) filled on every row, so the pad-to-ELEVEN
  rule for a values row is never exercised. => TEST GAP (defect) on the positional reader's widths.
- V12 NOT equivalent (probes/leftout_many.py): Hard_File_updated, lane = ext:188744380 (blank on 137 flagged tasks): 138 left-out
  entries -> "list left out 1..138". Worktree: xlsx restored equal, left_out in live order, second export == first. V12: FAIL on
  all three (logs/leftout_many_V12.txt). B4's fixture has 6 left-out entries (< 10). => TEST GAP (defect) on G44's numbered series.
- V15 NOT equivalent (probes/unmapped.py): the state every upload starts in (B8: FieldMapping(), 0 drawn) exports ONLY to Excel
  (pptx/pdf answer "load a one-pager list first — there is no slide to export"); worktree: xlsx restore EQUAL; V15: "restored
  == live: False". No B4 test round-trips a schedule document with nothing drawn. => TEST GAP (defect).

## (4) the tripwire and an Excel list's record — PASS
- `cd wt/B4 && PYTHONPATH=wt/B4/src python -m pytest tests/reports/test_record_2_2.py -q -p no:cacheprovider` -> "22 passed in 3.36s".
- OWN probe probes/excel_identity.py (LodestarState; the product's example rows as a Unique-ID list (format 2) and the same rows
  five columns wide (format 1); a link each; fixed dates): record JSON, payload_tables cells, _record's settings (the Title
  shape's), and all six whole exports (pptx/pdf/xlsx x timeline/compare) for both kinds = 24 files, written once with
  B4-verify/base/src (2e995b52) and once with wt/B4/src: `diff -r excel_base excel_wt` -> no difference:
  "ALL 24 EXCEL-LIST CARRIER FILES BYTE-IDENTICAL".

## (5) real schedule documents through both doors + the Title grep — PASS (own probe, probes/roundtrip_real.py)
- 28 MSPDI fixtures discovered (root Project, MS Project namespace); every one has task 0 = the Title (or "TP4 - Data Center
  Fit-Out" vs Title "... (snapshot v1)"), active (so FLAGGED under include std:Active).
- Mapping (mine): lane = first Text field else std:WBS; include std:Active; up to six extras (Duration, % Complete, WBS, Outline
  Level, then ext: fields). Slide title "" (B8's default) unless stated.
- TIMELINE, real Titles: EVM1 ("Project Schedule"), EVM2, Hard_File.gz ("Customer Service Ramp Up", 141 drawn, 6 extras),
  Hard_File_updated.gz — task 0 left out "project" in each; x pptx/pdf/xlsx: restored ok, document == live (but schedule/digest),
  links back, the SECOND EXPORT == the first byte for byte, and the Title in NO byte written (file + every ZIP member inflated +
  every PDF stream inflated; UTF-8, XML-, JSON-, PDF-literal-escaped and UTF-16BE forms).
- SENTINEL variants (<Title>, project <Name>, task 0 <Name> := ZQXSENTINELTITLEQZX): EVM1, EVM2, Hard_File, + EVM1 with an
  operator title: same checks, no sentinel anywhere.
- COMPARE (switch OFF, change ON): TP4 v1->v2 with target 17 (drawn; name carried, 480, no refusal), target 0 (task 0 / the
  project summary: name '', refusal "summary"), no target; EVM1->EVM2 target 23, 0, none; + TP4 sentinel pair target 0:
  name/day/refusal/notes carried with show OFF, name only while drawn, both restored == live, compare_onepager_docs (B6's
  CompareDoc/CompareRow fields) == live, second export == first byte for byte, no Title byte anywhere.
- Result: logs/roundtrip_real_wt.txt "389 ok, 0 FAIL" (FAILS: 0). Teeth: the same probe on mutant V06's src -> 108 FAIL.
- Also probes/leftout_many.py (worktree): 138 left-out entries through the Excel door — equal, in order, same bytes again; a
  Compare whose target is a NON-zero left-out task (412) -> name '' on both sides, restored equal at pptx/pdf/xlsx.

## (6) whole tree, in the worktree — PASS
- `cd wt/B4 && ruff check .` -> "All checks passed!" rc 0 (ruff 0.16.9); `ruff format --check .` -> "1566 files already
  formatted" rc 0 (the untracked new test file included: checked by name too, "3 files already formatted").
- `PYTHONPATH=wt/B4/src python -m mypy src/` -> "Success: no issues found in 195 source files" rc 0. Teeth: a scratch copy
  (B4-verify/mypyteeth) with `_days_text` returning 0 -> "session_payload.py:271: error: Incompatible return value type ...
  Found 1 error in 1 file".
- `bandit -q -r src` -> rc 0 (only "nosec encountered" warnings, web/system.py — not B4's).

## (7) archive members under Python 3.10 — PASS
- Scratch archive: wt/B4/tools/lodestar/build_lodestar.py's build() (ROOT == wt/B4) -> B4-verify/py310/LODESTAR-verify.pyz,
  59 members; session_payload.py and onepager_actions.py members == the worktree files: True; the worktree's committed
  lodestar/LODESTAR.pyz untouched (git status lodestar/ empty) and STALE against a fresh build -> REBUILD NEEDED (lead).
- `python3.10 -I py310/probe310.py LODESTAR-verify.pyz wt/B4/tests/fixtures` (my own std-lib probe: TP4 v1->v2 Compare, a
  drawn target, switch OFF; TP4 v2 Timeline; restore_export with schedule_sentences): "python 3.10.20"; timeline/compare x
  pptx/pdf/xlsx "restored equal; same bytes again"; "format 3 refused: the record is format 3; this program reads formats 1, 2
  and 4"; a format-4 workbook on a list slot -> the short sentence; "modules loaded outside the std-lib and the archive: []";
  "PY310 VERIFIER PROBE OK" rc 0.
- Teeth: the same probe on the committed (pre-B4, 2e995b52) archive -> AssertionError at `format == 4`, rc 1.

## Further adversarial probes (not in the builder's tests) — probes/edges.py, logs/edges_wt.txt
- (A) A CARRIAGE RETURN in a schedule's text does not survive the Excel door: a hand-built MSPDI with <Name>Pour&#13;slab</Name>
  and lane "Lane&#13;&#10;B" (the reader keeps a character reference): pptx and pdf restore EQUAL; xlsx restores "Pour\nslab" and
  "Lane\nB" — the document differs, silently (no refusal). Cause: reports/xlsx.py `_esc` writes "\r" raw and the reader's
  expat normalises it to "\n" (XML end-of-line handling). An Excel LIST can never carry "\r" (its cells were read through the
  same normaliser), so this exposure is NEW with schedule documents. The fix's place (xlsx.py, "\r" -> "&#13;") is not B4's file.
- (B) The positional reader ACCEPTS two values no export writes for a schedule row: shape "" (a one-day task restored with
  milestone=True — a diamond — where the live item is a bar, shape 'task': G28/G41) and percent "" (restored percent None — "an
  Excel list's" meaning, G35). Neither is refused by name (G29: "a row it cannot read is a corrupt record, refused by name").

## The builder's open issues, re-checked
- P3 (B8's Compare load builds slack None) CONFIRMED by probes/unmapped.py (logs/unmapped_wt.txt): a Compare pair loaded the
  B8 way (ls.document(..., pair=None)), mapped or not, exported (pptx, xlsx) and restored -> the restored documents hold
  SlackInfo(target=None, show_slack=False, show_change=False, target_name='', per_day=0, refusal='', notes=()) where the live
  ones held None: "restored prior == live: False | current == live: False"; the second export's bytes ARE equal. With adopt()
  (B9's load) the same pair restores EQUAL. So in today's tree a Compare schedule slide does NOT round-trip field for field;
  it does once B9's load adopts. OPEN — B9's, not a B4 code defect (G23: a Compare schedule document always holds the state).
- The door patch (build/B4/lodestar_actions.patch): `git apply --check` OK on a fresh copy of the final worktree
  (B4-verify/patchcheck; src+tests+pyproject); applied there only. Its HTTP test run below.
- REBUILD NEEDED confirmed: `pytest tests/lodestar/test_lodestar_pyz.py` -> "2 failed, 34 passed":
  test_committed_pyz_is_byte_identical_to_a_fresh_build, test_members_are_exactly_the_allowlist_and_each_is_its_source_verbatim
  ("members that are not their source's bytes: [session_payload.py, onepager_actions.py]" — B4's two, no other).
- Observation for B11 (not B4's): an UNMAPPED schedule on the Timeline (B8's default state) answers its PowerPoint / PDF export
  with "load a one-pager list first — there is no slide to export" — false for a loaded schedule (G30's "no false sentence").

## DEFECTS (each reproduced; commands + outputs above / in logs)
1. TEST GAP, G49 reader (V04 survived; non-equivalent): only a LEFT-OUT target's name is pinned as refused; a record naming an
   unflagged or absent target passes the gate under the mutant (probes/g49_equiv.py: worktree REFUSES, V04 ACCEPTS).
2. TEST GAP, the Title (V06 survived; non-equivalent): no B4 test greps a carrier for the Title, and none that round-trips
   uses an EMPTY slide title (B8's default); prefilling it with Schedule.title passes all 293 and puts the Title in the JSON, the slide, the custom XML part,
   the PDF stream and the XLSX settings (roundtrip_real.py on src_V06: 108 FAIL). Natural home: B5's carrier census — it must
   export with an empty slide title and take this mutant.
3. TEST GAP, the positional reader's widths (V10 survived; non-equivalent): a values row padded to 10 passes all 293; TP1 with
   six extras whose sixth is blank on 22/27 rows loses the sixth pair at the Excel door (widths_equiv.py).
4. TEST GAP, G44 numbered series (V12 survived; non-equivalent): reading "{slot} left out N" in text order passes all 293; a real
   fixture with 138 left-out entries restores out of order (leftout_many.py on src_V12: 3 FAIL).
5. TEST GAP, the state every upload starts in (V15 survived; non-equivalent): no test round-trips a schedule document with
   nothing drawn (Excel is its only export); the sheet-parser fallback passes all 293 (unmapped.py on src_V15).
6. minor TEST GAP (V09 survived): a non-whole percent (reader-accepted, MS Project never writes one) is never round-tripped.
7. minor, code (not B4's file): a "\r" in a schedule's name/lane/value comes back "\n" through the Excel door — restored
   document differs silently (edges.py (A)); fix belongs in reports/xlsx.py `_esc` ("\r" -> "&#13;").
8. minor, code (B4's reader): shape "" and percent "" accepted on a schedule row (never written): a one-day task restores as a
   diamond (milestone True) — not refused by name (edges.py (B)).

## Regression sweep (beyond the gate) — no B4 regression
- Every test file that names B4's modules (31 files: B4-verify/wide_files.txt; test_lodestar_pyz.py excluded = lockstep),
  worktree src, one process: rc 1 "2 failed, 1127 passed in 346.72s" (logs/wide_wt.txt). The two:
  tests/reports/test_onepager_schedule_tables.py::test_on_the_ssi_pair_each_slack_cell_is_the_replicas_and_each_change_its_difference
  and ::test_the_comparison_as_plain_data_dumps_whole_with_each_slack_a_float — RED ON THE PRE-B4 SRC TOO ("2 failed":
  `assert (2125, 783, 731) == (2126, 783, 731)`, `2125 == 2126`): G51 left task 0 out; B6fix's file. Not B4's.

## The door patch (build/B4/lodestar_actions.patch, for the lead; B9's file) — VERIFIED on a scratch copy
- B4-verify/patchcheck (copy of the final worktree's src+tests+pyproject, patch applied there only):
  `PYTHONPATH=patchcheck/src pytest tests/lodestar/test_lodestar_restore_api.py --rootdir=patchcheck` -> "15 passed in 2.68s".
- Without the src hunk (the worktree's lodestar_actions.py put back, the patched test kept): `-k one_door` -> "3 failed":
  "Nothing restored from export.pptx|xlsx|pdf: the record holds a list derived from a schedule, which this page cannot
  restore." — red by name; LODESTAR's own door cannot restore a schedule slide until the lead applies the patch.

## VERDICT: PASS-WITH-ISSUES
The CODE survived every refutation I could execute (gate 293 green; behavioural red on my own shim; Excel-list bytes identical;
389 real-fixture checks incl. the Title grep, 0 fail; lint/type/bandit clean; Py3.10 OK). The TESTS do not: 6 of my 15
mutants survived the 293-test gate, each proven non-equivalent on real data (defects 1-6), plus two minor code findings (7, 8).
Open and not B4's to close: P3 (B9's adopt on load), the door patch, REBUILD NEEDED.

## UNVERIFIED (said, not settled here)
- Whether MS Project's own XML (not MPXJ's / hand-built) can carry a non-whole PercentComplete or a "&#13;" in a name / Text
  field (defects 6 and 7's reachability from real files).
- The released 2.2.1 / 2.2.2 / 2.4.0 readers on real format-4 exports, the deck that lost its record, LibreOffice on a
  schedule-fed Compare: B5's, not run here.
- The whole suite: only the 8 gate files, test_lodestar_pyz.py and 31 related files were run.
- LODESTAR's restore door end-to-end in the WORKTREE (it needs the lead's patch): verified on a scratch copy only.

## For the main session's memory (learned here, this session)
- Tooling: in these cloud sessions a foreground `sleep` is blocked, but `timeout N tail --pid=<pid> -f /dev/null` waits for a
  background process to exit without polling (used for the wide run).
