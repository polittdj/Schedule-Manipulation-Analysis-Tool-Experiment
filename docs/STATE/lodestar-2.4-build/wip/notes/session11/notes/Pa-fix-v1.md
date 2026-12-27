# Pa-fix-v1 notes (A177, G2 round 2 fixer for Pa)
Worktree $B/wt/Pa @ e3c2e81 (printed). Scratch $B/scratch/Pa-fix-v1/.
Defects from Pa-v1-RETURN: (1) words census 4 failed (R-10); (2) V6 DECK_LADDER values unpinned; (3) V10 deck_lanes as sum of page lanes survives.
## Log
- 13:20 import proven: wt/Pa/src/schedule_forensics/__init__.py. Pre-fix snapshot $S/pre (cp of wt src/tests).
- Defect 1 re-run in wt: words census `-x` stops at control :1257 "Extra items in the right set: 'reports.onepager.build_layout.draw'". typed.py: carried-TABLE [_timeline.draw, slides_note, _compare, _compare.draw]; TABLE-carried [build_layout.draw, build_compare_layout, build_compare_layout.draw]; literals same as HEAD's (', row ' / 'a row lies wholly outside the window'); slides_note ['every row of the list','every compared row'] asks_helper False. REAL.
- slides_note on a schedule pair (sched_pairs.py): `schedule-compare-120-tasks K 3 schedule schedule ['This comparison needs 3 slides … every compared row is drawn once.']` -> R-10's product clause: answer through words().
- Defects 2, 3: new tests test_the_deck_ladder_and_floor_are_the_planned_sizes / test_a_continued_swimlane_is_counted_once (pass on pre: guards on correct code). Mutants: V6 range(11,28) -> `FAILED …planned_sizes 1 failed, 1 passed` ; V10 sum of page lanes -> `FAILED …counted_once 1 failed, 1 passed` (Tall alone: pages 2, lanes per page [1, 1]).
- k_slides (schedule pair "every compared task") on pre: `FAILED …test_the_k_slides_sentence 1 failed, 2 passed` (got "every compared row").
- PRODUCT FIX (R-10 product clause): `slides_note(k, said: Words, compare=False)` — compare -> f"every compared {said.row}"; schedule -> "every flagged task"; list -> "every row of the list". `_Engine.what: str` -> `said: Words`, `compare: bool`; Timeline passes words(derived), False; Compare doc.said, True. GREEN: k_slides/counted_once/planned_sizes `3 passed, 20 deselected in 4.69s`.
- AST (ast_r10.py, HEAD M vs wt): build_layout.draw->_timeline.draw verbatim False first differ at 10 (late= vs pick=); build_compare_layout.draw->_compare.draw False at 10; build_compare_layout->_compare False at 0. So NO verbatim carry: all typed as NEW functions by the census's classes.
- TABLE: -build_layout.draw/-build_compare_layout/-build_compare_layout.draw; +_timeline.draw HELPER; +_compare "plain: an internal error's message" (HEAD's class for the same raise); +_compare.draw HELPER; +slides_note "never: handed a count and the words…" (HEAD precedent empty_head/status_label; NOT HELPER: no census session draws a deck, so a HELPER entry is red 'never reached'). typed.py after: carried-TABLE [] TABLE-carried [].
- words census: before `4 failed, 106 passed` (Pa-v1) -> after `1 failed, 110 passed in 29.29s`; the one: control :1265 literal set names 'reports.onepager.build_layout.draw' (outside TABLE) -> OWNS-CHANGE REQUESTED.
- GATE so far: ruff "All checks passed!"; format "1851 files already formatted"; mypy "no issues found in 195 source files"; bandit exit 0.
- test_onepager_deck_layout.py whole: `23 passed in 241.30s` (21 + 2 new). record_2_2 tripwire `22 passed in 2.25s`.
- py3.10 probe (3.10.20, wt src): schedule pair "every compared task"; list pair "every compared row"; schedule "every flagged task"; list "every row of the list"; Tall 150 -> 3 pages, deck_lanes 1.
- IN PROGRESS: test_onepager_deck.py whole (expect exactly the 3 R-1 reds). NEXT: pyz lockstep (expected red), RETURN.
- test_onepager_deck.py whole: `3 failed, 45 passed in 369.15s` (uptime load 0.93 -> 1.99): compare-pair, 2_3s, schedule — R-1's EXPECTED three. reds.py census (reds.out) identical to Pa-v1's: slide_pair 1 (compare-264); off_slide 1+1 (A26/A17); text_on_text 41/35 (A28/A19); dates_not_once 46. No other fault.
- pyz lockstep: `2 failed, 34 passed` (byte_identical, members verbatim) -> REBUILD NEEDED.
- DONE. RETURN written.
