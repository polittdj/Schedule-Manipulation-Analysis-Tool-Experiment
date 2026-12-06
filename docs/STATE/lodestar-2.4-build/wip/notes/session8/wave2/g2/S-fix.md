# S-fix notes (fixer of S). Started 07:48Z.
- Defects: SV-1 (choice queued during undo/swap in flight lands on the replaced/moved schedule), SV-2 (no test pins queue order).
## Status: reading
- Import proven: PYTHONPATH=<copy>/src -> scratch/S-fix/repro/src/schedule_forensics/__init__.py (copy of wt/S, 534b33c5 + builder's work).
- REPRODUCED SV-1 in scratch/S-fix/repro (verifier probe): "UNDO PROBE ... posts ['/api/undo', '/api/mapping'] toasts [...'Fields chosen for the schedule...']", "SWAP PROBE ... posts ['/api/swap', '/api/mapping']" -> "2 failed, 1 passed in 5.42s" (the 1 passed = ORDER probe on built: ['Slide title changed', 'Swimlane field chosen', 'A field added']).
- Plan SV-1: view.moving per-slot in-flight count, marked on SEND of undo/redo (all), clear/example (page's slots), swap (prior,current), upload (its slot); unmarked when its answer lands (ok/refused/failed). Submit listener: a schedule form whose slotsOf() hits a marked slot -> notSent (one toast, slot+action, no field) and nothing queued/sent.
- TESTS ADDED (wt/S tests/lodestar/test_lodestar_studio_browser.py, before `class _NoDoc`): DROPPED_IN_FLIGHT, _hold_upload,
  test_a_choice_made_while_its_slots_schedule_is_replaced_is_dropped_with_a_word[undo|swap|upload],
  test_queued_choices_on_two_forms_are_sent_in_the_order_they_were_first_made.
- RED on wt/S before the fix: -k "replaced_is_dropped" -> "3 failed, 76 deselected in 14.60s" (undo/swap: toast missing, 'Fields chosen...' shown;
  upload: "never: the upload" — debug in scratch/S-fix/repro: choice sent at once, server then refused May.xml "the list slot changed while it was read").
- order test on built: passes (as verifier's probe); its red is under the unshift mutant (to run).
- FIX (wt/S lodestar_studio.js): view.moving; moves(action,page) / hold(m) / letGo(m) / movingWhy(slots); act() holds on send, lets go on every answer;
  upload() the same; submit listener: a form whose slotsOf() is held -> notSent toast, nothing sent/queued. node --check OK.
- GREEN wt/S: -k "replaced_is_dropped or first_made or queued_before_an_upload or in_flight_is_not_lost or latest_of_two" -> "7 passed, 72 deselected in 7.66s"
- MUTANTS (scratch/S-fix/mut, js restored, cmp OK): unshift -> "1 failed, 3 passed" (FAILED ::test_queued_choices_on_two_forms_are_sent_in_the_order_they_were_first_made);
  submit check removed -> "3 failed, 76 deselected" (all three [undo|swap|upload]).
## Next: gate (ruff/format/mypy/bandit, controls+api+uid+hygiene, studio_browser, frame_browser, hygiene_browser, schedule_words, record_2_2), rebuild pyz + pyz/py310 tests.
## GATE on wt/S (done)
- ruff check . "All checks passed!"; ruff format --check . "1702 files already formatted"; mypy "Success: no issues found in 195 source files"; bandit exit 0; node --check OK.
- controls+api+surface_uid+page_hygiene "116 passed in 13.03s"; schedule_words "103 passed in 27.05s"; record_2_2 "22 passed in 2.67s".
- studio_browser "79 passed in 67.76s"; frame_browser "49 passed in 11.69s"; hygiene_browser "5 passed in 7.79s".
- build_lodestar.py "wrote lodestar/LODESTAR.pyz (1,712,431 bytes, 59 members)"; pyz "36 passed in 15.41s"; py310 "11 passed in 13.39s"; 3.10 -I probe: archive member == src script True, 'movingWhy' True.
- UNVERIFIED: the in-flight hold for redo, clear and example (same code path as undo/swap; no browser test of those three).
## STATUS: DONE
