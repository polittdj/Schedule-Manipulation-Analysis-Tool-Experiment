# D2a-v2-B RETURN — independent second verifier, lens B (tests' teeth, pins, mutants)

VERDICT: PASS. I proved no defect against LEAD-RULINGS-A176 or the brief. I found five surviving mutants (gaps in test coverage) and one finding about the rounding rules.
Tree under test: $B/wt/D2a (cc165f5 + the uncommitted diff). I did not change it: `git diff | sha256sum` printed ee13dd19…fee89a at the start and at the end, and `find -newer` printed nothing.
Scratch: $S=$B/scratch/D2a-v2/B. Both worktrees (base, mut) are removed; `git worktree list | grep -c D2a-v2/B` printed 0.
Import proof: base -> $S/base/src/schedule_forensics/__init__.py; tree copy -> $S/mut/src/...; each mutant -> $S/m/<name>/src/... (mutants.out).
Local `python -V` prints 3.13.18.

## 1. Assertions the diff removes, loosens or re-pins
- date_runs `test_added_2_4_is_exactly…`: the set grows to ADDED_2_4 ∪ ADDED_2_5. The brief names it (item 11).
- date_runs `test_the_layout_json_carries_the_new_keys…`: the length adds len(ADDED_2_5_ITEMS). Named in item 11.
- date_runs `strip_added` and `_WORKER` drop: these now strip ADDED_2_5 too. `strip_added` has one user, the switch-off fixture (line 1785). Named in item 11. Nothing is hidden: popprobe printed "648 … non-default ADDED_2_5 value 0". Its red twin printed "648".
- window `_ADDED_ITEM_FIELDS` gains `*op.ADDED_2_5_ITEMS`. Named.
- schedule_model `NEW_ITEM` gains `"done_part": None`. Named.
- payload_schedule `test_a_row_is_padded…`: the message is now "wider than twelve cells", and the row is extended to VALUES_WIDTH+1. Named.
- payload_schedule `test_a_values_row_is_eleven_cells…`: `[10, 11]` becomes `[10, 11, 12]`. Brief item 11 said "its [10, 11] stands". L-1.3 forces the move but does not name this test. The re-pin is STRONGER: it adds an equality check on the complete set and `row[11] == "1.0"`. This is a FINDING, not a loosening.
- deck_fallback: three SAID_* constants. Named. `SAID_MIXED_THE_OTHER_WAY` is a context line only, so it is unedited.
No assertion is removed. No assertion is loosened without being named.

## 2. Red before green (runfiles.sh; out-base/, out-mut/)
Results as "base (cc165f5 src + tree tests)" → "tree src":
- progress_layout: "71 failed, 1 passed" → "72 passed".
- done_part: "43 failed, 15 passed" → "58 passed".
- deck_fallback: "6 failed, 22 passed" → "28 passed".
- schedule_model: "1 failed, 5 passed" → "6 passed".
- window: "1 error" (collection) → "15 passed".
- payload_schedule: "2 failed, 92 passed" → "94 passed".
- date_runs: "2 failed, 89 passed, 2 errors" → "92 passed, 1 skipped".

Every new test fails on base except two groups, both meant to pass on both:
- `test_a_change_of_slack_alone_changes_no_status`: the brief names it as a pin.
- The 15 `test_every_percent_the_reader_takes_restores_exactly[…]`: these are guards. Mutant MF turns them red.

`[prior schedule alone]` is red on base only by `AttributeError: … no attribute 'done_part'`. With that one line removed, it passes on base with mixed[prior]: "2 passed". So its pin half holds at HEAD.

