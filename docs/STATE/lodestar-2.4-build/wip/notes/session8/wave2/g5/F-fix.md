# F-fix notes (fixer of sub-stage F) — started (see date below)
- defect: FV-1 [gap] F7 check reads no refusal of a schedule action (all 525 presses 303, no JSON door, no 4xx).
## Status
(in progress) reading the F7 test + verifier probes
Sat Dec  5 12:47:01 UTC 2026
## FV-1 REPRODUCED (12:5xZ)
- scratch copy $B/scratch/F-fix/m (tar of wt/F src tests tools pyproject lodestar); import proven (m/src and wt/F/src).
- mutant script $B/scratch/F-fix/mut_pair.py <copy>: _pair_refusal's faults sentence + " Left out: <first left_out_named name>."
- dbg_v2.py under mutant: "msg: A driving-slack target needs a schedule in both slots: the PRIOR slot holds nothing. Left out: ZQXLEFTOUTQZX."
- F7 test under mutant: "31 passed, 508 deselected in 7.43s"  => gap reproduced.
- PLAN: add to F7 test a hand-made refused-bodies sweep (_REFUSED_BODIES) over the same 31 states, through the form route (compare
  target/slack/mapping; timeline mapping) AND /api/<verb>; read JSON label, toast.text, banner.text, _MESSAGE_ATTRS, headers, 4xx body.
## FV-1 FIX written (12:49Z) — tests/lodestar/test_lodestar_schedule_page.py only
- _HANDMADE / _ALWAYS_REFUSED / _handmade() / _answered() / _refused_by() + a second sweep inside
  ::test_what_every_press_says_names_no_field_and_no_task (form route AND /api/<verb>; JSON label/toast/banner; 4xx body; status<500;
  the 3 always-refused bodies asserted refused in every state).
- GREEN wt: "31 passed, 508 deselected in 14.68s"
- RED (m, _pair_refusal mutant): "5 failed, 26 passed" [c-sched-empty-prior|current, c-sched-excel-prior|current, c-mixed-held];
  E: ('form target', "{'target': '3'}", 'onepager_compare_msg', '... the PRIOR slot holds nothing. Left out: ZQXLEFTOUTQZX.', ['ZQXLEFTOUTQZX'])
- more mutants (m; driver $B/scratch/F-fix/mut_more.py <copy> uid|valerr|nofield), each restored after:
  uid (_TYPE_A_UID + left-out name): "16 failed, 15 passed"; hits read on BOTH doors: ('api target', "{'target': ''}", 'json toast'/'json banner') and 'form target' onepager_compare_msg
  valerr (mapping ValueError refusal + name): "19 failed, 12 passed" E: ('form mapping', "{'lane': 'ext:1'}", 'onepager_msg', '... ZQXLEFTOUTQZX')
  nofield (_NO_FIELD refusal -> Outcome(None): teeth of the always-refused check): "25 failed, 6 passed" E: [('form','mapping',{},303),('api','mapping',{},200)]
## next: gate (ruff/format/mypy/bandit, schedule_page whole, must-hold files)
## GATE (12:55Z, wt/F, one process each)
- ruff check . "All checks passed!"; ruff format --check . "1717 files already formatted"; mypy src "no issues found in 195 source files"; bandit exit 0
- schedule_page "539 passed in 54.97s"; schedule_page_browser collect-only "162 tests collected" (imports _HAND, LISTS_LEFT_OUT, PAGE_ONLY — unchanged)
- actions 44 / card 24 / controls 51 / words 110 / hygiene 12 / record_2_2 22 / onepager_schedule_tables 15 passed; 11 web onepager non-browser "218 passed"
- changed: ONLY tests/lodestar/test_lodestar_schedule_page.py (not an archive member) -> no rebuild from this fix (builder's REBUILD NEEDED stands)
- UNVERIFIED: browser files not re-run (test-only change, no imported name changed); 25-min broad run not run.
## STATUS: FV-1 FIXED. DONE.
