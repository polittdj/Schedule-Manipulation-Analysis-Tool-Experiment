# R34-FIX1 RETURN — R-193 on R34-V1's findings (tests + text only; src CODE untouched)

Session 20 (lead A186), 2026-12-18. T = $B/wt/R34 (0b4dac7 + the R3 + R4 build), now + this fix. Nothing committed or
pushed; LODESTAR.pyz not rebuilt (REBUILD NEEDED stands; the X1 comment is in a file the archive carries).
Patch of T (whole, vs 0b4dac7): $B/patches/R34-FIX1-on-0b4dac7.patch (replaces R34-on-0b4dac7.patch as "T").
Instruments: $B/scratch/R34-FIX1.{mutants,door,edge,dump,probe2,probe3}.py; logs $B/runs/R34-FIX1/ (mutants.log, base_T.log).
Mutants ran in the COPY $B/mut/R34-FIX1/M0 (T's tree minus .git; every edited file `cmp`-restored after); HEAD's src in
$B/mut/R34-FIX1/HEAD (git archive) for the X1 edge measurement. Every Python run printed its IMPORT line.

VERDICT: all 13 R34-V1 survivors (N8b N15b N15c N15d N14c N13b N12b N3b S7b F6 F10 F18 F19) now go RED BY NAME on their
mutant, each by exactly the NEW witness (no older test sees them), and are green on T. 19 new tests. X1 fixed (AST-proved).
No behaviour change; no src code edit; no lead ruling needed.

## Test counts
- test_lodestar_drawn_dates.py 37 -> 53 (+16): N8b 1, N15b+N15c 2 (one test, two ids), N15d 2 (prior, current), N14c 1,
  N13b 1, N12b 1, N3b 6 (3 slots x 2 files), S7b 2 (timeline, compare).
- test_lodestar_compare_headings.py 10 -> 13 (+3): F6 1, F10 1, F18+F19 1.
- The four witness modules (drawn_dates, compare_headings, lane_s_dates, test_lodestar_schedule) on T: 118 -> **137 passed**
  in 15.2 s (printed). The two touched files: 53 and 13 passed. NEW TESTS: **19**.
- ruff check . "All checks passed!"; ruff format --check . "2595 files already formatted" (after every edit).
- Anti-weakening: `diff` of both test files against the R34 build's: 0 lines removed or changed (257 and 72 lines added
  only); imports gain `collections.abc.Callable`. No assert deleted or changed; nothing to list as a lead note.

