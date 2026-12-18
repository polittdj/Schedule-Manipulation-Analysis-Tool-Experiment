# D2a fix 2, round 1 (the fixer) — notes

S = /tmp/claude-0/s/930919576845/scratchpad/build/scratch/D2a-fix2/r1. Tree = $B/wt/D2a (detached at cc165f5, uncommitted).
Nothing committed. lodestar/LODESTAR.pyz not touched. No network. No full regression.

## Start state
- `git diff | sha256sum` at start: `ee13dd19...fee89a` (the same tree lens B verified).
- Pre-fix copy: `cp -a $W/src $S/pre-src` and `$W/tests $S/pre-tests`, before any edit. `diff -rq` printed nothing.
- Import proof, pre-fix: `IMPORT $S/pre-src/schedule_forensics/__init__.py`.

## Premises re-run on the pre-fix src (the verifiers' probes, unedited)
- zerodiv.py: `document RAISED ZeroDivisionError integer division or modulo by zero` (defect A holds).
- zero_part.py: `Build percent 50.0 done_part 0.0`; `progress_x 112.0 progress 50.0 legend progress True`;
  `record row [..., '2', '0.0']`; json/pptx/pdf/xlsx: `... carry a done part that is not a number between 0 and 1` (defect B holds).
- B/edge.py: `k=2 ... part*3=2.000001 ... progress_x-x0=1.43e-05 legend=True`; `k=1 ... 0.999999 ... None legend=False` (F1 holds).
- B/survivors.py: `MJ ... 1.0`, `MB part 0.5 ... None legend False`, `MU ... None milestone False` (the tree was right; gaps only).
- B/overflow.py: `placed 100 of 400 | shaded item drawn: False | ... progress legend: False`.

## The src change (two functions, as the ADDENDUM writes them)
1. `web/lodestar_schedule.py::_done_part` (L-15a): num/den = `(x - start) // dt.timedelta(microseconds=1)`;
   the end is `if k >= days: return 1.0`, `part = round(k / days, 6)`, `return part if part > 0 else None`.
   Docstring: "EXACT MICROSECONDS"; a part that rounds to nothing at six places is None. No "whole seconds" left.
   `OnePagerItem.done_part` docstring: "measured in exact microseconds", "or whose k / days rounds to nothing at six places".
2. `reports/onepager.py::shade_shows` (L-16): last line `return int(part * (finish - start).days + 0.5) > (window[0] - start).days`.
   Docstring: whole days, half up; a done point on the window's first day shows nothing; an off-grid part (only a hand-made
   record) is decided at its nearest whole day; over ~1,000,000 days the rounding is not exact, UNVERIFIED.
Diffs: $S/lodestar_schedule.diff, $S/onepager.diff.

## Tests added (expected values by hand, arithmetic in comments)
tests/reports/test_onepager_progress_layout.py:
- `test_a_bar_of_under_a_second_across_midnight_is_measured_in_microseconds[stop-0500-next-day|stop-at-midnight|stop-before-midnight]`
  (bar 3/3 23:59:59.7 to 3/4 00:00:00.2: den 500000 us; values 1.0, 1.0, None).
- `test_a_fraction_of_a_second_decides_a_tie_exactly[stop-0.9-s-past-the-whole-second|stop-0.4-s-past-the-whole-second]`
  (3/2 08:00:00 to 3/4 08:00:01, den 172801000000 us; tie at 20:00:00.75; values 1.0 and 0.5).
- `test_one_day_of_a_bar_of_2560350_days_is_no_done_part` (1990-01-01 to 9000-01-01 by hand: 2558650 + 1700 leap days).
- `test_a_done_point_on_the_window_s_first_day_shows_nothing[4 cases x timeline|compare]`: k 2 of 3, k 1 of 3, k 2 of 4
  on the window's first day -> nothing; k 2 of 3 with the window one day earlier -> span and legend.
- `test_a_slide_that_drops_its_only_shaded_item_has_no_shading_legend` (MC).
- `test_an_unselected_extra_held_by_a_hand_built_item_never_reaches_a_label` (MK; Timeline and Compare).
- HAND gains `one-day-0800-1600-stop-1200-exact-half` -> 1.0 (MJ). NOTHING gains `zero-length-in-progress-with-stop` -> None (MU).
- Docstring nit fixed in `test_a_field_not_selected_never_reaches_a_label` (it is red before D2a, not "passes on HEAD").
tests/reports/test_session_payload_done_part.py:
- `test_a_part_that_rounds_to_nothing_is_no_part_and_the_export_restores[json|pptx|pdf|xlsx]` (restore first, then 11 cells,
  done part None, no span on Build, only Design shaded on the slide, Build alone: no legend).

