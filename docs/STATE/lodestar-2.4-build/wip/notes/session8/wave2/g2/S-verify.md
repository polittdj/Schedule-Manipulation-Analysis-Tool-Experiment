# S-verify notes (independent verifier of S). Started 07:38Z.
- Ownership: wt/S status = LODESTAR.pyz, lodestar_studio.py, lodestar_studio.js, test_lodestar_studio_browser.py, test_lodestar_studio_schedule_controls.py — all owned. HEAD 534b33c5.
- Copies: scratch/S-verify/built (cp of wt/S), pristine (archive 534b33c5). Import proven in both.
## RED/GREEN (done)
- pristine (archive 534b33c5 + builder's 2 test files), -k <14 S names>: "19 failed, 1 passed, 55 deselected in 64.70s" (pass = drop[list], as builder said).
- built same -k: "20 passed, 55 deselected in 15.77s".
- controls -k stable_id on pristine: "1 failed, 50 deselected" (assert ['', '', '', ''] == ['lsAddForm',...]).
## Reading (QC): undo/redo/clear dropQueued fire only when !busy (act returns early while busy) -> queue empty then, except clear run FROM the queue.
  Suspected gap: a choice made WHILE an undo / swap is in flight is queued and sent after it lands -> onto the state the undo restored. Probe next.
## PROBE (done) scratch/S-verify/probes/test_zz_sverify_probe.py (copied into built/tests/lodestar), "2 failed in 3.83s":
- UNDO: Timeline March.xml lane ext:188743731, then May.xml loaded (A1 keeps fields); /api/undo held; Ctrl+Z; select #lsLane PHASE on May.xml's card; release ->
  "UNDO PROBE before ('May.xml', 'ext:188743731') after ('March.xml', 'ext:188743734') posts ['/api/undo', '/api/mapping'] toasts ['Undid: Schedule loaded: May.xml', 'Fields chosen for the schedule: ...']"
  => a choice made on May.xml landed on March.xml, no word. (pristine: dropped silently.)
- SWAP: pair, /api/swap held, click swap, select #lsLanePrior PHASE on March.xml's card -> "lanes {'April.xml': 'ext:188743734', 'March.xml': 'ext:188743731'}" => landed on April.xml.
## Next: mutants M1..M9 in scratch/S-verify/mut
## MUTANTS (done; scratch/S-verify/mut, js restored after each, cmp OK)
- M1 details not restored -> survive_a_swap FAILED. M2 typed not restored -> survive_a_swap FAILED. M3 upload no dropQueued -> queued_before_an_upload FAILED.
- M4 keyboard commits each change -> arrow_keys[blur],[enter] FAILED. M5 CARD_ZONE prior/current swapped -> drop[prior],[current] FAILED.
- M6 tour on st.label -> tour_opens_over_the_first_slide FAILED. M7 last value -> repeated_field_name FAILED. M8 focus never by id -> focus_stays_on_a_switch FAILED.
- M9 SURVIVED: enqueue unshift (newest form first) -> "3 passed" on in_flight/latest_of_two/queued_before_upload.
  Probe test_probe_queue_order_two_forms: built "ORDER PROBE ['Slide title changed', 'Swimlane field chosen', 'A field added']" 1 passed;
  M9 "ORDER PROBE ['Slide title changed', 'A field added', 'Swimlane field chosen']" 1 failed. -> gap (log/undo order), test missing.
## Next: gate on built (probe file removed first)
## GATE on built (done)
- ruff check . "All checks passed!"; ruff format --check . "862 files already formatted" (copy holds src/tests/tools/lodestar only); mypy "Success: no issues found in 195 source files"; bandit exit 0; node --check OK.
- controls+api+surface_uid+page_hygiene "116 passed"; schedule_words "103 passed"; record_2_2 (tripwire) "22 passed".
- studio_browser "75 passed in 66.67s"; frame_browser "49 passed"; hygiene_browser "5 passed".
- build_lodestar.py "wrote lodestar/LODESTAR.pyz (1,711,050 bytes, 59 members)" (cmp = builder's); pyz "36 passed" (after copying .githooks into the copy: without it 2 env failures FileNotFoundError .githooks/pre-commit); py310 "11 passed"; 3.10 -I member check True/True.
## RENDERS (3 looked at): js-on three chips: no gap where Apply/Add field stood; js-off: both buttons shown; Compare target section (the builder's unseen one): clean.
## Note: act() returns early while busy BEFORE the undo/redo dropQueued line -> that drop only runs when !busy, when the queue is empty (dead in practice). Untested by the builder too.
## STATUS: DONE, returning PASS-WITH-ISSUES.
