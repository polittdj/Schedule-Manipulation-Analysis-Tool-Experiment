# DD-F2 — FOLDER, lane DD round 2 (step 2), session 18 (lead A184). Model: Opus 5.5 (every agent Opus 5.5; Fable spent until 2026-12-17 05:00Z)
T = $B/wt/DD (detached ba09ff5), read-only. Scratch $B/scratch/DD-F2/. Outputs: $B/dd/DESIGN-DD-v3.md, $B/dd/DD-v3.patch.
## Progress
- started (date -u below). Read _COMMON-S18/S17/S16, STAGE-RULES, lanes/DD2.md, rulings A184, A183, A181, A182 WHOLE; DD-A2 notes + RETURN.
Sat Dec 12 16:23:51 UTC 2026
- 16:25Z read DESIGN-DD-v2, ATTACK-DD2, DD-v2-on-ba09ff5.patch WHOLE. Copies made (tar, 00_REFERENCE_INTAKE symlinked to T's):
  $S/proto (git init'd, DD-A2's patch applied: 9 src files M) and $S/base (pristine copy of T, for red-first runs of new tests).
- PLAN (fold): F-1 -> a 4th basis "unrecorded" (derived doc, no schedule, no digest, no status_date = a restored schedule list
  whose export did not record its status date) with words in takeaway / swap / clear; F-4 -> ONE state key dataDateStatus emitted
  ONLY when the page's document has a status date (Excel-list states byte-identical: measure the deck_studio pin stays green);
  F-2 -> re-pin vs compare=False measured; F-3 -> re-pin shape measured; W9/W10/JS prototyped; env switches removed.
- Seams found by name on T: help card 'datadate' lodestar_studio.py ~:2766 ("Leave it blank for the computer's date." — goes
  FALSE under DD: W10); JS :800 palette, :996 tour; restored predicate = RS's restored_shading shape (schedule None, no digest)
  + doc.derived; lodestar_schedule.not_held tells held/rebuilt/restored apart the same way.
- 16:29Z v3 prototype src built in $S/proto on top of DD-A2's patch (env switches removed): onepager_common
  (page_doc, page_status_date, status_unrecorded, data_date, data_date_basis 4 values, basis_words); studio (basis_words in both
  models; ONE state key dataDateStatus only when the page's doc has a status date; help card W10; _scrubber kw-only); JS palette
  :800 + tour :996 read S.dataDateStatus (node --check OK); onepager_actions (_cleared_words, _swapped_words; Title 'status'
  taken FROM the record's own key, one source); session_payload (build_payload writes the drawn slot's key only, nothing typed;
  W8 tidy, getattr); launch tile W9 (pages=(name,date,basis) per LOADED page); server _dates docstring, /launch passes pages.
  Gate on proto src: ruff check . clean, ruff format applied, mypy src 195 files clean.
- wit.py (DD-A2's probe, re-run on MY proto; clock 2026-09-01) printed (wit-proto.txt): compare default 2025-03-10; swap ->
  2025-02-07 "…now the CURRENT schedule's status date, 2025-02-07."; W6 True; typed swap 2025-01-15; record nothing typed
  {'current': '2025-03-10', 'prior': '-'} Title {'current': '2025-03-10'}; typed: no key, no Title status; mixed Excel CURRENT
  clock; Compare restore pptx|pdf|xlsx 2025-03-10 + W8, THEN SWAP -> 2026-09-01 with "Prior and current swapped. The data date is
  now the computer's date: the restored file does not record the CURRENT schedule's status date. Load the schedule itself to use
  it." (F-1 SAID); typed restore + clear -> clock + "…the restored file does not record this schedule's status date…"; record-less
  default deck -> doc.status_date 2025-02-07 (L2); Excel list clock. EXIT 0.
- 16:29Z pin battery on v3 src (unedited tests) running in background: runs/v3src/SUMMARY.txt (list1.txt, 52 files).
- 16:33Z NEW witness module in proto: tests/lodestar/test_lodestar_status_date.py (T1 x5 params, T2, T4, record-only-drawn,
  Excel CURRENT, F-1 x3 doors, typed-restore-clear, T10, T6 x6 bad values, Excel list, W9 tile, W10 help, preview). Proto test
  re-pins: deck_exports F3 (F3_STATUS + _status_taken_away + _dd_delta; NO constant changed); session_payload_schedule
  (_as_restored(..., typed=True) + positive asserts). 18 mutants generated (src-only copies under $S/mut/, each 1 occurrence):
  probe/mutants.py. Census re-created as probe/census_v3.py (DD-A2's census + the seam's own default + the default export).
- Lane R's DESIGN-R.md §7 (read): "the DATA DATE needs no bound" (measured: data date only widens within ~6 months of drawn
  data); its bound is can_draw (not drawn()), placed at the doors data ENTERS; R3/R4 serialize AFTER DD's carry-in (§9).
  So DD-A2's overlap "drawn() bound must cover status_date" is superseded by lane R's own measurement (testimony; a probe below).
- 16:35Z HYGIENE NOTE (QC-1): while the v3src battery ran (it was at test_lodestar_schedule_card.py), I edited ONE
  string in proto's lodestar_studio.py TOUR 'datadate' entry (W10 wording: "follow the date you set here … Leave it blank and
  each page starts at its schedule's status date — or …"). grep: no test under tests/ pins either the old or the new words
  (only my new witness). Files that ran after this edit saw the new words; none can be affected. Mutants regenerated after it.
- 16:42Z v3src battery (UNEDITED tests on v3 src; one pytest at a time): 51 of 52 files done. RED only:
  deck_exports 3 (F3: F-3, expected), session_payload_schedule 2 (F-2, expected), test_onepager_schedule_model.py::
  test_an_excel_lists_document_and_items_are_what_they_were 1 (NEW pin, in no earlier list: NEW_DOC lists the 2.5 fields —
  gains "status_date": None BY NAME; edited in proto). deck_studio 13 PASSED unedited (F-4 folded away). Everything else green:
  launch 5, data_date 1, restore_api 15, fallback 28, record_2_2 22, studio_api 27, lane_s_dates 39 / restore 13 / marking_doors
  100 / fail_closed 86 / marking 16, join 12, restored_shading 57, stopped 22, words 109, actions 44, schedule 28, controls 51,
  progress_page 83, card 24, review 29, surface_uid 26, change_log 6, converter_pin 58, intake 38, bounds 12, session_payload
  18, uid 41, onepager_compare 39, window 15, legend_caption 31, schedule_shapes 8, schedule_tables 15, deck_layout 23,
  progress_layout 109, progress_exports 167, pptx_roundtrip 73, web data_date 7, source 61, page 10, compare_page 18,
  dd_line_ledger 36, dd_line_render 4, deck_page 19, matching_notice 18, change_log_complete 12, server 197.
- 16:47Z v3src battery DONE: schedule_page 539 passed (the largest-pair WATCH holds). 52 files: reds ONLY F3 x3,
  session_payload_schedule x2, schedule_model x1 (all three re-pinned in proto by name).
- Witness module (25 tests) — proto: `25 passed in 52.68s`; base (pristine copy of T + the module): `23 failed, 2 passed` —
  the 2 that pass on T are the two NO-CHANGE guards (Excel CURRENT on Compare; Excel list page), named as guards, not witnesses.
  (A first run had a test bug — the legend asserted on the zipped bytes; fixed to read slide1.xml; chain restarted 16:46Z.)
- chain2 (mutants M1-M18 on the witness module; M5 on session_payload_schedule; compare=False variants CF / CF_M12 / CF_M4 vs
  M12 / M4 on sps + restore_api + deck_exports) running: runs/chain2/SUMMARY.txt.
- 16:52Z re-pins on proto: deck_exports `30 passed in 41.04s` (F3 re-pin, NO constant changed); session_payload_schedule
  `94 passed in 2.03s`. 3.10: ast.parse(feature_version=(3,10)) + compile of the 10 changed src modules under python3.10: all ok.
  bandit -q -r src on proto: exit 0. ruff check . / ruff format --check . / mypy src (195): clean (earlier).
- chain3 queued (waits for chain2): P3 schedule_model, census_v3 on proto (72 files, Java), pyz rebuilt IN THE COPY +
  test_lodestar_pyz, test_lodestar_py310, pptx_libreoffice_interop, three LODESTAR browser files.
- 17:04Z MUTANTS (runs/chain2/SUMMARY.txt; each a src-only copy, the witness module from proto): ALL 18 RED BY NAME:
  M1 8 failed (T2, T4, F-1 x3, T10, W9, preview); M2 6 (T4, G1, F-1 x3, W9); M3 20 (T1 x4 + every server test); M4 13 (T2,
  T4r, F-1 x3, T10, T6 x6, W-F6); M5 2 (T4, W-F1b) + session_payload_schedule's two re-pinned tests 2 failed; M6 5 (T4, T4r,
  F-1 x3); M7 3 (T2, T4r, T10); M8 5 (T6 x5; the int case is refused anyway); M9 4 (T4, F-1 x3); M10 4 (F-1 x3, W-F1b); M11 2
  (G1, G2); M12 1 (F-1[xlsx]); M13 6; M14 1 (preview); M15 1 (W-F1b); M16 5 (T4, F-1 x3, W9); M17 1 (W9); M18 4 (F-1 x3, W-F6).
- 17:08Z Q2 MEASURED (compare=False vs the re-pin; runs/chain2 X_*): with the field COMPARING (v3), the EXISTING
  restore_api round trip catches M4 (record drops key: `3 failed` [pptx][xlsx][pdf]) and M12 (Excel door drops it: `1 failed`
  [xlsx]); with compare=False the same file is BLIND to both (CF_M4 `15 passed`, CF_M12 `15 passed`); CF alone: sps 94, restore_api
  15. session_payload_schedule is blind to both either way (its sessions type a date / carry no status). => compare=False would
  blind every existing `==` round-trip guard; re-pin it is.
  The X deck_exports runs were INVALID (src-only copy: the test finds fixtures via schedule_forensics.__file__ -> FileNotFound);
  re-queued as chain4 with tests/ + intake symlinked into the mutant copies.
- P3 on proto (NEW_DOC + status_date): `6 passed in 0.15s`.
- 17:16Z CENSUS v3 (probe/census_v3.py on the v3 proto; DD-A2's population pop.txt: 43 MSPDI + 29 .mpp through the
  REAL upload door, converter db634566; clock 2026-12-12): `TOTAL {'files': 72, 'status': 67, 'drawn': 72, 'differ': 0,
  'shaded_clock': 8688, 'named_clock': 274, 'shaded_default': 8688, 'named_default': 274, 'K_moves':
  [('00_REFERENCE_INTAKE/mpp/Hard_File.mpp', 2, 1), ('tests/fixtures/golden/fuse_hardfile/Hard_File.mspdi.xml.gz', 2, 1)]}`;
  72 lines "| SAME"; the seam's own default (data_date, nothing typed) == the file's status date on all 67 (else the clock): no
  seam_bad key. Done-part shape counts equal under clock-typed / default / status-typed exports on every file. (DD-A2's numbers
  REPRODUCED by an independent re-run on a different tree, through the v3 seam rather than a typed date.)
- pyz rebuilt IN THE COPY: "wrote lodestar/LODESTAR.pyz (1,965,262 bytes, 59 members)".
- 17:18Z PYZ (rebuilt in the copy) `36 passed`; PY310 (LODESTAR_PYTHON310=uv 3.10.20, the copy's rebuilt archive) `11 passed`.
  INTEROP on v3 src: `2 failed, 19 passed` — test_a_schedule_fed_compare_with_a_target_and_both_switches_survives_libreoffice and
  test_mutation_a_schedule_slide_restored_without_its_driving_slack_state_is_caught: "the deck AS WRITTEN does not restore the
  session it was exported from: ['onepager_prior', 'onepager_current']" — a NEW pin P4 (in no earlier list): `_slide_of` blanks
  schedule/digest; its session TYPES 2026-03-16, so L1 records no status date. RE-PINNED in proto: `_slide_of` blanks status_date
  exactly where L1 says the record carries none (the PRIOR; every doc of a typed session); :866's assert gains status_date=None
  + positive asserts (typed, live has one, restored has none). Re-run queued after chain3 (soffice).
- 17:18Z A4 (one clock): my proto's _preview had a SECOND clock read (from DD-A2's patch: server.py:893
  `self.server.today or dt.date.today()`); folded to `made = clock = self._dates(page)[1]` (one clock again: grep shows only
  server.py:665 in LODESTAR). Edited while chain3's browser files ran (behaviour-equivalent refactor; QC-1 note): the witness
  module is re-run on the final proto below. Gate on proto: ruff check . clean; format clean (2466); mypy 195 clean; bandit 0; node ok.
- 17:28Z chain3: BR_STUDIO `80 passed`, BR_SCHED (schedule_page_browser) `162 passed`, BR_SPACE (lodestar page_space) `76 passed`
  on the v3 proto (headless shell via chrome_kwargs). chain4 (P1's teeth; tests/ + intake symlinked into the mutant copies):
  CF alone deck_exports `30 passed`; M4 `3 failed` (pptx/pdf/xlsx, "AssertionError: large-test-file-Plng Pkg" at _dd_delta);
  M7 `1 failed` [pptx]; M12 `1 failed` [xlsx]. The proxy log during 17:27-17:28 showed www.google.com refusals: I ran no
  browser then (only deck_exports pytest) — another chain's (testimony, not traced).
- 17:30Z chain5: INTEROP on pristine-T copy `21 passed` (so P4's two reds ARE DD-caused); INTEROP re-pinned on proto
  `21 passed`; W_final (after the one-clock refactor) `25 passed`; server `197 passed`; P3's re-pinned test on the T copy `1 failed`
  (red on T, green on v3). Patch regenerated: $B/dd/DD-v3.patch (git apply --check on T: clean; T status 0 lines).
- 17:31Z DESIGN-DD-v3.md written ($B/dd/DESIGN-DD-v3.md, ~500 lines; read whole after assembly, fixes applied: §8
  run-after list, §5 archive line, LAW 1 paragraph in §2, table pipe, Q5/Q5b order). DD-v3.patch (1,272 lines; src + tests; no
  pyz) applies clean to T. T untouched: git status 0 lines; no ignored __pycache__ written (every run PYTHONDONTWRITEBYTECODE=1,
  every run in a copy).
- DONE. RETURN: $B/notes/DD-F2-RETURN.md. lead_ruling_needed: none (no LAW 1 finding; R-84 (3) buildable; 11 rulings listed in
  v3 §10 with defaults, none blocking a further DESIGN step — they gate the BUILD).
- 17:31Z HYGIENE: T holds 2 IGNORED __pycache__ dirs (src/schedule_forensics/, …/reports/: cpython-310 .pyc, mtime
  16:21:26Z) — written BEFORE my start (16:23:51Z), by DD-A2's 3.10 t6 probe (its notes say it removed its .pyc at ~16:03Z;
  these are later). Not tracked, git status clean; left for the lead (I edit nothing in T).
