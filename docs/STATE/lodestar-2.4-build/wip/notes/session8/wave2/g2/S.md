# S notes (builder of sub-stage S, script). Started 07:22Z 2026-12-05.
- worktree wt/S at 534b33c5, clean. Import proof: PYTHONPATH=$PWD/src -> .../wt/S/src/schedule_forensics/__init__.py
## In progress
- reading script / page / tests (QC-3)
## QC-3 — executed: scratch/S/p_qc3.py on the unchanged worktree
- HELD: unmapped .mpp upload answer = label "Schedule loaded: March.xml", kind "unusable" (tour fires on it today).
- HELD: /api/mapping exists server-side (200, "Schedule fields changed", kind slide); /api/target, /api/slack in ACTIONS.
- HELD: no mapping form carries an id (grep + probe: []).
- HELD: card = details[data-ls-keep][data-ls-slot]; .js [data-ls-nojs] rule exists (css:109); upload() never sets view.busy.
- FELL (partly): drop[list] is NOT red today — the Timeline takes a drop anywhere (falls back to lsDrop). Only prior/current red.
- NOTE: the census reads the WHOLE script incl. comments with SHEET_WORD patterns (the sheet / column A-F / rows skipped ...).
## Design
- focus-next: a SPACE-SEPARATED list of ids, tried in order (chip: next chip btn, lsAdd<Sfx>, lsLane<Sfx>; clear: lsTarget | lsShowSwitch lsChangeSwitch).
## Done
- page hooks in lodestar_studio.py: form ids (lsFieldsForm/lsAddForm/lsRmForm<Sfx>-hex/lsTargetForm/lsTargetClearForm/lsShowForm/lsChangeForm),
  data-ls-auto (lane/include/add selects), data-ls-nojs (lsApply, lsAddGo), data-ls-focus-next (chips, lsTargetClear). _press(more=).
- RED: pytest controls -k stable_id -> "1 failed, 50 deselected" (assert ['', '', '', ''] == ['lsAddForm',...]) on unchanged page.
- browser tests written (13 names, 20 ids) at the end of test_lodestar_studio_browser.py; `import test_lodestar_studio_schedule_controls as cc`.
- RED (unchanged script, hooks in page): -k <S tests> -> "18 failed, 2 passed" (passed: drop[list] — expected, Timeline takes a drop anywhere;
  auto_selects_button — hooks already in page: its red must be shown on a pristine 534b33c5 copy). Reasons: loads 1==0 (navigates) x4; never: swimlane chosen x3;
  extras lost; lane LANE!=AREA; toast missing; focus '' x3; drop never landed x2; tour opened; 'Second'=='First'.
  survive_a_swap red was on a test bug (compare title is not onepager_title) -> asserts _state(page)["title"] now; re-show red on pristine.
## In progress: the script
- SCRIPT DONE: API +mapping/target/slack; first value of a repeated name; queue (view.queue, enqueue/flushQueue/run/dropQueued/notSent);
  upload drops its slot's queued choices; clear/undo/redo drop theirs; auto selects (isAuto/commitAuto/autoByKey); swap keeps details/typed/focus(+focus-next chain);
  zoneOf + CARD_ZONE; maybeAutoTour on kind==="slide" (and after mapping). Mutation-test anchor retyped (+ mapping/target/slack).
- GREEN: -k <S tests + lets_forms_post> -> "21 passed, 54 deselected in 15.36s"
## Next: pristine red for auto_selects_button + survive_a_swap; 3 mutants; gate; renders; rebuild probe.
- PRISTINE RED (scratch/S/pristine = archive 534b33c5 + my 2 test files): -k "auto_selects_button or survive_a_swap" -> "2 failed"
  (is_hidden('#lsApply') False; [True, True, True, ''] == [False, True, False, '15']).
- MUTANTS (scratch/S/mut1..3): M1 API w/o slack -> live_call[slack] + without_a_submitter FAILED ("2 failed, 2 passed");
  M2 queue keeps FIRST -> latest_of_two FAILED ('ext:188743734' == 'ext:188743737'); M3 focus by id alone -> focus_stays[a-chip],[the-clear] FAILED ("2 failed, 1 passed").
## Next: gate
- GATE: ruff check . "All checks passed!"; ruff format --check . "1702 files already formatted"; mypy "Success: no issues found in 195 source files"; bandit exit 0; node --check ok.
- controls+api+surface_uid+page_hygiene+schedule_words+record_2_2 -> "241 passed in 42.79s" (tripwire green, census green).
## Next: browser files studio / frame / hygiene_browser (one at a time), then rebuild probe, renders.
- studio_browser whole file "75 passed in 66.02s"; frame_browser "49 passed in 11.13s"; page_hygiene_browser "5 passed in 7.65s".
- REBUILD (worktree only, test artifact): build_lodestar.py "wrote lodestar/LODESTAR.pyz (1,711,050 bytes, 59 members)"; test_lodestar_pyz "36 passed"; py310 "11 passed";
  3.10 std-lib probe scratch/S/p310.py from the pyz: script carries the verbs/CARD_ZONE/kind rule; page carries lsFieldsForm, lsAddForm, data-ls-auto, data-ls-nojs.
## Next: renders (scratch/S/render.py)
- RENDERS (scratch/S/shots/1..4, looked at all four): Dark Timeline unmapped, Bright Timeline unmapped, Dark three chips: no gap or misalignment where
  Apply fields / Add field stood — the selects stack evenly, the plain line follows. Dark Compare (#lsRail screenshot): the PRIOR card clean; the rail
  scrolls, so the TARGET section is NOT in the shot (UNVERIFIED visually; its forms unchanged except ids).
- UNTESTED (implemented): the "page was left" toast; the clear / undo / redo drops of queued choices (only the upload drop is tested).
- UNVERIFIED: closed select + arrow keys in Chrome/Edge on Windows/macOS.
## STATUS: DONE — returning.
- TIME: started 07:22:56Z (date -u), finished 07:37:30Z (date -u). Earlier clock marks in this file were removed (they were estimates).
