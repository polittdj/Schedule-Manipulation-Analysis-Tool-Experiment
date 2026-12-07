# D2b-builder notes (A177 G2), started 08:46Z 2026-12-06
- worktree /tmp/claude-0/s/730620968065/scratchpad/build/wt/D2b rev-parse HEAD = e3c2e81acdb3383ee8969e3be67e1aa71640152a; status clean.
- import proven: /tmp/claude-0/s/730620968065/scratchpad/build/wt/D2b/src/schedule_forensics/__init__.py
- read: _COMMON-R2.txt whole, LEAD-RULINGS-A176 whole, D2b.md whole, COMMON-S8, STAGE-RULES, PLAN-R whole.
## in progress: QC-3 anchors
## QC-3 (on the UNCHANGED worktree e3c2e81; probes copied to $B/scratch/D2b-builder/probes, run `cd wt && PYTHONPATH=wt/src:wt/tests python -u probe`)
- anchors by name found: scene item loop (`extra = str((_get(p,"impact") or _get(p,"delta") if risk else _get(p,"delta")) or "")`), _Builder.text/glyph, _sweep, judge, faults, FAULT_KINDS (38), ITEM_KINDS, Expect(lanes, items, title), _get; painters dom_scene/unplaced/LODESTAR_ROLES/POLARIS_ROLES/SYMBOL_CLASSES; population Case/timeline_cases/compare_cases/build/expect (schedule_cases 0).
- P2 proto.py: 21 slides `rule-bad []`; `SSI windowed alone: layouts 3600 shown 3353 rule-bad 0`; SSI current timeline whole items 40 shaded 4 rule-bad 0. SURVIVED.
- P3 mut.py: ge red ['corner','wd-k-2-of-3-on-the-first-day','wd-k-1-of-3-on-the-first-day','wd-k-2-of-4-on-the-first-day']; points red ['corner','wd-k-2-of-3-on-the-first-day']; nofloor red [] (26 slides). SURVIVED.
- P4 floor.py: `day_pt 1.0919 ... width 3.0000 done_part 0.5 progress_x 114.5919 a+0.5*3 114.5919 a+0.5*2days 114.1837`; nofloor `rule-bad [(0, 'Activity 1', 114.18372703412074, 114.59186351706036)]`. SURVIVED.
- P5 slack.py: 12 SLACK cases regex-bad [], faults-with-slack-in-box {}; slackssi `runs 783 regex-miss 0 with was 782 was+change!=now 0`, `targets 1`. SURVIVED.
- P7 past.py: 3 UIDs (5505, 4616, 1489) each side shaded past data date, faults {}. SURVIVED.
- P8 cand.py: extras/target-255/target-1000/ssi-compare-window (items 40 shaded 5 left_off 837)/ssi-timeline-window (left_off 829) all faults {}. s1.py: S1 parts ('1',0.428571,60,219.3548),('2',0.75,70,407.2258),('3',0.5,20,568.2581),('4',1.0,100,809.8065), rest None; today_x 112.0 / 353.548; faults {}. SURVIVED.
- GA-D2b-01 s4.py: window 3/16-3/24 past-the-window `progress_x 944.0 ==x1 True`. SURVIVED.
- GA-D2b-03 t3.py: `brief line: ValueError 1256 item(s) lie wholly outside the window`; kept 869 left_off 829 shaded 5. SURVIVED.
- GA-D2b-04 summ.py: 20 drawn summary UIDs (literal as briefed), in progress 17, zero 3, complete 0, part/x/progress 0. SURVIVED.
- GA-D2b-13 read: `_whose_label_faults` `shapes = [g for g in sc.glyphs if g.owner.startswith("item:")]` no kind filter -> done glyphs appended right AFTER the bar glyph.
- FELL (A12, new): brief S7 copies D2a's `_task(1, ..., tag=MARKS)`: task 1's SELECTED Stage then reads `S1<b>&"'` == the LAW-1 sentinel. probe s7.py: `task1 tag '&lt;b&gt;...' sentinel found in 1 ['Activity 1 · Stage (Text3) S1<b>&"\' · Phase (Text2) P1<b>&"\'']`; untagged task 1: `found in 0`. BUILD CHANGE: S7 puts MARKS on task 2 (the milestone) only; the sentinel goes in task 3's Owner.
- FELL (A15, new): brief's crossing twin "on a C2 item whose neighbour starts just past its label": probe geo.py — C2 change draws ONE item per row (rows 0..3, nothing beside any label). C1 row 0 holds uid 1 (label at 347.3) and milestone uid 5 (x 615.2, label 630.6). BUILD CHANGE: the crossing twin plants the 59-char run on C1 uid 1.
- A16 inside label over a span: probe inside.py — S4 inside-the-window (window-inside-the-window): `inside True x 112.0..944.0 px 481.8 label_x 162.3`. Used for the sweep-skip test.
- RED 1 (population absent): `pytest tests/reports/test_onepager_page_space.py -k 'schedule or ssi_cases'` -> `1 error in 1.13s` (AttributeError: ... no attribute 'schedule_cases')
- RED 2 (no Expect.summaries): same command -> `64 failed, 111 deselected in 13.68s`, every one `TypeError: Expect.__init__() got an unexpected keyword argument 'summaries'` (31 cases x 2 + 2).
- GREEN 2 (Expect.summaries added, NO rule yet): `64 passed, 111 deselected in 16.07s` — HEAD's oracle already finds the 31 schedule layouts clean (P8), and the hand parts / LAW-1 / SSI summaries hold.
- RED 3 (new test_onepager_progress_oracle.py on the oracle with only Expect.summaries): `pytest tests/reports/test_onepager_progress_oracle.py -q` -> `23 failed, 3 passed in 1.21s`; every red names the missing kind (`assert set() == {'progress_x'}`, `'progress_field' in set()`, `AttributeError ... PROGRESS_FAULT_KINDS`, done glyph count 0, ...). The 3 green are PINS whose teeth are mutants: test_shading_past_the_data_date_is_no_fault[x2] (M6), test_the_hand_corner_is_judged_clean_in_whole_days (M2).
- renamed (E501, no noqa): progress_legend twin = `test_legend_a_shaded_bar_with_no_entry_and_an_entry_with_nothing_shaded_are_named`.
## in progress: oracle rules (scene done glyphs + slack in box + _progress_faults + docstring)