## 3. Digests
- zprobe.py on BOTH srcs prints Z1 37b1018de4cc18e7 41922ce8f65c9633 816c7a264841f828, Z2 46e139dce66f7658 4c30593e0d8f56e8 dcb98e1ad6ead404, Z3 46e139dce66f7658 9f8edb0bfd8908e2 4c3bc68ce820be15. These equal the test's Z_DIGESTS. Nothing moved.
- Record diff of a fixture with a complete task, base → tree: only "ROW+1 … added ['1.0'] row ['2', '1', '100', 'task']", three times. This is L-1.4's allowed change.
- SWITCH_OFF_POPULATION_SHA256 is unedited. With `LODESTAR_PRISTINE_SRC=$S/base/src`, `test_switch_off_is_the_pristine_checkout` PASSED ("4 passed, 89 deselected").
- test_record_2_2.py: "22 passed".
- literals.py rechecks 26 hand literals with Fractions: "mismatches 0". Its red twin printed "mismatches 4".

## 4. Twenty mutants of my own (mutants.out)
Fifteen went RED by name:
- MA (progress_x without its clamp): red on window[past-the-window-timeline] and [past-the-window-compare].
- MD (Compare shades on PRIOR's dates or ghost): red on compare[matched-moved].
- ME (`str(round(x,4))` in `_values_row`): red on restores[1e-06|0.428571 × 3 doors].
- MF (no 12th cell on complete rows): 44 red, including the record test ×6 and TP1 [10,11,12].
- MG (part 0 accepted): red on refused[part 0].
- MH (k rounds half down): red on [exact-half-five-days] and 24h-389.
- MI (days + 1): 29 red.
- ML (Compare clause only when both sides are schedules): red on mixed[current].
- MN (done_part only when shown): red on window[before-the-window-timeline] and the corner test.
- MO (day note always): red on two_day_lengths.
- MP (percent checks swapped): red on refused[percent 1e3].
- MQ (shade_shows without `part>=1.0`): red on complete[complete-relocated].
- MS (slack legend without its fit clause): red on long_target[1000].
- MT (progress set when not shaded): 12 red.
- MV (part allowed on a 0 % row): red on refused[part on a 0 % row].

Five SURVIVED. Each is a GAP: the tree's behaviour is right, but no test pins it. Probes: survivors.py, overflow.py.
- MB (`>=` at the window's left edge): a 4-day bar with k=2 and a window starting on day 2. The tree prints "progress_x - x0 None legend False". The mutant prints "0.0 legend True".
- MC (legend decided from all_items): 400 items, "placed 100 of 400". The tree prints "progress legend: False". The mutant prints "True". The legend test needs a slide that drops items.
- MJ (same-day rule uses `>`): a bar 08:00–16:00 with Stop 12:00. The tree gives done_part 1.0. The mutant gives None.
- MU (`finish < start`): a non-milestone task with zero length and a Stop. The tree gives None. The mutant gives 1.0.
- MK (extras_text appends unselected fields): document() stores only the selected keys, so this mutant behaves the same on every reachable input.

## 5. Python 3.10
py310.py exercises shade_part, shade_shows, progress_x, extras_text, format_value_days, _done_part, document, build_layout, _values_row and _from_shapes.
The web package's `__init__` imports uvicorn, so I stubbed it: a bare module whose `__path__` is the web directory.
Results: 3.10 exits 0, and its output equals the 3.13 run past the version line ("IDENTICAL").

## 6. Gate on the tree (no caches written into it)
- ruff check: "All checks passed!" (exit 0).
- ruff format --check: "1816 files already formatted" (exit 0).
- mypy src/: "Success: no issues found in 195 source files".
- bandit: exit 0.

## Findings
- F1 (NUMBERS, for the lead): suppose the done point falls exactly on the window's first day. L-15 rounds the part to 6 places, and the brief's test is a strict `>`. Together they decide by the 6th decimal. edge.py printed:
  - "k=2 … part*3=2.000001 … progress_x-x0=1.43e-05 legend=True"
  - "k=1 … part*3=0.999999 … progress_x-x0=None legend=False"
  The tree follows the rules as written, so this is not a builder defect.
- Nit: `test_a_field_not_selected_never_reaches_a_label`'s docstring says "on HEAD it passes". It fails on base, because `build_layout` takes no `extra_fields` there.

Memory: none used. Notes: $B/notes/D2a-v2-B.md.
