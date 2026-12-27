# B8-verify — independent adversarial verification of stage B8 (session 6, 2026-12-04)

Worktree under test: /tmp/claude-0/s/860729141718/scratchpad/wt/B8 (detached at bc5728d4, NOT edited by me).
Pristine: /tmp/claude-0/s/860729141718/scratchpad/wt/pristine (clean, bc5728d4).
Scratch (mutants, probes): /tmp/claude-0/s/860729141718/scratchpad/build/B8-verify/
Builder notes + return = TESTIMONY. Everything below re-run by me.

## Progress log (written as I go)
- read COMMON-S6, brief B8, plan section B8 + ownership table, builder notes; diffed the worktree.
- IMPORT PROOF: `PYTHONPATH=wt/B8/src python -c "import schedule_forensics as s, ...intake as i, ...server as sv; print(...)"` ->
  wt/B8/src/schedule_forensics/__init__.py, wt/B8/src/.../lodestar/intake.py, wt/B8/src/.../lodestar/server.py.
  `PYTHONPATH=wt/pristine/src` -> wt/pristine/src/schedule_forensics/__init__.py, and `import ...lodestar.intake` ->
  ModuleNotFoundError. No PYTHONPATH -> the MAIN tree (the editable-install trap is real).

## Check (1) — every changed file is B8's (plan §1 "Files owned")
- `git -C wt/B8 status --short` (+ `--ignored`): M server.py, M web/lodestar_actions.py, M tests/lodestar/test_lodestar_pyz.py,
  M tests/lodestar/test_lodestar_server.py, M tests/lodestar/test_lodestar_studio_api.py, M tools/lodestar/build_lodestar.py,
  ?? lodestar/intake.py, ?? tests/lodestar/test_lodestar_intake.py; ignored: .mypy_cache/ .ruff_cache/ __pycache__ only.
  lodestar/LODESTAR.pyz NOT modified (not in status).