## GREEN (after _progress_faults wired into judge)
- `tests/reports/test_onepager_progress_oracle.py`: `26 passed in 1.09s` (RED3 was `23 failed, 3 passed`).
- `tests/reports/test_onepager_page_space.py`: `187 passed in 70.46s` (HEAD 111 in ~61s; +62 schedule-case params, +2 schedule tests, +12 `test_no_slide_of_the_population_has_this_fault[{timeline,compare}-<6 new kinds>]`).

## MUTANTS / TEETH (scratch `scratch/D2b-builder/mut/<name>` = cp of worktree src+tests, edit by `mut/apply.py`, run by `mut/run.sh`:
## progress-oracle file + page-space `-k "progress or schedule_case or ssi_cases or unselected or left_out"`, 96 selected)
- M1 no floor (`(x1 - x0), a)`): 2 failed — `test_progress_x_a_span_ignoring_the_floor_is_named`, `test_every_schedule_case_is_clean[s2-floor]`.
- M2 cut `k < cut`: 9 failed — sliver[timeline], sliver[compare], `test_the_hand_corner_is_judged_clean_in_whole_days`, is_clean[s3-k-2-of-3-on-the-first-day-{timeline,compare}], [s3-k-1-of-3-…-{t,c}], [s3-k-2-of-4-on-the-first-day-{t,c}].
- M3 `k = int(exact*days)`: 2 failed — is_clean[s3-k-2-of-6-rounds-down-a-day-past-the-first-day-{timeline,compare}].
- M4 regex accepts `-`: 1 failed — `test_slack_text_an_ascii_minus_is_named`.
- M5 box ignores slack: 2 failed — `test_slack_text_a_slack_run_that_crosses_the_next_item_is_named`, `test_a_painter_that_drops_the_slack_run_is_named_by_dom_scene`.
- M6 rule px > today_x: 33 failed incl. `test_shading_past_the_data_date_is_no_fault[s1-data-date-3-1]`, `[s1-data-date-3-10]`, is_clean[s1-data-date-3-10] (and every c2 / SSI case: shading past the data date is common).
- T-parts (S1 UID 1 0.428571 -> 0.571429): 2 failed — carries_its_hand_worked_done_parts[s1-data-date-3-1], [s1-data-date-3-10].
- T-pop (`out[:27]`): 56 failed — every schedule test incl. the LAW-1 test and the SSI summaries test (the `>= 28` asserts).
- T-law1: first try FELL (my scratch used "ext:Text4"; the field id is ext:188743740 -> Refused, 4 red for the wrong reason). Fixed: 1 failed — `test_no_schedule_case_carries_an_unselected_value_or_a_left_out_name`: `('s7-extras', [('S1<b>&"\'', 'Activity 3 · Stage (Text3) S3 · Owner (Text4) S1<b>&"\'')])` — sentinel ALONE (other Owners "plain-owner-N").

## DONE — dependents (one at a time): deck 42 passed 6 skipped (Pa's skips), date_run_rules 52, date_runs 92 +1 env skip, painters 100, legend_caption 31, label_drop 25, label_ghost 32, layout_rules 36, log_counts 13, progress_layout 99, tripwire test_record_2_2 22 passed in 2.22s.
proto.py re-run (probes/proto-after.txt): 21 rows `rule-bad []`, `SSI windowed alone: layouts 3600 shown 3353 rule-bad 0`.
Gate: ruff All checks passed; format 1851 already formatted; mypy Success 195; bandit exit 0. RETURN written.
