# P0 builder — RETURN (LODESTAR 2.5.0, G1, sub-stage P0)

STATUS: DONE, except the page_space must-hold run, still running at return (UNVERIFIED). Tree: $B/wt/P0 (detached at cc165f5), no commit, no src change.

## Built
Three NEW test files (nothing else changed; `git status --short` shows only these three `??`):
- tests/reports/deck_oracle.py — the deck oracle: d.1-d.17 + slide_small, slide_pair, slide_minimal;
  21 KINDS (brief's list exactly), ADVISORY_KINDS = (room_left, slide_minimal); judge/judge_all/advisories/by_kind.
- tests/reports/deck_population.py — 728 deck cases = 648 page_space + 0 D2b (getattr) + 49 deck23 (2.3 re-typed,
  digest cd724160… = 2.3's own) + 31 schedule (27 Timeline + 3 Compare + measured 54-in-6); escaping MSPDI writer;
  deck_expect / build_deck (seam by getattr, absent -> skip; `trial` None, comment names Pa).
- tests/reports/test_onepager_deck.py — 46 tests: 40 pass, 6 skip.
  Twins: 1 clean two-page Timeline twin (real layouts) + 1 clean Compare one-page twin + 30 rule-mutation twin tests
  (every one of the 21 kinds has at least one) + 2 clean-pass checks ("Alpha (continued)" real lane; real layouts).

## Red/green pairs (printed lines in scratch/P0/*.out)
- all rule bodies -> `return`: "30 failed, 10 passed, 6 skipped" (red0.out); final tree "40 passed, 6 skipped in 2.12s".
- one rule emptied at a time (20 runs): each rule reds exactly its own twin tests (red1.out).
- stub (old layout wrapped as a one-page deck), skip lines removed (stub_tests.out, 237.5 s):
  timeline 50/324 red, compare 72/324 red => 122 red, 526 green; deck23 31/49 red; schedule 25/31 red.
  Population cases red per kind: one_page_not_tried 122, slide_small 122, deck_words 114, left_off_on_deck 44,
  legend_not_page 41, task_missing 37 (== the 37 old left_off cases). 37 + 85 = 122 as JUDGE-P j1 expected.
  The five AT_THE_FLOOR: one_page_not_tried only "label 4.6, not 5.0" (+ slide_small; compare-030 also deck_words).
  Census on stub: "one page 648 byte-equal 648 five [...]" -> red (as it must be).
- F-1 GREEN on stub: "five tasks: old label 14.0 row 83.30"; red on a stub landing all pages at 5.0: "assert 5.0 == 14.0".
- digest test: seed of timeline case 100 changed -> "9122359d… == 4e5f2b5e…" red.
- skip-line guard: green with all six deleted; red for another reason text / an xfail mark / the line inside a twin.
- writer: marks through the builders' unescaped `_ext` -> ScheduleError "not well-formed" (in-test).
- One population pass through the stub: 126.3 s for 728 cases (probes/stub_run.py).

## Mutants (4, scratch copy red1, mutants.out)
M1 d.16 risk counted as milestone -> 11 red incl. clean twin and both headline_count twins.
M2 d.14 extras matched anywhere in page -> test_extras_moved_to_another_items_label_are_field_not_shown.
M3 d.12 K=1 by len(pages) alone -> test_one_of_the_five_left_at_four_point_six…, test_a_one_page_deck_that_is_not_its_old_layout….
M4 d.8 continuation by suffix -> test_a_real_swimlane_named_continued_on_page_one_is_not_a_continuation.

## Pins moved: none. Renders: none. REBUILD NEEDED: NO (no src change).
## Tripwire: test_record_2_2.py "22 passed in 2.42s".

## Gate
ruff check . -> "All checks passed!" (exit 0); ruff format --check (3 files) -> "3 files already formatted";
mypy src/ -> "Success: no issues found in 195 source files"; bandit -q -r src -> exit 0.
Must hold: test_record_2_2 "22 passed in 2.42s"; test_onepager_schedule_tables "15 passed in 9.63s";
test_onepager_page_space: STILL RUNNING when this was returned (one run started; result in scratch/P0/musthold.out) — UNVERIFIED here

## QC-3 — what fell
- The oracle's d.15 keyed drawn links by (pred, succ); a Link IS (pred, succ, kind) — 3 of the 526 fit cases
  (timeline-011/263/317, two types on one pair) were false link_wrong. Fixed; after it the 526 are green.
- The skip-line guard as first drafted required all six skip lines; Pa may only DELETE them, so it would have gone red
  at Pa's first step. Now: every skip line exact, a subset of the six, the six tests still defined, no other skip/xfail.
- Three test bugs found on first run (t1 edit a no-op; twin stripped a real "(continued)" name; SKIP_LINE constant was
  itself a skip line) and the F-1 test's day-34 date — all fixed before the red/green runs above.
- Held: the 526 / 37 / 85 / five census; 2.3's 49 cases byte-same (digest); deck seam names absent at HEAD.

## UNVERIFIED
- That the five AT_THE_FLOOR fit one page at 5.0 pt (JUDGE-P testimony; no deck seam). compare-030's old row is 6.87 pt
  at 4.6 — at 5.0 it must also clear DECK_FLOOR row 7.0 for slide_small.
- split_order / continued_mark / link_wrong cross-page behaviour on a REAL paginating seam (only the twins exercise them).
- slide_minimal (a) uses the layout's own trial (not independent; Pa wires it).

## NUMBERS / LAW 1 lines (wait for a Fable check)
- NUMBERS: d.12 census 531 / 526 / five (test_the_one_page_census_is_531_526_and_the_five, skipped at HEAD); d.16 counts.
- LAW 1: d.14 field_not_shown (own-label extras; unselected sentinel never on any page).

## Findings
- d.5 compares months/years x positions, so it forces ONE gutter (x0) for the whole deck — a lane-column width chosen per
  page would be red. For the lead to confirm that is intended.
- Schedule family extras cases (21) are red on the stub by field_not_shown: expected until D2a carries extras in.
- 2.3 cases timeline-A26-limits-widest (legend off slide) and timeline-A28-years-44 (year text on text) are page_fault red
  on the OLD seam (4 deck23 cases with page_fault) — the deck must fix them.
- ADVISORY: room_left (d.11, "full" depends on the deck's floor pitch, a judgement of packing not correctness) and
  slide_minimal (needs the layout's own trial or the one measured shape) — counted and printed, never failed; 0 on the stub.
- Lists: AT_THE_FLOOR = timeline-228-long-lanes+dense+long-tasks+risks, compare-030-long-lanes+dense+risks,
  compare-066-long-lanes+dense+long-tasks, compare-084-long-lanes+dense+renames+reordered,
  compare-282-long-lanes+dense+full-span+renames. The 49 deck idents:
  `PYTHONPATH=src:tests python -c "import reports.deck_population as dp; print([c.ident for c in dp.deck23_cases()])"`
  (timeline-A00…A28, compare-A00…A19).
