# L6-plan notes (sub-agent of the lead, session 9 / A175)
- scratch copy: $B/scratch/L6-plan/t = git archive 1807d003 (src tests tools pyproject.toml lodestar)
- import proven: PYTHONPATH=$PWD/src:$PWD/tests python -c "import schedule_forensics as s; print(s.__file__)" -> .../scratch/L6-plan/t/src/schedule_forensics/__init__.py
- MPXJ conversions: $S/xml/{Large_Test_File,Large_Test_File2,Hard_File_updated4_24_hour_calendar,Hard_File_updated3}.xml
- probe A $S/probes/stop_read.py (product reader read_mspdi + value(t,"std:Stop") + _parse_datetime): out in $S/probes/stop_read.out
  * UID 4136 LTF: 80%, start 2023-09-05 08:00, finish 2026-05-11 17:00, values std:Stop '2024-05-31T17:00:00' -> date 2024-05-31 (Finish rule -> 2026-05-11)
  * task mid: all with Stop (LTF 108 = inside 107 + stop==start 1; LTF2 92 = 91+1; 24h 4 = inside1, stop==finish 2, stop==start 1)
  * NO stop<start, NO stop>finish (by date) in the four files; summaries mid: 162/164/9/11 with Stop, 25/32/8/5 at stop==start
  * summary 100%: Stop date != Finish date in 91/117, 90/116, 19/20, 7/7 (=> 100% must draw from percent, not Stop)
  * TP1_Library_Progressed fixture: 3 mid tasks, NONE with Stop (=> no span under O3-A)
- pytest date_runs + window on unchanged copy: running in background -> $S/date_runs.out, $S/window.out
- pins on UNCHANGED copy (H=1807d003): date_runs `92 passed, 1 skipped in 114.91s`; window `15 passed in 0.32s`;
  record_2_2 `22 passed in 2.45s`; session_payload_schedule `94 passed in 2.43s`
- 648 digest: test_onepager_date_runs.py::test_switch_off_is_the_pinned_2_2_population, SWITCH_OFF_POPULATION_SHA256 = e20e78d622b7104c267a5158a81ad0d40f66dfa8b60ce5e0ecc6115910a01681 (line 1731)
- build_layout callers in src: web/onepager.py:247, :256 only; build_compare_layout: web/onepager_compare.py:243 only
- probe Z $S/probes/sched_zero.py (re-created; on H, twice identical):
  Z1 timeline zero% layout f6ea4889558fa403 pptx 78b4ba81b05128d6 pdf f6631152bf977a24
  Z2 compare no-target layout 83c54d04b71ef67a pptx c6a929362ec820ae pdf 982220c41b4022b3
  Z3 compare target-4 show-off layout 83c54d04b71ef67a pptx 71bf5f645bb1024f pdf 97ebc79a1ec1fb34
  teeth: scratch copy tm with legend "Milestone (dates)" -> Z1 layout fa47cd719f0c2b33 pptx 6e42aad7f2beeef4 pdf 0b1d9f7df491b985 (moves)
- probe B $S/probes/bar_end.py: 324 timeline layouts, distinct x0 = 7 values (112..214) => x0 is fixed by the frame solver AFTER scene():
  the D2a brief's "compute every progress_x in scene() (x0 known before packing)" FALLS. uncut bars 6446: Placed.x1 == max(x_of(f), x_of(s)+3) bitwise 6446/6446.
- probe C restore_range.py: on H percent '150' restored 150.0; '-5' -> -5.0; '1e3' -> 1000.0; '100.0001' restored; 'nan' REFUSED; 12th cell -> "wider than eleven cells"
- probe D hand_stop.py: hand task + <Stop> via str.replace reads; std:Stop text kept; _parse_datetime(.).date(); stored 150/-5 -> 100.0/0.0 (live percent always in 0..100)
  uid 4 at 50% with Stop 3/6 08:00 on its finish day -> Stop date == Finish date (whole bar under the date rule)
- pins that move with a 12th values cell: test_session_payload_schedule.py::test_a_row_is_padded_to_its_width_and_a_longer_one_refused ("eleven" -> "twelve")
- schedule_model pin: test_onepager_schedule_model.py::test_an_excel_lists_document_and_items_are_what_they_were (NEW_ITEM gains "stop": None)
- compare_json: json.dumps over the real SSI pair (test_onepager_schedule_tables.py::test_the_comparison_as_plain_data_dumps_whole_with_each_slack_a_float) -> CompareRow.current_stop (a date) MUST be isoformat'ed in compare_json
- 2.4.0 (bb33bd23) FORMATS=(1, 2): refuses a format-4 record by name whatever its cells. ab48e3ec test build: VALUES_WIDTH 11 -> refuses every new JSON record row (12 cells)
- probe E ssi_stop.py: committed tests/fixtures/golden/ssi_uid152/Large_Test_File.mspdi.xml.gz (via _ssi()): 2125 items, 269 in progress, 269 with a Stop;
  UID 4136 80.0 2023-09-05..2026-05-11 Stop 2024-05-31T17:00:00 -> 2024-05-31 (leveled: 83.0, ..2026-05-06, same Stop) => real-data witness in-suite, no Java needed
- H code == ab48e3ec code (git diff --stat ab48e3ec 1807d003 -- src tests tools lodestar pyproject.toml: empty); 254ea1f9..ab48e3ec changed onepager.py (30 lines), lodestar_studio.py, .css
- archive members (tools/lodestar/build_lodestar.py): onepager_compare, schedule_read, schedule_slack, session_payload, web/onepager, web/onepager_compare, web/lodestar_schedule (+ onepager) => REBUILD NEEDED
- DESIGN decided: date-first ONE COMPUTATION: done_through(start, finish, milestone, percent, stop, window) -> date|None (scene + draw), progress_x(through, finish, x, drawn)
- in progress: writing $B/plan9/REVISION-D2a-L6.md and $B/plan9/briefs/D2a-r2.md
- probe F proto_through.py (prototype of done_through/progress_x over H's own layouts): all None-iff-None, in (x0,x1], ==x1 for Stop==Finish/100%; window Stop-before-edge -> None. out: $S/probes/proto_through.out
- DONE: $B/plan9/REVISION-D2a-L6.md written. NEXT: $B/plan9/briefs/D2a-r2.md
- DONE: $B/plan9/briefs/D2a-r2.md written (stand-alone). Status: complete; handback next.
- UNVERIFIED: painters/oracle under Stop; Stop at start-of-day semantics; non-MS-Project MSPDI Stop; whole regression set; py3.10 of new fns (not built)
