# P2-fix notes (started 09:32Z)
- worktree wt/P2 at 2a4c032f, builder's uncommitted work present (studio.py, css, words, controls, NEW card + card_browser, pyz).
- import proven: PYTHONPATH=wt/P2/src -> .../wt/P2/src/schedule_forensics/__init__.py
- defects: P2V-1 (M4 guard), P2V-2 (M12 labels), P2V-3 (M7 article), P2V-4 (picker/target mismatch; lead to rule -> I build option (a), a line beside the picker)
## progress
- REPRODUCED all four (09:40Z). copies scratch/P2-fix/{m4,m7,m12} (cp of wt src+tests; mutated by P2-verify/probes/mutate.py); probes run `cd <copy>/tests/lodestar; PYTHONPATH=<copy>/src:<copy>/tests:. python P2-verify/probes/<p>.py`
  - P2V-1 partial.py: m4 "take forms: [{'slot': 'current', 'lane': '', 'include': '', 'extra1': ''}]"; wt "take forms: []"
  - P2V-2 m12.py: m12 "... extra fields: Phase (Text2)"; wt "... extra fields: ZQXCURPHASEQZX (Text2)"
  - P2V-3 m12.py: m7 "a 11-hour | a 18-hour | an 8-hour"; wt "an 11-hour | an 18-hour | an 8-hour"
  - P2V-4 ssi152.py on wt: "selected option in picker: [] | first option: 5538"; "Target: Unique ID 152 — QJ29ZvAvtEjBcpqH"
- P2V-4 plan: option (a) — a line beside the picker, UID only: "The target, Unique ID N, is not one of these tasks." (no empty option kept, per brief); lead may prefer (b).
- TESTS WRITTEN (card file): P2V-1 into test_take_fields_is_not_offered_where_this_file_lacks_the_fields (partly chosen card); P2V-2 into test_a_schedule_that_waits_..._one_press (waiting file's Text2 alias ZQXWAITPHASEQZX via new _aliased); P2V-3 NEW test_a_day_length_takes_an_where_its_number_is_said_with_a_vowel; P2V-4 NEW test_a_target_outside_the_selected_tasks_is_said_beside_the_picker[7|5]
- RED: wt (before picker fix) card file "2 failed, 22 passed in 5.83s" (both OUTSIDE ids, line 414 the OUTSIDE assert)
- MUTANTS (copies with new card file): m4 "3 failed, 21 passed" (::test_take_fields_is_not_offered... + 2 OUTSIDE); m7 "3 failed, 21 passed" (::test_a_day_length_takes_an... + 2 OUTSIDE); m12 "4 failed, 20 passed" (::..._one_press[prior],[current] + 2 OUTSIDE)
## next: the picker line in _target_picker, then green, then gate
- FIX P2V-4 in lodestar_studio._target_picker (+ _PICK_OUTSIDE). GREEN: card file "24 passed in 6.14s"; SSI probe on wt: "line: ['The target, Unique ID 152, is not one of these tasks.']" (picker still first option 5538, no empty option)
## next: gate (must-hold files one at a time), ruff/format/mypy/bandit, rebuild pyz in wt, pyz + py310 tests
- GATE: controls "51 passed in 7.29s"; census "110 passed in 33.33s"; must-hold 7 (tripwire incl.) "140 passed in 12.36s"; card_browser+hygiene_browser+frame_browser "67 passed in 24.49s"; studio_browser "79 passed in 66.34s"; ruff "All checks passed!"; format "1710 files already formatted"; mypy "Success: no issues found in 195 source files"; bandit exit 0
## next: rebuild pyz in wt; pyz test; py310 test; 3.10 probe of the line
- REBUILT in wt: "wrote lodestar/LODESTAR.pyz (1,722,910 bytes, 59 members)"; pyz "36 passed in 13.93s"; py310 "11 passed in 13.19s"; 3.10 probe from archive: day hours ['an 8-hour','an 11-hour','an 18-hour','a 7.5-hour'], picker line outside True / in-list False / none False
- UNVERIFIED: no browser render of the new line (no budget); AA of the new line rests on the existing ls-fine class (card_browser AA sweep green, but its population may not include a target outside the items).
- DONE 09:5xZ. files: src/schedule_forensics/web/lodestar_studio.py, tests/lodestar/test_lodestar_schedule_card.py, lodestar/LODESTAR.pyz (test artifact)