## Red before green (run.py prints the import proof in the pytest process)
Pre-fix src (`IMPORT $S/pre-src/...`): `10 failed, 23 passed` over the new/extended tests. Red by name:
- `..._microseconds[stop-0500-next-day]` (`ZeroDivisionError` at pre-src lodestar_schedule.py:824), `[stop-at-midnight]` (`None == 1.0`)
- `..._tie_exactly[stop-0.9-s-past-the-whole-second]` (`0.5 == 1.0`)
- `test_one_day_of_a_bar_of_2560350_days_is_no_done_part` (`0.0 is None`)
- `..._shows_nothing[k-2-of-3-on-the-first-day-timeline]` (`112.00001434... is None`), `[...-compare]` (`112.00001222... is None`)
- `test_a_part_that_rounds_to_nothing_..._restores[json]` -> `the values of row 3 of the record's list schedule carry a done part
  that is not a number between 0 and 1`; `[pptx|pdf|xlsx]` -> `Nothing restored from x.<door>: ...` (same sentence).
Green on pre-fix, as they should be (the gaps: the tree was already right, no defect): `[stop-before-midnight]`, `[stop-0.4-...]`,
`k-1-of-3`, `k-2-of-4`, `k-2-of-3-a-day-past`, MC, MK, MJ, MU cases. Their teeth are the mutants below.
Fixed src (`IMPORT $W/src/...`): `33 passed`.

## Mutants (scratch copies $S/mut/<name>, made by $S/mutants.py; both D2a test files; import proof per mutant)
First run pointed PYTHONPATH one level too deep: the proof printed the MAIN checkout (editable install) and everything went red.
Caught by the proof, re-run with the right path. Lines below are the second run ($S/mutants.txt).
- M_int_total_seconds: `3 failed, 149 passed` — `_microseconds[stop-0500-next-day]`, `[stop-at-midnight]`, `_tie_exactly[stop-0.9-...]`.
- M_no_part_gt_0: `5 failed, 147 passed` — `test_one_day_of_a_bar_of_2560350_days_is_no_done_part`, `..._restores[json|pptx|pdf|xlsx]`.
- M_float_compare: `2 failed, 150 passed` — `_shows_nothing[k-2-of-3-on-the-first-day-timeline|compare]`.
- MB_ge: `7 failed, 145 passed` — all six `on-the-first-day` cases and `test_a_floored_bar_cut_at_the_window_s_left_edge_is_decided_in_days`.
- MC_legend_all_items: `1 failed, 151 passed` — `test_a_slide_that_drops_its_only_shaded_item_has_no_shading_legend`.
- MJ_same_day_gt: `1 failed, 151 passed` — `test_the_finished_part_is_the_share_rounded_to_whole_drawn_days[one-day-0800-1600-stop-1200-exact-half]`.
- MU_finish_lt_start: `1 failed, 151 passed` — `test_no_stop_no_span[zero-length-in-progress-with-stop]`.
- MK_extras_unselected: `1 failed, 151 passed` — `test_an_unselected_extra_held_by_a_hand_built_item_never_reaches_a_label`.

## Probes on the fixed src ($S/probes-fixed.txt)
- zerodiv.py: `document OK items 2 [('1', 100.0, 1.0), ('2', 50.0, 1.0)]`.
- zero_part.py: `done_part None`; Build `progress_x None progress None`; `record row [... '502', '2']` (11 cells);
  `restore: restored` at json, pptx, pdf, xlsx. (`legend progress True` there is Design, complete: the test pins that only UID 1 shades.)
- edge.py: `k=2 ... progress_x-x0=None legend=False`; `k=1 ... None legend=False`.
- Lens A's raw-XML oracle over the 11 golden files (compare_all.py): `TOTAL MISMATCHES 0` (LTF2 `with done part 725 ... k==0 1`;
  24 h `with done part 73`). The real files do not move.
- Python 3.10.20: `shade_shows` k2/3 on the first day `False`, cut 1 `True`; the `timedelta // timedelta(microseconds=1)` of the
  half-second bar `500000`. `_done_part` itself was NOT driven through `document()` on 3.10 (UNVERIFIED there; the lead's py310 job).

## Files (each alone, fixed src, import proof each: wt/D2a/src)
progress_layout `90 passed`; done_part `62 passed`; deck_fallback_schedule `28 passed`; schedule_model `6 passed`; window `15 passed`;
session_payload_schedule `94 passed`; record_2_2 `22 passed`; web/test_onepager_bar_ink `12 passed`;
lodestar/test_lodestar_schedule_page `539 passed`; date_runs `92 passed, 1 skipped`.

## Gate on the tree
`ruff check .` All checks passed (exit 0); `ruff format --check .` 1816 files already formatted (exit 0);
`python -m mypy src/` Success: no issues found in 195 source files; `bandit -q -r src` exit 0.

## Left as is (said, not changed)
- The census oracle `_whole_days` and the helper `_seconds` still count whole seconds. Every committed file has no fraction
  (lens A: "fractions 0"), so the census is the same. A file with fractions would need them in microseconds.
- `git diff | sha256sum` after: `19facc6d...03a3d9`. Changed vs pre-fix: the two src files and the two new test files only.
- REBUILD NEEDED: lodestar_schedule.py and onepager.py are archive members.