- Every one is in B8's column: server.py+test_server (own), intake.py+test_intake (own, NEW), lodestar_actions.py +
  test_studio_api (own: perform's upload branch; the one upload test), build_lodestar.py (own: build only),
  test_lodestar_pyz.py (own: census). NONE outside the table.
- Within-file scope: build_lodestar.py = MODULES +1 line (+comment) only; test_pyz = MEMBERS +1, its comment, `== 59`, the
  count test renamed 58->59 only; test_studio_api = one hunk inside test_uploads_with_accept_json_answer_the_state_and_are_logged
  only; lodestar_actions = imports + perform's `schedule=` kw + 2 branches in the upload branch + NEW `_schedule_loaded`.
  The `/quit` branch of server.py: awk-extracted 13 lines from pristine (:713) and B8 (:851) -> `diff` IDENTICAL.
  lodestar_schedule.py and test_pptx_libreoffice_interop.py: untouched (generation lives on the server).
  RESULT (1): PASS — no file outside B8's ownership.

## Check (2) — the stage's test files GREEN on wt/B8/src (Java 17+ present: no skip; `-rs` listed none)
- `cd wt/B8 && PYTHONPATH=wt/B8/src python -u -m pytest tests/lodestar/test_lodestar_intake.py -q -p no:cacheprovider` -> "23 passed in 0.70s"
- `... tests/lodestar/test_lodestar_server.py -q -p no:cacheprovider -rs` -> "145 passed in 27.94s" (23+145 = the builder's 168)
- `... studio_api restore_api review_findings lodestar_schedule web/test_onepager_page web/test_monolith_split_contract
  ai/test_txlog_law1 reports/test_record_2_2` -> "278 passed in 35.84s"
- `... tests/lodestar/test_lodestar_pyz.py -rf` -> "3 failed, 33 passed in 13.43s": FAILED exactly the 3 lockstep tests
  test_committed_pyz_is_byte_identical_to_a_fresh_build, test_members_are_exactly_the_allowlist_and_each_is_its_source_verbatim,
  test_the_archive_holds_exactly_59_members_… (EXPECTED: archive not rebuilt; re-checked with a scratch build below).

## Check (3) — the same files RED on the PRISTINE src (PYTHONPATH=wt/pristine/src, tests from wt/B8)
- `... -m pytest tests/lodestar/test_lodestar_server.py -q -p no:cacheprovider -rf --tb=line` -> "39 failed, 106 passed in 66.43s"
  (out: B8-verify/red_server_pristine.out). Every NEW test red, each for a behavioural reason:
  * each_route_own_cap[6 ids] + past_the_body_cap_in_the_frame[6] + in_json[6]: pristine says "List not loaded — … 20 MB cap."
    on all six routes (risks/restore wrong kind; list wrong cap: {'error': 'Li… 20 MB'} != {'error': 'Li… 64 MB'}, 'Ri…', 'Sl…').
  * no_route: "/nope/upload: the server waited for the body of no route".
  * second_schedule / xlsx_beside / slot_moved[load,clear,swap,restore,example,undo,redo]: "the .mpp never reached the converter".
  * error_500: "assert (200 == 500)"; reader_refuses_frees_the_gate: "assert False" (read as an .xlsx);
    unmapped: "assert (200 == 200 and None is not None)" (refused "bad zip"); mpp_xml_over_cap: page lacks the bridge's sentence;
    REAL Large_Test_File.mpp: toast "Could not read that file: not a valid .xlsx file (bad zip)" (Java present: it RAN).
  * at_most_one_body: AttributeError 'LodestarServer' has no 'gate' (non-behavioural; the behavioural red is my mutant M4 below).
  * oversized_declared[5 rows]: AttributeError SCHEDULE_BODY_CAP (the pin's own new assert; list rows also behavioural: 20 MB cap).
  Moved pins that stay GREEN on pristine (as they should: the claim did not change): list_just_over_the_cap[timeline,compare],
  byte_exact[nasty], mutation_naive_multipart_split, mutation_deaf_to_accept, mutation_read_first_body.
- `... tests/lodestar/test_lodestar_studio_api.py -rf --tb=line` -> "1 failed, 26 passed": test_uploads_with_accept_json_…:
  'Could not re…ile (bad zip)' == 'notes.xlsx w…none of them.' (behavioural).
- `... tests/lodestar/test_lodestar_intake.py` -> "1 error in 0.12s": ImportError cannot import name 'intake' (collection only:
  a behavioural red for this file is shown below with a pristine-dispatch stub, and by my mutants).
- BEHAVIOURAL red for the intake file: a scratch copy of the PRISTINE src (B8-verify/pristine_dispatch/src) plus an
  intake.py stub carrying B8's sentences but TODAY's dispatch (every list upload -> the .xlsx path: sniff() == WORKBOOK)
  and the brief's red-first twin for the CompObj (a raw byte search). `PYTHONPATH=B8-verify/pristine_dispatch/src pytest
  tests/lodestar/test_lodestar_intake.py -rf --tb=line` -> "20 failed, 3 passed in 1.17s" (red_intake_pristine_dispatch.out):
  kinds[mpp,xml,xml-utf8-mark,xml-utf16-mark,xml-utf32-mark,utf16-no-mark,old-excel,excel-95,password,doc,ole2-damaged,text,empty]
  each "(<id>, Sniffed(kind='workbook'…))"; utf16_no_mark[le,be] at :302 (its first half — the reader READS it and loses
  "Café" — PASSED on the pristine reader: H1 reproduced); old_excel/password; compobj ("doc"); 29-of-29 red on
  "Project2.mpp" under the raw-search twin; read_whatever_name; in_memory. GREEN under the stub (correctly): kinds[xlsx],
  kinds[pdf], test_a_pdf_on_a_list_slot_still_points_at_restore (today's path already points a PDF at Restore — its red is
  the "%PDF- forgotten" mutant). RESULT (3): PASS — every new test red by name, for the right reason.

## Independent oracles (QC-2: the builder's P1/P2 premises re-derived, not re-read)
- MPXJ jar (wt/B8/tools/mpxj/lib/mpxj-16.2.0.jar), `unzip org/mpxj/mpp/MPPReader.class CompObj.class` + `javap -c -p -constants`:
  FILE_CLASS_MAP's <clinit> puts EXACTLY 11 keys: MSProject.MPP9/MPT9/GLOBAL9 (MPP9Reader), MPP8/MPT8 (MPP8Reader),
  MPP12/MPT12/GLOBAL12, MPP14/MPT14/GLOBAL14 — == intake.READABLE_PROGIDS. read(): root.getEntry("\u0001CompObj") ->
  new CompObj(...) -> getFileFormat() -> FILE_CLASS_MAP.get(format) (exact) -> null => MPXJException. CompObj(InputStream):
  skip 28; readInt; app = String(bytes,0,len-1); app.equals("Microsoft Project 4.0") -> MPP4; else readInt; if len>0
  format = String(bytes,0,len-1). intake.file_format mirrors it (bytes vs default-charset String: same for ASCII keys).
- olefile 0.47 (third-party MS-CFB reader, in a SCRATCH venv B8-verify/venv, never the repo) + my own MPXJ-style CompObj parse:
  `PYTHONPATH=wt/B8/src B8-verify/venv/bin/python probes/oracle_compobj.py wt/B8` -> "files=29 agree=29 raw_search_finds=25
  formats=[b'MSProject.MPP14']" — intake's root-entry names == olefile's root listing and its format == the oracle's, on 29/29.
- FUZZ (never an exception, brief task 1): `probes/fuzz_sniff.py wt/B8 20000 7` (random byte/word overwrites in header,
  FAT/DIFAT, directory, mini-FAT of real .mpp; truncations) -> "cases 20000 raised 0"; max sniff 0.0017 s; outcomes
  12406 mpp / 7008 damaged / 404 none-of-them / 178 not-a-project / 4 xml.

## Check (4) — mutants of my own (B8-verify/probes/mutants.json, made by probes/mutant.py into B8-verify/mut/<id>/src,
## run by probes/run_mutants.sh: ONE pytest process per mutant over the B8 gate's 10 files, tests from wt/B8)
- HARNESS ARTIFACT (not a kill): tests/ai/test_txlog_law1.py::test_the_table_was_written_against_the_declared_runtime_dependencies
  and ::test_mutation_a_new_runtime_dependency_reddens_the_table_check read <package root>/../pyproject.toml — absent from a
  mutant root at first: "FileNotFoundError … mut/M2_timeline_tracks_current/pyproject.toml". pyproject.toml symlinked into
  every mutant root from then on; those 2 ids are excluded from every verdict below (control run below proves it).
- M2_timeline_tracks_current (server._slot_of: the Timeline's upload tracks "current", not "onepager") ->
  "2 failed, 444 passed" — the 2 = the txlog pyproject ARTIFACT only. SURVIVED every B8 test.
- M2b_count_skips_timeline (server._count never moves the "onepager" slot's generation) -> "446 passed". SURVIVED.
  grep of tests/: `_SLOT_MOVED` appears ONCE (test_lodestar_server.py:2126, where="the CURRENT slot"); "the list slot"
  (the Timeline's sentence) and "the PRIOR slot" appear in NO test. All 7 slot-moved ids drop the .mpp on Compare CURRENT.
- M10_gate_threshold_le (`UPLOAD_BODY_CAP < declared` -> `<=`: a body of EXACTLY today's cap gated before its read) ->
  "446 passed". SURVIVED (boundary unpinned: every gate test uses UPLOAD_BODY_CAP + 1; nothing sends exactly the cap).
- M1_risks_says_list (`_NOT_DONE["risks"]` -> "List not loaded": today's wrong kind, G46 d) -> "6 failed, 440 passed": KILLED by
  name — in_the_frame[risks,compare-risks], in_json[risks,compare-risks], each_route_own_cap[risks,compare-risks]
  ("{'error': 'Li… 20 MB cap.'} == {'error': 'Ri… 20 MB cap.'}"; frame shows "List not loaded — …").
- M3_task_count_minus_one (`count = len(read.tasks) - 1` in _schedule_loaded: the sentence's carried count) ->
  "2 failed, 444 passed": KILLED by name — test_a_schedule_dropped_on_a_list_slot_is_held_unmapped_and_says_what_to_choose
  (toast text) and test_a_real_mpp_through_the_real_route_is_an_unmapped_schedule_of_2126_tasks (REAL Java conversion).
- M4_no_gate_before_read (the before-the-read gate for a list body over today's cap removed: `if False:`) ->
  "1 failed, 445 passed": KILLED by name — test_at_most_one_body_over_todays_cap_is_held_at_a_time ("the first big body
  never took the gate", :2026). This is the BEHAVIOURAL red that the pristine run (AttributeError) could not give.
- M5_digest_of_the_xml (intake.read stashes the converted XML; server signs `digest(LAST_XML)` instead of `digest(data)` —
  the G36 rule "the digest is over the UPLOADED bytes, never the XML of a .mpp") -> "1 failed, 445 passed": KILLED by name —
  test_a_real_mpp_through_the_real_route_is_an_unmapped_schedule_of_2126_tasks (:2199) with the RIGHT reason: the REAL Java
  conversion ran (2126 == 2126 held) and the digest differed: '90aa5d4e…16e24b9b98ab83' (mutant) vs '96ceb7d1…53bca2b62dae2'
  (sha256 of the uploaded .mpp bytes). MPXJ discovery through the symlinked tools/ worked — not a harness artifact.
- M6_risks_restore_take_the_gate (risks/restore uploads try the one-schedule gate after the sniff and 429 when it is held —
  the brief's "risks/restore never take it") -> "1 failed, 445 passed": KILLED by name —
  test_a_result_whose_slot_changed_meanwhile_is_refused_never_committed[restore] ("assert 429 == 303": the restore dropped
  while the .mpp conversion is held must be served, the mutant refuses it). Only [restore] carries this pin — see M6b.

## Check (7) part 1 — the brief's pins, by AST diff of tests/lodestar/test_lodestar_server.py (pristine vs B8)
- python3 ast diff (function source segments incl. decorators): pristine 51 tests, B8 62 (+11 new), REMOVED: [] ;
  B7's 8 Quit tests ALL byte-identical ("same": test_quit_answers_then_stops_serve_forever,
  test_cross_site_quit_is_refused_and_the_server_keeps_running, test_mutation_quit_without_shutdown_leaves_the_server_running,
  test_a_quit_in_this_process_does_not_stop_a_later_tests_conversion, test_quits_stopped_page_carries_the_marking…,
  test_the_stopped_page_names_a_folder_still_on_disk…, test_a_stopped_page_that_names_folders_escapes_them…,
  test_mutation_a_stopped_page_that_links_a_stylesheet_is_caught).
- CHANGED = exactly the brief's "Pins that MOVE" (+ helper _too_large_page): oversized_declared_body, list_just_over_the_cap,
  past_the_body_cap_in_the_frame, …_in_json, mutation_an_upload_cap_deaf_to_accept, mutation_a_read_first_body,
  reaches_the_route_byte_exact, mutation_a_naive_multipart_split. No pin outside that list was touched.
- Unchanged by git diff --stat (check 1): test_lodestar_restore_api.py, test_lodestar_review_findings.py,
  tests/web/test_onepager_page.py, tests/reports/test_record_2_2.py (MUST HOLD files not edited).
- M7_identity_not_generation (the slot check compares the slot's document IDENTITY seen before the read with the one at
  commit, instead of the generation: an ABA after load+undo) -> "1 failed, 445 passed": KILLED by name —
  test_a_result_whose_slot_changed_meanwhile_is_refused_never_committed[undo] (:2127, toast {'text': 'Rea…', 'status': 'pass'}
  != {'text': 'pla…', 'status': 'warn'}: the mutant committed the schedule last-wins over a load+undo).
- M8_pdf_forgotten (sniff: `%PDF-` no longer sent down today's path) -> "3 failed, 443 passed": KILLED by name —
  test_the_kind_is_told_by_the_bytes_never_the_name[pdf] (Sniffed(kind='refused', "…none of them.")),
  test_a_pdf_on_a_list_slot_still_points_at_restore ('refused' == 'workbook'), and the MUST-HOLD
  tests/lodestar/test_lodestar_restore_api.py::test_an_export_dropped_on_a_list_slot_is_refused_and_points_at_restore
  (the brief's "%PDF- forgotten → the restore-API pin red": reproduced independently).
- M9_book_forgotten (`_OLD_EXCEL_STREAMS` loses "book": an Excel 95 file is no longer named as an old Excel) ->
  "2 failed, 444 passed": KILLED by name — test_the_kind_is_told_by_the_bytes_never_the_name[excel-95] and
  test_an_old_excel_file_and_a_password_protected_one_are_named ('…XML Format).' — the not-a-project sentence — vs
  '…and load that.', the old-Excel sentence).

## REMAINING (written 2026-12-04 ~12:03Z so a successor can resume)
- batch still running: M11, M12, M13 (bw3a3ppfx; results -> mut/SUMMARY.txt). Then, ONE at a time, via probes/run_mutants.sh:
  M2c_count_skips_prior, M6b_risks_takes_the_gate (only the risk register tries the gate), M14_progid_mpp12_dropped
  (READABLE_PROGIDS loses MSProject.MPP12 — the test loops over the set itself, a self-referential oracle).
- M0 control: tests/ai/test_txlog_law1.py with PYTHONPATH=mut/M0_control_unmutated/src, no pyproject link (expect the 2
  FileNotFoundError), then with the link (expect green) -> proves the artifact.
- probes: slot_gen_probe.py (timeline/prior on wt/B8 vs M2/M2b/M2c), nowrite_probe.py under strace, gate_hold_probe.py,
  v4 done (below), py310_probe.py from pyzcopy, then checks (5)(6)(7-rest).
- v4 probe (probes/v4_probe.py; MS-CFB VERSION 4, 4,096-byte sectors — none of the 29 tracked .mpp is v4): my own v4
  writer, each container first ACCEPTED by olefile 0.47 (independent reader: sector=4096, root lists the streams), then
  intake.sniff: v4 MPP14 small CompObj -> mpp OK; v4 MPT12 big CompObj -> mpp OK; v4 Word -> refused "Office compound"
  OK; v4 xls -> refused old Excel OK; v4 encrypted -> refused password OK; v3 control -> mpp OK. 6/6 as specified.
- M11_commit_not_counted (`_commit`'s `finally: self._count(before)` -> `pass`: an upload's committed replacement
  never moves its slot's generation) -> "2 failed, 444 passed": KILLED by name —
  slot_changed_meanwhile[load] and [restore] (toast {'text': 'Rea…','status':'pass'} != {'text':'pla…','status':'warn'}:
  the schedule committed last-wins over an .xlsx load / a restore made meanwhile).
- M12_same_digest_same_doc (_schedule_loaded reuses the slot's document when its digest equals the upload's: the same
  file dropped twice is NOT a new document — H5 c) -> "1 failed, 445 passed": KILLED by name —
  test_a_schedule_dropped_on_a_list_slot_is_held_unmapped_and_says_what_to_choose (:2153 "… is not OnePagerDoc(…)":
  the second drop of 'Plan B.xlsx' must be a NEW object).
- Worktree state (git --no-optional-locks status --porcelain, read-only): exactly the builder's 8 files (6 M, 2 ??) and
  nothing else; my runs add only gitignored __pycache__ (from here on PYTHONDONTWRITEBYTECODE=1). Nothing of mine in wt/B8.
- M13_list_413_says_20 (a list route's 413 sentence computed from today's 20 MB cap) -> "6 failed, 440 passed": KILLED by
  name — past_the_body_cap_in_the_frame[timeline,compare], …_in_json[timeline,compare],
  each_route_own_cap[timeline,compare] ("List not loaded — the upload is over the 20 MB cap." vs "… 64 MB cap.").
- FIRST BATCH DONE (bw3a3ppfx exit 0): KILLED by name, right reason: M1 M3 M4 M5 M6 M7 M8 M9 M11 M12 M13 (11).
  SURVIVED: M2, M2b (Timeline slot generation), M10 (gate boundary) — follow-ups below.

## Slot-generation coverage gap — REPRODUCED (probes/slot_gen_probe.py; a slow fake converter, the REAL route + server)
cmd: cd wt/B8 && PYTHONPATH=<src> python probes/slot_gen_probe.py wt/B8 <timeline|prior> <example|clear|load|undo>
- wt/B8 (correct): all 8 (timeline|prior × example|clear|load|undo): replaced_meanwhile=True schedule_committed_over_it=False
  toast "plan.mpp was not loaded: the list slot changed while it was read…" / "…the PRIOR slot changed…".
- M2_timeline_tracks_current, M2b_count_skips_timeline (timeline × example|load|undo) and M2c_count_skips_prior
  (prior × example|load|undo): schedule_committed_over_it=True, toast "Read plan.mpp: 28 tasks. …" /
  "Read plan.mpp as the PRIOR schedule: 28 tasks. …" — the schedule COMMITTED LAST-WINS over the change (G31, G46 f
  violated) while M2 and M2b pass all 446 B8 gate tests (M2c run below). The 7 slot_moved ids drop the .mpp on CURRENT
  only; "the list slot" and "the PRIOR slot" sentences are asserted by NO test.
- probes/preview_gen_probe.py (wt/B8): /api/preview with example=True on an EMPTY Timeline and an EMPTY Compare, and with
  today+window on a loaded one -> generations {'onepager':0|1,'prior':0,'current':0} UNCHANGED, doc_replaced=False
  (G31-20: a preview commits nothing). A committed /api/example moves onepager 0 -> 1 (doc replaced); /api/title moves
  nothing (no replacement). PASS. (Its undo/redo undid the TITLE, not a document: no move, consistent.)
- probes/gate_hold_probe.py (wt/B8; scaled BODY_DEADLINE_S=1.0, handler socket timeout 2 s; a list body over today's cap):
  "trickle to the deadline -> gate held 1.01 s, HTTP/1.0 408" (matches the docstring/test) ; "trickle 0.9 s then silent
  -> gate held 2.81 s, HTTP/1.0 500". The gate's worst case is ~BODY_DEADLINE_S + TIMEOUT_S (a recv begun just before the
  deadline blocks a full socket timeout): production 60 + 30 = ~90 s, not "up to BODY_DEADLINE_S … or TIMEOUT_S" as the
  docstring (server.py:18-23) reads. NIT (doc precision), reproduced.
- probes/silent_body_probe.py: the 500 (not 408) for a client that goes silent mid-body is PRE-EXISTING — pristine:
  "declared 1,000,000: answered after 2.80 s: HTTP/1.0 500"; wt/B8 identical (1,000,000 and 21,037,057). Not B8's.
- M10 boundary REPRODUCED (probes/boundary_probe.py: an .xlsx list on Compare CURRENT padded to an exact body size, sent
  while the Timeline's .mpp holds the gate; socket-level, so "refused UNREAD" = answered before a body byte was sent):
  wt/B8: cap-1 (21,037,055 B) -> read: 200 'CURRENT list loaded'; cap exactly (21,037,056 B) -> read: 200 'CURRENT list loaded'.
  M10:   cap-1 -> read: 200 'CURRENT list loaded'; cap exactly -> refused UNREAD: HTTP/1.0 429 'Schedule not loaded — another
  schedule is being read…'. The code is right (a body WITHIN today's inclusive cap is read as today); no test pins the
  boundary (every gate test sends UPLOAD_BODY_CAP + 1) — the mutant passes all 446. LOW (boundary byte).
- Kernel-level no-write oracle (independent of the tests' tmp_path/no_converter fixtures):
  cmd: PYTHONPATH=wt/B8/src strace -f -qq -e trace=execve,openat,open,creat,mkdir,mkdirat,unlink,unlinkat,rename*,access*
       python -B probes/nowrite_probe.py wt/B8  (intake.take on xml, xml+UTF-8 mark, .doc-shaped ProgID, MPP15 ProgID,
       a cut OLE2, UTF-16 no mark, text, empty — between two access() markers)
  -> outcomes xml/xml-mark: ('xml', 28 tasks); doc/MPP15: refused "Office compound…"; cut: refused "begins as an Office…";
     utf16: refused "XML written as UTF-16…"; text/empty: refused "…a list slot takes an Ex…";
     syscalls between the markers: 2 (the markers themselves); write-mode open/creat/mkdir/unlink/rename/execve: 0
     (190 openat before the marker prove the trace works). "Nothing written, no JVM" HOLDS at the kernel.

## Check (6) — the gate, in wt/B8 (no cache written into the worktree)
- `ruff check . --no-cache` (ruff 0.16.9, WHOLE tree) -> exit=0 "All checks passed!"
- `ruff format --check . --no-cache` -> exit=0 "1563 files already formatted"
- `PYTHONPATH=wt/B8/src python -m mypy src/ --cache-dir B8-verify/mypy_cache` -> exit=0 "Success: no issues found in 195
  source files" (194 + intake.py)
- `bandit -q -r src` (1.9.4) -> exit=0 (only pre-existing nosec WARNINGs on web/system.py:185-186; none in B8's files)
- M2c_count_skips_prior (`_count` never moves the "prior" slot's generation) -> "446 passed in 65.18s": SURVIVED (exit 0).
  With the probe above: M2c commits last-wins on PRIOR (example/load/undo) while every B8 gate test stays green.

## Check (9) — operator flags
- COMMON-S6: G38 G39 G41 G49 G50 ruled "take the defaults"; G51 ruled (a) task 0 left out by select() — built by ITS OWN
  stage; G35 "keep 2 decimals". B8's diff (server.py, lodestar_actions.py, intake.py) touches no select()/left-out/
  target/slack/duration/decimal logic: the schedule lands UNMAPPED (FieldMapping(), zero items) — nothing for any flag is
  built; nothing unsafe. OBSERVATION for the lead (not a B8 defect; the brief specifies 2,126): the read sentence's count
  is len(read.tasks) and INCLUDES the project summary UID 0 (M5's assertion output shows SchedTask(uid=0, id=0,
  name='USA OTB Master IMS') as the first of the 2126) — when G51 lands, rule whether "Read …: 2,126 tasks" stays as read.
- H7 (BaseException on a request thread): builder's testimony (h7_probe.py under setsid: KeyboardInterrupt on MainThread
  only) NOT re-executed by me; consistent with the code (LodestarServer is a ThreadingHTTPServer, daemon_threads=True;
  CPython runs signal handlers on the main thread only; bridge _remove re-raises only what reached ITS thread) — testimony.
- M6b_risks_takes_the_gate (ONLY the risk register's routes try the gate after the read: 429 while a schedule is read)
  -> "446 passed in 65.29s": SURVIVED (exit 0). The brief's "The risks and restore routes never take it" is pinned for
  restore only (slot_moved[restore]); no test drops a risk register while a schedule converts.
  probes/risks_gate_probe.py on wt/B8: "/onepager-compare/risks/upload while a schedule converts -> 200 'Loaded 1 risk(s)
  from risks.xlsx …'"; restore -> 200 (its own refusal of a non-export). (M6b run below.)
- probes/progid_probe.py (oracle independent of intake.READABLE_PROGIDS: the 11 keys of MPXJ's MPPReader.FILE_CLASS_MAP
  read by javap earlier, typed literally; containers from the test file's own cfb()/compobj() writer):
  wt/B8 -> "11/11 MPXJ ProgIDs sniff as mpp; refused: []".
- M14_progid_mpp12_dropped (READABLE_PROGIDS loses b"MSProject.MPP12" — Project 2007's format) -> "446 passed in 66.67s":
  SURVIVED (exit 0). The only test over the set, test_lodestar_intake.py:363 `for fmt in sorted(intake.READABLE_PROGIDS)`,
  iterates the set UNDER TEST (self-referential oracle, QC-1); MPP14 is the only literal ProgID any test pins.
  Behaviour: probes/progid_probe.py — wt/B8 "11/11 … refused: []"; M14 "10/11 MPXJ ProgIDs sniff as mpp; refused:
  [('MSProject.MPP12', 'refused', 'plan.mpp was not loaded: it is an Office compound file (as a…')]" — every Project 2007
  .mpp would be refused as "not a project" with the whole gate green.
- M6b behaviour: probes/risks_gate_probe.py on M6b -> "/onepager-compare/risks/upload while a schedule converts -> 429
  'Schedule not loaded — another schedule is being read right now…'" (wt/B8: 200 'Loaded 1 risk(s)…').
- SECOND BATCH: M2c, M6b, M14 all SURVIVED (446 passed each). TOTAL own mutants 17: 11 killed by name, 6 survived
  (M2, M2b, M2c, M6b, M10, M14) — every survivor's behaviour change reproduced by a probe above; B8's code is right in each.

## OBSERVATION (reproduced; the lead rules) — when the slot's generation is snapshotted
probes/upload_window_probe.py on wt/B8: client A sends HALF of a schedule (MSPDI) body to the Timeline; client B loads an
.xlsx on the Timeline (committed: "B's .xlsx committed meanwhile: True gen {'onepager': 1, …}"); A sends the rest ->
"A's schedule: HTTP/1.0 200 OK | toast: Read plan.xml: 28 tasks…" and "A committed over B (last-wins): True".
Cause: server.py `_upload_route` takes `seen = srv.generations[slot]` (:611) AFTER `self._upload()` + sniff, so a
replacement committed while the BODY arrives is not "meanwhile". On loopback the window is the upload time (sub-second);
a trickling client stretches it to BODY_DEADLINE_S(+TIMEOUT_S). Whether G31's "changed while it was read" covers the
body's arrival is a ruling (the gate sentence says the gate covers "the multipart parse, conversion and XML parse").
Moving the snapshot before `self._upload()` would cover it.
- M0 control (an UNMUTATED copy of wt/B8/src): tests/ai/test_txlog_law1.py WITHOUT the pyproject link -> "2 failed, 61
  passed in 7.77s" (FileNotFoundError …/M0_control_unmutated/pyproject.toml: the two ids named above); WITH the link ->
  "63 passed in 7.36s". The txlog reds in M2's run were the harness artifact, proven.

## Check (5) — TRIPWIRE
- `cd wt/B8 && PYTHONPATH=wt/B8/src python -m pytest tests/reports/test_record_2_2.py -q -p no:cacheprovider` -> "22 passed
  in 2.72s". GREEN (also green inside every mutant batch run: it is one of the 10 files).

## Check (7) part 2 — MUST HOLD, by node id (-v), wt/B8
- restore_api::test_an_export_dropped_on_a_list_slot_is_refused_and_points_at_restore PASSED;
  review_findings::test_ls04_a_plain_browser_upload_still_parses_through_the_rebuilt_header PASSED; B7's 8 Quit tests
  (9 ids) PASSED; tests/web/test_onepager_page.py (POLARIS² Excel-only: carries the "Could not read that file" pin; the
  shared door onepager_actions.py:198/621 unchanged) all PASSED -> "21 passed in 7.08s".
- tests/lodestar/test_lodestar_mpp_bridge.py (B7's file, once, wt/B8) -> "253 passed in 55.19s" (0 skipped: Java present).
- tests/lodestar/test_lodestar_pyz.py in B8-verify/pyzcopy (full copy of wt/B8 minus .git; src/tests/builder diff-identical
  to wt/B8; fresh archive: `build_lodestar.py --check` -> "lodestar/LODESTAR.pyz is current (1,515,153 bytes)", exit 0;
  59 members incl. schedule_forensics/lodestar/intake.py; sha256 29725a8e…4042136 = the builder's scratch build) ->
  "36 passed in 14.64s". In wt/B8 the same file is "3 failed, 33 passed" (check 2): the 3 lockstep reds are the stale
  committed archive ONLY -> REBUILD NEEDED (confirmed).

## Check (8) — Python 3.10, std-lib probe FROM THE FRESH ARCHIVE (pyzcopy/lodestar/LODESTAR.pyz, sha256 29725a8e…)
cmd: python3.10 -I -B probes/py310_probe.py pyzcopy/lodestar/LODESTAR.pyz pyzcopy probes/py310_server.py  (3.10.20)
- intake.py, server.py, lodestar_actions.py imported FROM the archive. sniff under a wrong name: xlsx->workbook,
  pdf->workbook, mpp->mpp, xml->xml, xml+UTF-8 mark->xml, UTF-16 mark->xml, UTF-16 LE/BE no mark->refused "XML written as
  UTF-16 with no byte-or…", .doc ProgID->refused "Office compound file (as a .doc, .", cut OLE2->refused "begins as an
  Office compound file", text/empty->refused "a list slot takes an Excel list (.xlsx), a …". take(xml) 28 tasks.
- a server process started from the archive, the REAL routes: XML named Plan.xlsx -> 200 "Read Plan.xlsx: 28 tasks.
  Nothing is drawn yet: …" (pass); .doc-shaped as Memo.mpp -> 200 warn, refused by name; /nope/upload declaring 5 MiB ->
  "HTTP/1.0 404" at once (unread); 6 list bodies of UPLOAD_BODY_CAP+1 at once -> #1 held, #2-#6 "429" at once, unread:
  3 application/json + 2 text/html (the frame) — "in the frame and in JSON"; REAL Jacked Up Schedule 1.mpp via Java on
  PRIOR -> 200 in 1.2 s "Read Jacked.mpp as the PRIOR schedule: 16 tasks …".
- MEASUREMENT re-run (builder's testimony: 2.4 s, RSS 32->315 (+283)->181 MiB): the real 22,970,660 B XML -> 200 in 2.3 s;
  RSS before 36 MiB, peak 323 MiB (+287), after 151 MiB; "Read Large_Test_File.xml: 2,126 tasks". AGREES (after-RSS differs
  by GC timing). The 64 MiB XML / 64 MiB padded .mpp figures (+811 / +901 MiB) are builder testimony, not re-run by me.

## VERDICT: PASS-WITH-ISSUES
The build's BEHAVIOUR held every attack (kinds by bytes incl. CFB v4 + 20,000-case fuzz, MPXJ-equal ProgIDs, caps per
route, 404 unread, the gate, generations on all three slots, unmapped doc + sentence + digest of the uploaded bytes,
kernel-level no-write, 3.10, MUST-HOLD pins, tripwire, ruff/format/mypy/bandit). DEFECTS are in the tests' teeth: 6 of my
17 mutants SURVIVED (M2, M2b, M2c: Timeline/PRIOR generation; M6b: risks takes the gate; M14: ProgID allowlist; M10: the
gate boundary), each behaviour change reproduced above. Plus a docstring nit (gate worst case ~deadline + timeout) and an
OBSERVATION for a ruling (generation snapshot after the body's arrival). REBUILD NEEDED (confirmed: 36 passed fresh).
