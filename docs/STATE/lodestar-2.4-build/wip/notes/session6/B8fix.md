# B8fix notes (session 6, 2026-12-04) — closing B8's verifier gaps + the lead's ruling on G31 (snapshot at request start)

Worktree: /tmp/claude-0/s/860729141718/scratchpad/wt/B8fix (detached at 2e995b52 = bc5728d4 + c67e281f + B6 cdd083cc + B8 a281479a + G51 2e995b52).
Scratch: build/B8fix/ (mutants under build/B8fix/mut/<id>/src). Files I may edit: server.py, test_lodestar_server.py,
test_lodestar_intake.py, test_lodestar_studio_api.py. Commit nothing.

## Progress log (written as I go)
- [start] read COMMON-S6, B8.md, B8-verify.md, brief B8. Worktree clean at 2e995b52.
- Import proof: PYTHONPATH=wt/B8fix/src -> wt/B8fix/src/schedule_forensics/__init__.py (+ lodestar/server.py, intake.py there).
- BASELINE (unchanged worktree 2e995b52): server + intake + studio_api + record_2_2 -> "217 passed in 34.39s" (runs/baseline.out).
- ORACLE re-derived (QC-2, not the verifier's testimony): unzip org/mpxj/mpp/MPPReader.class from
  tools/mpxj/lib/mpxj-16.2.0.jar (sha256 b73997d6…540cd), `javap -c -p -constants`: <clinit> puts EXACTLY 11 keys into
  FILE_CLASS_MAP (MPP9 MPT9 GLOBAL9 -> MPP9Reader; MPP8 MPT8 -> MPP8Reader; MPP12 MPT12 GLOBAL12; MPP14 MPT14 GLOBAL14),
  44 Map.put total of which 11 on FILE_CLASS_MAP; its ONE other use is read(): getFileFormat() -> Map.get (exact) ->
  null -> MPXJException "Invalid file format: …". No other jar on the classpath (lib/*, classes/) carries an MPPReader.
  (build/B8fix/javap/MPPReader.javap, keys.txt)
- Reader's mark sentence (schedule_read.py:557): "The file begins with a UTF-16 or UTF-32 byte-order mark; an MS Project
  XML file is read as UTF-8, so save it as UTF-8."
- CONTRACT G46(g) itself says the gate is held "up to BODY_DEADLINE_S" — the same understatement as the docstring
  (not my file: an open issue for the lead).

## PLAN (QC-3: each premise attacked before the first edit — results below)
T1 server test: a schedule on the TIMELINE or on PRIOR, its slot replaced while it is read (load clear restore example
   undo redo; + swap for PRIOR) -> refused with the sentence typed LITERALLY ("the list slot" / "the PRIOR slot"), the
   slot holds what replaced it, nothing logged. + control: a change to ANOTHER slot meanwhile refuses nothing.
   Premises: M2/M2b/M2c commit last-wins (probe); every action replaces the slot's document (asserted in-test);
   undo/redo need the slot's own step to be the last one (setup re-loads the slot last).
T2 server test: the four risks/restore routes, while a schedule converts (gate held), are served (risks loaded,
   restore restored) — never 429. Premise: M6b answers 429 on risks (probe).
T3 intake: MPXJ_FORMATS typed literally (my javap above); each sniffs MPP (small + big CompObj), READABLE_PROGIDS ==
   that set, neighbours (MPP15 …) refused; the CompObj test's loop iterates the literal tuple, never the set.
T4 server test: while a schedule converts, a list body of EXACTLY _UPLOAD_BODY_CAP (typed) is read (an .xlsx padded by
   a form field loads), one byte more is answered 429 before a body byte is sent. Premise: M10 refuses the exact one.
T5 intake: KINDS + xml-utf16-be-mark; a real MSPDI with its mark in LE and BE -> XML, then the reader's own sentence.
   Premise: the lead's mutant (drop b"\xfe\xff") -> BE refused "none of them".
T6 docstring: re-measure (gate_hold_probe) and write what was measured (~BODY_DEADLINE_S + TIMEOUT_S); + a test pinning
   the silent-after-trickle bound with scaled deadline/timeout.
T7 RULING: snapshot every slot's generation under st.lock at the request's START (before _upload), choose the slot
   after the parse. Test (red first): half a body sent, the slot replaced, the rest sent -> refused; another slot ->
   commits. Setup gives the slots DISTINCT generations so a "one slot snapshotted before the form names it" mutant
   is caught. Then re-run upload_window_probe.py (refused after).

## PREMISES attacked on the UNCHANGED worktree (runs/premises_pristine.out) — ALL HELD
- T7: upload_window_probe -> "B's .xlsx committed meanwhile: True" and "A committed over B (last-wins): True".
- T3: progid_probe -> "11/11 MPXJ ProgIDs sniff as mpp". T2: risks_gate_probe -> risks 200 "Loaded 1 risk(s)…", restore 200.
- T6: gate_hold_probe (deadline 1 s, timeout 2 s) -> trickle to the deadline: held 1.00 s, 408; trickle 0.9 s then
  silent: held 2.81 s, 500 — refutes the docstring's "up to BODY_DEADLINE_S … or TIMEOUT_S" (2.81 > both).
- T4: boundary_probe -> cap-1 and cap EXACTLY (21,037,056 B) both READ while the gate is held: 200 'CURRENT list loaded'.
- T5: lead's mutant in memory (intake._WIDE_MARKS without b"\xfe\xff"): BE-marked TP1 MSPDI -> refused "…none of them"
  (as built: LE xml, BE xml, take(BE) = the reader's mark sentence).
## TESTS WRITTEN (13:5xZ) — server: T1 test_a_schedule_on_the_timeline_or_prior_whose_slot_changed_meanwhile_is_refused
  [13 ids], test_a_schedule_is_refused_only_when_its_own_slot_changed [timeline, prior], T2
  test_the_risk_register_and_restore_routes_never_take_the_schedule_gate [4], T4
  test_a_body_of_exactly_todays_cap_is_read_and_one_byte_more_is_refused_unread, T6
  test_a_big_body_that_falls_silent_holds_the_gate_past_the_deadline_by_one_timeout, T7
  test_a_schedule_whose_slot_changed_while_its_body_arrived_is_refused_never_committed [timeline, prior, current,
  another-slot]. intake: MPXJ_FORMATS + READER_MARK typed; KINDS[xml-utf16-be-mark];
  test_each_format_mpxjs_reader_maps_goes_to_the_converter [11]; test_the_formats_sent_to_the_converter_are_exactly_those_mpxj_reads;
  test_a_utf_16_mspdi_with_its_mark_is_xml_and_the_reader_names_the_mark [le, be]; the CompObj test's loop -> MPXJ_FORMATS.
- RED FIRST T7 (server.py UNCHANGED): `PYTHONPATH=wt/B8fix/src pytest server+intake -k <new>` -> "3 failed, 53 passed,
  152 deselected in 7.35s" (runs/red_T7_unchanged_server.out): FAILED …while_its_body_arrived…[timeline], [prior],
  [current] — each "OnePagerDoc(source='plan.xml'…) is OnePagerDoc(source='May.xlsx'…)": committed last-wins.
  [another-slot] passed; every other new id green on the correct code (their reds are the mutants, below).
## BUILT (14:0xZ) — server.py: T7 (`began = dict(srv.generations)` under st.lock at the START of _upload_route, list
  routes only, before the gate and `_upload()`; the commit compares `began[slot]`, the slot chosen after the parse;
  the old `with st.lock: seen = srv.generations[slot]` after the sniff REMOVED) + docstrings (_upload_route, _commit,
  _SLOT_MOVED's comment) + T6 module docstring (":data:`BODY_DEADLINE_S` + :data:`TIMEOUT_S` (90 s as shipped), not the
  larger of the two … measured 1.00 s / 408 and 2.81 s").
- GREEN: server + intake + studio_api + record_2_2 -> "257 passed in 42.55s" (runs/green_gate1.out) = 217 + 40 new.
- AFTER T7: upload_window_probe -> "A's schedule: HTTP/1.0 200 OK | toast: plan.xml was not loaded: the list slot changed
  while it was read…" and "A committed over B (last-wins): False" (runs/probes_after.out). gate_hold_probe after: 1.01 s
  408 / 2.81 s 500 (unchanged by T7).
- STATIC GATE (whole tree, runs/static_gate.out): ruff check . "All checks passed!" exit 0; ruff format --check . "1565
  files already formatted" exit 0; mypy src/ "Success: no issues found in 195 source files" exit 0; bandit -q -r src
  exit 0 (only the pre-existing nosec WARNINGs, web/system.py:185-186).
## MUTANTS (tools/mutate.py -> mut/<id>/src = a FRESH copy of wt/B8fix/src AFTER my edits, tools/ + pyproject.toml
## linked; tools/run_mutants.sh: ONE pytest per mutant over server + intake + studio_api; mut/SUMMARY.txt, mut/<id>.out)
- M0 control (unmutated copy, diff -r identical): "235 passed". Every mutant below KILLED BY NAME, behavioural reason:
- M2 (Timeline tracks CURRENT): 10 failed — timeline_or_prior[timeline-load|clear|restore|example|undo|redo] (toast
  'Read…' pass vs the moved warn), only_when_its_own_slot[timeline] (refused wrongly), never_take_the_schedule_gate
  [restore, compare-restore] (Compare's restore moved CURRENT, the Timeline's schedule refused), body_arrived[timeline].
- M2b (count skips the Timeline): 7 failed — the six timeline ids + body_arrived[timeline].
- M2c (count skips PRIOR): 8 failed — the seven prior ids + body_arrived[prior].
- M6b (risks take the gate): 2 failed — never_take_the_schedule_gate[risks, compare-risks] (429 _BUSY).
- M10 (gate at <= the cap): 1 failed — exactly_todays_cap ("refused unread: HTTP/1.0 429").
- M14 (MPP12 dropped): 3 failed — each_format…[MSProject.MPP12], exactly_those_mpxj_reads (set inequality), and the
  CompObj test (its loop now iterates the typed tuple).
- M15 (the lead's: b"\xfe\xff" dropped): 2 failed — told_by_the_bytes[xml-utf16-be-mark], mspdi_with_its_mark[be]
  (Sniffed refused "…none of them").
- M16 (B8's own placement: snapshot after the body): 3 failed — body_arrived[timeline, prior, current] (last-wins).
- M17 (ONE slot, Compare's default CURRENT, snapshotted before the form): 2 failed — body_arrived[prior] (committed)
  and [another-slot] (refused) — the distinct generations (1,1,2) at work.
- M18 (a body read with no socket timeout): 1 failed — falls_silent ("the gate stayed held").
- M19 (each read cut at the deadline — what would make the docstring false): 2 failed — falls_silent ("held 0.99 s",
  the lower bound) and the existing at_most_one_body (500, not 408).
## INCIDENT (13:39:51Z) — the builder ran ONCE in the MAIN tree (my error; reported in the return)
- My scratch-build command chained `rsync … && cd pyzcopy && …` then, after `;`, `python tools/lodestar/build_lodestar.py`.
  rsync is not installed (exit 127), so the `cd` never ran; a subagent's shell starts in the MAIN tree, and the
  relative builder path resolved THERE: it "wrote lodestar/LODESTAR.pyz (1,530,313 bytes, 59 members)" into
  /home/user/Schedule-Manipulation-Analysis-Tool-Experiment/lodestar/LODESTAR.pyz.
- VERIFIED harmless in content: the main tree is at 2e995b52 with a clean `git status`; the file's sha256 169364ae…90081
  == `git show HEAD:lodestar/LODESTAR.pyz | sha256sum` (byte-identical: the main tree's src is 2e995b52's); `find
  -newermt 13:39` finds ONLY that file (PYTHONDONTWRITEBYTECODE=1 was set: no __pycache__). Only its mtime changed.
  Nothing to restore. From here on: the copy's builder is invoked by ABSOLUTE path (it writes relative to its own
  location: ROOT = Path(__file__).parents[2]) and every cd is `cd X || exit`.
## REBUILD / 3.10 (13:4xZ)
- Scratch COPY build/B8fix/pyzcopy (cp -a of the worktree minus .git; 00_REFERENCE_INTAKE symlinked; src and tests
  diff-identical): `python <copy>/tools/lodestar/build_lodestar.py --check` -> "stale" exit 1; build -> "wrote
  lodestar/LODESTAR.pyz (1,531,306 bytes, 59 members)", sha256 10e67501…3107a7; --check -> current; the archive's
  server.py == the worktree's. Worktree archive untouched (169364ae…); the main tree's untouched by THIS run.
- Python 3.10.20 (runs/py310_window.out; probes/py310_window.py + py310_server.py, -I -B): server.py imported FROM the
  archive; a server process from the archive, the REAL route: (a) TP1 MSPDI named plan.xlsx -> 200 "Read plan.xlsx: 28
  tasks. Nothing is drawn yet…"; (b) half a schedule body to /onepager/upload, an .xlsx loaded on the Timeline
  meanwhile ("List loaded: May.xlsx"), the rest -> 200 warn "plan.xml was not loaded: the list slot changed while it
  was read…"; (c) the same to PRIOR with CURRENT changed -> 200 pass "Read plan.xml as the PRIOR schedule: 28 tasks";
  (d) a risk register -> "Risks loaded: risks.xlsx". No process left behind.
- tests/lodestar/test_lodestar_pyz.py in the WORKTREE -> "2 failed, 34 passed" = the EXPECTED lockstep reds
  (test_committed_pyz_is_byte_identical_to_a_fresh_build, test_members_are_exactly_the_allowlist_and_each_is_its_source_verbatim)
  -> REBUILD NEEDED. In the COPY with the fresh archive -> "36 passed"; test_lodestar_py310.py there
  (LODESTAR_PYTHON310=python3.10) -> "10 passed".
- Stability: the timing-sensitive new tests (+ at_most_one_body) 5 runs back to back -> "11 passed" x5 (runs/stability.out).
  The silence test's hold measured 1.91-1.92 s x5 (probes/silent_margin.py) against its bounds 1.5 < held <= 3.0.
- Worktree at the end: exactly 3 files modified (server.py, test_lodestar_intake.py, test_lodestar_server.py);
  test_lodestar_studio_api.py not needed, untouched; my own .ruff_cache (created 13:26:41Z) removed; committed archive
  untouched (169364ae…). Nothing committed; no git write.
## B8fix DONE (14:0xZ) — REBUILD NEEDED (server.py changed; member count unchanged at 59)
- Lockstep reds until the lead rebuilds: test_committed_pyz_is_byte_identical_to_a_fresh_build,
  test_members_are_exactly_the_allowlist_and_each_is_its_source_verbatim (green in the copy with a fresh build).
- FALLEN (testimony refuted): B8's docstring "up to BODY_DEADLINE_S of trickling, or TIMEOUT_S of silence" and B8's
  note "Docstring claim VERIFIED by test_at_most_one_body…" (that test measured only the trickle-to-deadline case; the
  silent case holds the gate ~BODY_DEADLINE_S + TIMEOUT_S); CONTRACT G46(g)'s "holds up to BODY_DEADLINE_S" is the same
  understatement — the lead's to amend. None of MY plan's premises fell (all attacked on the unchanged tree first).
- OPEN: the INCIDENT above (main tree's archive rewritten byte-identically, mtime only); PRE-EXISTING (B8-verify): a
  client that falls silent mid-body is answered a generic 500, not 408; the silence test is a timing pin (margins
  0.41 s / 1.09 s measured).
- Worth remembering (learned here, 13:39Z): rsync is not installed in this container, and a subagent's Bash starts in
  the MAIN tree — a relative `tools/…` path after a failed `cd` runs against the main tree.