## T1 — the seven door-500 survivors (each witness goes through the real door; asserts no 500 on the 11 routes, the fixed
sentence, the session untouched). Mutants = R34-V1's textual edits, re-created in M0:
| id | witness (test_lodestar_drawn_dates.py unless noted) | mutant | result |
| N8b | test_a_list_row_whose_start_alone_is_undrawable_is_skipped_by_name (row 0001-03-01 … 0002-01-05) | list row: finish checked, start not | RED by name, 1 failed |
| N15b | test_a_records_row_with_one_undrawable_end_is_refused_and_touches_nothing[finish-alone] (9998-12-26 … 9999-03-01) | record row: start only | RED, that id only |
| N15c | same test [start-alone] (0001-03-01 … 0002-01-26, data moved to 0002-01) | record row: finish only | RED, that id only |
| N15d | test_a_compare_records_rows_are_refused_in_each_of_its_two_slots[prior] / [current] (one slot's row in 9999-03-01) | rows checked for the list slot only | RED, both ids |
| N14c | test_a_status_date_in_the_prior_slot_of_a_record_is_refused_then_swap_is_safe (status_date in `prior`, refused, then Swap, sweep) | prior slot not checked | RED by name |
| N13b | test_a_compare_records_data_date_no_slide_can_draw_is_refused_and_touches_nothing | a Timeline record's data date only | RED by name |
| N12b | test_the_compare_pages_preview_does_not_take_a_data_date_no_slide_can_draw (200 at MARK; in-range proposal taken) | Timeline's preview only | RED by name |
The mutants' effect at the door with THESE witnesses' own inputs (door.py, M0 + mutant): N15d prior-only and current-only:
5 of 11 routes 500 each (and after Swap); N15b 5 x 500; N15c 5 x 500; N14c: restores, 0 x 500 until Swap, then 5 x 500;
on T each: refused by the sentence, untouched True, 0 x 500, Swap safe.
N13b / N12b mutants' 500s are R34-V1's (surv2.py); here they are red by the sentence / the status of the answer.

## T2-T6
| T2 N3b | test_a_task_whose_start_alone_is_undrawable_is_refused_at_the_door (task 4 starts 9999-03-01: finish drawn, or no finish; slots "", prior, current: 6 ids) | intake: finish only | RED, 6 ids; green on T |
| T3 S7b | test_the_refusal_of_a_typed_data_date_is_an_error_not_a_pass[timeline|compare]: session error flag True, state banner == {"text": CONTROL, "status": "warn"}, JSON toast == {"text": CONTROL, "status": "warn"} | error = False | RED, both ids |
| T4 F6 | (compare_headings) test_the_timeline_page_never_carries_the_headed_notice: a differently headed pair held on Compare (asserted to SAY so: len(notices)==1) AND a schedule on the Timeline; the Timeline's state and page carry no such notice | notice on the Timeline too | RED by name |
| T5 F10 | test_a_restored_pair_whose_day_is_not_whole_hours_gets_no_false_notice: 450- and 480-minute days, held then restored from the Compare deck: headings "Prior Duration (d = 7.5 h)" / "Current Duration (d = 8 h)", no notice | _DAY_SUFFIX whole hours only | RED by name |
| T6 F18+F19 | test_the_headed_notice_is_a_warning_under_its_own_key: status "warn", key "headed", and exactly one "headed" key | tone "info" / key "headedx" | RED by name (one test, both mutants) |
Neighbour mutants re-run to be sure nothing moved: N1 N2 N3 N8 N10 N11 N11b N12 N13 N14 N14b N15 N16 -> all still RED
(by the older tests, as before). 27 mutants run in all (mutants.log, one worker, ~15 s each); 26 RED, 1 SURVIVED = F6b
(V1: dismissed, unreachable: two uploads are two documents).

## TEXT X1 — done
reports/onepager.py, the `#:` comment above FIRST_DRAWN, rewritten (comment only). It now says: the span is whole months round the
data joined by the data date within 183 days; the calendar's ends are NOT where a span runs out of room; what fails is
date arithmetic that leaves the calendar — plot_window's reach test (`lo - 183 days` below 0001-07-03, `hi + 183 days` past
9999-07-01) and the year band's Jan 1 of the next year for any plotted day of 9999; the bound is the ruled one (R-180 Q9).
- AST proof: `ast.dump(ast.parse(old)) == ast.dump(ast.parse(new))` -> True (636,005 characters of dump); ruff clean; no line over 100.
- Re-measured, not copied (edge.py on HEAD's src, 0b4dac7 via git archive, a list's single row, 5 routes): rows 0001-07-03 …
  05 -> 1 item, 0 x 500; 0001-07-02 … 05 -> 5 x 500; 9998-12-27 … 31 -> 0 x 500; 0001-12-27 … 31 -> 0 x 500;
  9999-06-30 -> 5 x 500. Python: 0001-07-03 - 183 d = 0001-01-01, 0001-07-02 - 183 d raises OverflowError; 9999-07-01 + 183 d =
  9999-12-31, 9999-07-02 + 183 d raises OverflowError. (On T, the same rows are skipped: 0 items — the ruled bound.)
- I wrote "measured before R4", not the commit hash: 0b4dac7 is a local WIP commit that is not on the remote.

## Findings
- NOTE: the new record helpers (`_record_map`, `_in_slot`) address the record by its JSON layout (`"<slot>":{"derived"`);
  a change of the record's layout makes them ASSERT (no silent no-op) — they fail loudly, not green.
- NOTE: N14c's mutant restores and answers 0 x 500 until Swap moves the schedule into CURRENT (then 5 x 500): the witness
  asserts the refusal AND the Swap-then-sweep.
- NOTE: F6b (a `prior is current` guard) still survives: unreachable (V1). N10d, N1c, N2b equivalent (V1). Not re-run.
- NOTE (for the carry-in): the X1 comment is inside reports/onepager.py, which LODESTAR.pyz carries: the pyz must be rebuilt
  at the carry-in (`python tools/lodestar/build_lodestar.py`) — REBUILD NEEDED already stands for R3 + R4 itself.
- PRODUCT: none. TEETH open: none of V1's. TEXT: X1 done; X2 (the ADR must name all four POLARIS-shared modules) is the
  ADR's, not this fix's.

## UNVERIFIED
- The full suite and the browser batteries on T after this fix: not run (the four witness modules + ruff only). CI judges.
- 3.10 run of the two touched modules: not done (pytest is absent on 3.10; the tests are tests-only, no src code moved).
- N12b / N13b / N3b mutants' HTTP effect was not re-measured here (V1's surv probes did; N3b has no 500 by its nature).
