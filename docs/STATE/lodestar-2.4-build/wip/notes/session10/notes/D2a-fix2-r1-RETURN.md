# D2a fix 2, round 1 — RETURN

VERDICT: FIXED. Both addendum rules are built as written. Nothing committed. The .pyz was not touched.
Notes: $B/notes/D2a-fix2-r1.md. Scratch: $B/scratch/D2a-fix2/r1 (pre-src, mut/, run.py, mutants.py, *.diff, *.txt).

## src (two functions)
- `web/lodestar_schedule.py::_done_part` (L-15a): num and den are `// dt.timedelta(microseconds=1)`. The end is
  `if k >= days: return 1.0`, `part = round(k / days, 6)`, `return part if part > 0 else None`. Both docstrings
  no longer say "whole seconds". They say exact microseconds, and that a part rounding to nothing is None.
- `reports/onepager.py::shade_shows` (L-16): `return int(part * (finish - start).days + 0.5) > (window[0] - start).days`.
  The docstring says whole days, half up, how an off-grid part is decided, and that over ~1,000,000 days it is UNVERIFIED.

## Red before green
Pre-fix src: `10 failed, 23 passed`. Fixed src: `33 passed`. Red by name on pre-fix:
`_microseconds[stop-0500-next-day]` (ZeroDivisionError), `[stop-at-midnight]` (None, want 1.0), `_tie_exactly[stop-0.9-...]`
(0.5, want 1.0), `test_one_day_of_a_bar_of_2560350_days_is_no_done_part` (0.0), `_shows_nothing[k-2-of-3-on-the-first-day-
timeline|compare]` (a 1.4e-5-pt span), `..._restores[json|pptx|pdf|xlsx]` ("... carry a done part that is not a number between
0 and 1"). The MB/MC/MJ/MU/MK tests and the k-1-of-3 / k-2-of-4 / a-day-past cases pass on pre-fix: the tree was already right
there. Their teeth are the mutants.

## Mutants, each red by name (import proof per mutant)
int(total_seconds()) 3 red; no `part > 0` 5 red; float compare 2 red; MB `>=` 7 red; MC 1; MJ 1; MU 1; MK 1. Names in the notes.

## Files (fixed src)
progress_layout 90 passed; done_part 62; deck_fallback 28; schedule_model 6; window 15; payload_schedule 94; record_2_2 22;
onepager_bar_ink 12; lodestar_schedule_page 539; date_runs 92 passed, 1 skipped.
Gate: ruff check exit 0; ruff format 1816 formatted; mypy no issues in 195 files; bandit exit 0.
Lens A's oracle over the 11 golden files: TOTAL MISMATCHES 0 (the real files do not move).

## Said, not changed
The census oracle `_whole_days` still uses whole seconds (no committed file has a fraction). `_done_part` was not driven on
Python 3.10 through `document()` (UNVERIFIED there). REBUILD NEEDED (two archive members changed).
