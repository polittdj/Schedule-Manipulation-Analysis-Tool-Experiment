# F-verify notes (independent verifier of sub-stage F) — started 12:20Z
- pristine head 254ea1f9; built = wt/F (read-only); scratch = scratch/F-verify/{pristine,built}
## Status
(in progress) setup
- import proven: PYTHONPATH=scratch/F-verify/built/src -> built/src/schedule_forensics/__init__.py (pristine likewise)
- OWNERSHIP: git -C wt/F status --short -> 8 M files, all OWNED (onepager.py, lodestar_studio.py, css, schedule_page.py, hygiene_browser, card, schedule_page test, controls). PASS
## (a) Excel world bytes — DONE 12:3xZ
- probe scratch/F-verify/probes/excel_world.py (helpers from PRISTINE tests for both runs; only src differs); 14 states
  (t one-row, one-ms, crowd400, 30, 60(Dense), 120(left-off); c Excel pairs one/crowd/60/120; mixed x4 incl sched-crowd+xl crowd)
  x pptx/xlsx/pdf (unzipped members; pdftotext + raw sha minus clock) x 2 pages + page size/subtitle sentences + /api/state.
- python probes/diff_xw.py xw_pristine.json xw_built.json -> "states 14 keys 154 diffs 14" — ALL 14 diffs are /api/state "regions"
  (page HTML: F4's no-script line / F3's data-ls-jsonly) — intended page change, no key added. Export/record bytes: 0 diffs.
- record_2_2 on built: "22 passed in 2.65s"; 11 web onepager non-browser on built: "218 passed in 42.60s"
## (b) no number moved — DONE: src.diff read whole (scratch/F-verify/src.diff): only plural/singular words + is/are; web/onepager.py untouched (not in diff -rq).
## (c) F7 — my own mutants (scratch/F-verify/mut, -k test_what_every_press_says on built test):
- V1b lane alias appended to EVERY mapping log label -> "19 failed, 12 passed" (by name: 'log label', 'PRIOR: a field removed — Swimlane (Text1)')
- V1a alias only on single-part "swimlane field chosen" label -> "31 passed" SURVIVES F7 check (walk never makes that step);
  killed by group-1 test_lodestar_schedule_actions.py::test_the_log_names_the_kind_of_a_single_field_change_and_never_a_label[lane] ("3 failed, 41 passed")
- V2 left-out name in a refusal: _TYPE_A_UID / _pair_refusal faults / mapping ValueError refusal -> each "31 passed" SURVIVES.
  Why: instrumented walk (said.txt): 525 presses, statuses Counter({303: 525}); NO schedule-action refusal is reached by the walk
  (the refusals seen in _warn logs come from state BUILDERS). V2b (pair_refusal) vs gate: schedule_page "539 passed", actions
  "1 failed" (test_with_an_excel_list_on_either_slot_a_target_is_refused_with_the_reason_and_a_clear_is_accepted — exact-sentence pin), controls/card/words pass.
- V3 field key in 303 Location (server._landing + "-"+lane) -> "19 failed, 12 passed" by name 'header location' '/onepager#lsFields-ext:188743731'
- lead mutant: built "22 failed, 9 passed"; pristine test file "505 passed" (survives there) — confirmed.
- not read by the new check: JSON door (/api/*: not pressed at all), 4xx bodies (none produced: all 303), /api/state after press
  (carries drawn names in layout/linkable/takeaway/notices by design — probe probes/json_door2.py -> jd.txt; label/toast of JSON door clean).
## (d) F1 truth — DONE: probes/f1_truth.py + f1_xl.py on c-two-days-after-change (slack {(4,True,True)}): /api/state layout ON==OFF True;
  pptx slide text ON==OFF True; pptx parts differing only customXml/item1.xml (record); xlsx differs only sheet LODESTAR rows
  'prior/current slack change' on/off; "Driving slack change" column cells all '' in ON. => "The change is not computed" TRUE.
## RED-then-GREEN (pt = pristine src + built tests)
- pt schedule_page: "7 failed, 532 passed" = F1 census [c-two-days-after-change-change-on] (1,[]); F3 walk [t-empty][c-empty][c-sched-empty-prior][c-sched-empty-current]
  (dead Choose buttons); F2 x2. F6/F7 green on pristine by design (red only under mutants).
- pt card "1 failed" [one-empty-slot]; pt controls "1 failed" mixed pair (F5 pins). grep "needs a .mpp" tests+src: none left.
- F6 mutant product LEFT_OUT_CAP=101 -> "AssertionError: the cap holds" "1 failed"; restored "1 passed".
- F8 mutant (_slack refuses ON with no target) -> new census "12 failed, 329 passed"; OLD pristine census same mutant "341 passed" (let through). ANSWERED_OTHERWISE grep: gone.
## (e) F3/F4 browser — DONE 12:36Z
- hygiene_browser on pt: "6 failed, 3 passed" (dead[timeline|compare], upload[x2], F4 line[x2]); on built "9 passed in 13.49s"
- my mutants (mut): console-view contrast #777 -> red "('schedule','timeline','console',4.05)"; data-ls-nojs removed -> red "('schedule','timeline') assert not True" (scripting ON);
  print rule '.ls-noscript-slide{display:none}' REMOVED -> "2 passed" SURVIVES — but print_probe.py shows the line is hidden in print anyway
  (ancestors visibility:hidden, printed PDF text has no line, with or without the rule): claim true, the rule is redundant (note).
- renders looked at (3): shots/f1_slack_on.png (ON line + both Hide buttons), f3_empty_timeline_nojs.png (main column no Choose button; rail Choose a file + Upload),
  f4_compare_nojs_dark.png (line under frame, readable). F4 scripting ON: line count 1, visible False.
## GATE on built copy
- schedule_page "539 passed"; card "24 passed"; controls "51 passed"; words "110 passed"; hygiene "12 passed"; actions "44 passed"; onepager_schedule_tables "15 passed"; test_lodestar_studio.py does not exist
- ruff check "All checks passed!"; format "867 files already formatted" (copy: src tests tools lodestar); mypy "no issues found in 195 source files"; bandit exit 0; node --check all ok; py3.10 compile ok
- archive rebuilt in MY copy (1,725,218 B, 59 members); pyz "36 passed" (after copying .githooks: without it 2 env reds, same on pristine); py310 "11 passed"; py3.10 probe from pyz ok
- browser: schedule_card_browser "13 passed"; studio_browser "79 passed"; schedule_page_browser "162 passed in 215.00s"
- F3 let-through gone: grep -c data-ls-pick built test file 0 (pristine 3)
- builder's final broad run (scratch/F/final.log) stalled at ~6% since 12:20Z, no pytest process seen: UNVERIFIED; I did not run the 25-min broad set either.
## VERDICT (12:46Z): PASS-WITH-ISSUES — FV-1 gap (F7 check reaches no refusal), FV-2/3/4 notes. No blocking: Excel world 0 export/record diffs; no number moved.
