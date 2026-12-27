# D2a fix 2, independent verifier round 1 (v1): notes

V = $B/scratch/D2a-fix2/v1. I did not edit wt/D2a. Its diff fingerprint (git diff + untracked files, sha256) was
cce78cf4...cf07b at the start and at the end.
Trees: V/tree = a tar copy of wt/D2a's src + tests (diff -rq against wt: identical). V/pre = the same tests with
r1/pre-src as src. pre-src equals lens A's tree src (diff -rq: identical). pre-src differs from the fixed src in two files only:
reports/onepager.py and web/lodestar_schedule.py.
Import proof: every run prints `IMPORT .../v1/<tree|pre|mut/NAME>/src/schedule_forensics/__init__.py`.
Python: python3 = 3.13.18. Note: `python3 -I` ignores PYTHONPATH and loaded the MAIN checkout (it failed on jinja2). I dropped -I;
the probes are my own scripts or copies of the lenses' scripts.

## 1. The change against the rulings
- `_done_part`: num and den are `(x - start) // dt.timedelta(microseconds=1)`. The end is `if k >= days: return 1.0`,
  `part = round(k / days, 6)`, `return part if part > 0 else None`. This is L-15a word for word. The rest of L-15 and L-1
  is unchanged. `dt` is imported (line 56).
- `shade_shows`: only the last line changed, to `int(part * (finish - start).days + 0.5) > (window[0] - start).days`.
  This is L-16 word for word. The docstring says whole days, half up, exact-first-day shows nothing, an off-grid part is
  decided at its nearest whole day, and over about 1,000,000 days it is UNVERIFIED.
- `OnePagerItem.done_part` docstring: exact microseconds; a part that rounds to nothing at six places is None.
- The docstring nit is fixed ("Red on the tree before D2a").

## 2. Probes rerun on the fixed tree (and the pre-fix copy)
- lens A zerodiv.py: tree `document OK items 2 [('1', 100.0, 1.0), ('2', 50.0, 1.0)]`; pre `document RAISED ZeroDivisionError`.
- lens A zero_part.py: tree `Build percent 50.0 done_part None`, Build `progress_x None progress None`, record row of 11 cells,
  json/pptx/pdf/xlsx `restored`. (The legend is True because Design, 100 %, is shaded whole.) pre: `done_part 0.0`, a 12th cell
  `'0.0'`, and every door refuses it.
- lens A edges.py: every line OK on the tree. The ".9 s" line prints the word MISMATCH only because its expected is a text
  ("1.0 exact / 0.5 whole-seconds"); got 1.0, the exact value. The sub-second bar gives 1.0. The 7,000-year bar k=1 gives None.
- lens B survivors.py: `MJ ... 1.0`, `MB part 0.5 progress_x - x0 None legend False`, `MU ... None` (tree and pre alike).
- lens B edge.py: tree `k=2 ... progress_x-x0=None legend=False`, `k=1 ... None legend=False`. pre: `k=2 ... 1.43e-05 legend=True`.
- MY OWN oracle (probes/my_oracle.py: ElementTree, own date regex, Fraction in microseconds, no product import) over every task
  of all 11 golden files, and every item of document(): `TOTAL MISMATCHES 0` (census-tree.txt). Instants: fraction 0, offset 0.
  Teeth (in-memory mutants of _done_part): raw fraction 838, complete summary whole 1052, k truncated 14 mismatches.

## 3. The new tests
- Hand literals checked by me: SUB_SECOND (den 500000 us; k 36001 / 1 / 0), FRACTIONAL_TIE (den 172801 s; 1.5000017 -> k 2;
  1.4999965 -> k 1), the 2,560,350-day count (7010 x 365 + 1700 leap days), WINDOW_DAY (0.666667, 0.333333, 0.5; cut 2/1/2/1),
  the one-day exact half (14400 = 28800 / 2 -> 1.0), the zero-length bar (finish <= start -> None). All right.
- Pre-fix src: `10 failed, 142 passed`. Red by name: microseconds[stop-0500-next-day] (ZeroDivisionError), [stop-at-midnight]
  (None == 1.0), tie_exactly[stop-0.9...] (0.5 == 1.0), 2560350_days (0.0 is None), shows_nothing[k-2-of-3-on-the-first-day-
  timeline|compare] (progress_x 112.0000143 / 112.0000122), rounds_to_nothing[json|pptx|pdf|xlsx] (the refusal). Fixed: 152 passed.
- Mutants (probes/mutants.py, each a copy of the fixed src, import proof each), against the two new files:
  M_int_total_seconds 3 red; M_no_part_gt_0 5; M_float_compare 2; MB_ge 7; MC 1; MJ 1; MU 1; MK 1 — each by the name the
  docstrings give. Mine: V1_whole_second_floor (`// timedelta(seconds=1)`) 3 red.
  SURVIVED: V1_shade_truncate (`int(part * days)`, no + 0.5): 152 passed. V1_shade_half_even (`round(part * days)`): 152 passed.
- probes/gap.py proves both survivors change what the slide shows:
  (1) a 6-day bar 3/2-3/8, Stop 3/4 08:00 (k 2, part 0.333333, part*6 = 1.999998), window from 3/3 (cut 1): the tree draws
      `progress_x 126.10 legend True`; V1_shade_truncate draws `progress_x None legend False`. The done point is a whole day past
      the window's first day, so L-16 says draw it. On the committed files 58 (Large Test File) and 39 (Large Test File 2)
      in-progress items have part * days below k, so this is reachable on real files whenever a window cuts one day before k.
  (2) a hand-built item, part 0.5 of a 5-day bar (2.5 days), cut 2: tree `progress_x 119.17 legend True`; both survivors None.
      L-16 and the docstring say "nearest whole day, half up". Only a hand-made record reaches this.
  The new tests pin L-16 only with parts that round UP or are exact (0.666667, 0.5) on the shown side.

## 4. Files, gate, Python 3.10
- Fixed tree, one file at a time: progress_layout 90 passed; done_part 62; deck_fallback 28; schedule_model 6; window 15;
  payload_schedule 94; record_2_2 22; date_runs 92 passed, 1 skipped.
- The two survivors against ALL those files at once: `409 passed, 1 skipped` each. No D2a test catches them.
- Gate on V/tree (wt's pyproject.toml copied in; caches outside the wt): ruff check "All checks passed!" exit 0; ruff format
  --check "858 files already formatted" exit 0 (src + tests only); mypy src/ "Success: no issues found in 195 source files";
  bandit exit 0.
- Python 3.10.20 (probes/py310.py, uvicorn STUBBED: schedule_forensics.web is replaced by a bare module whose __path__ is the
  web directory, so web/__init__.py and uvicorn never load; printed `uvicorn loaded: False`). _done_part on 11 new cases and
  shade_shows on 9: tree `BAD 0` (3.13 also `BAD 0`); pre-fix `BAD 5`; V1_shade_truncate `BAD 2`; V1_shade_half_even `BAD 1`.

## 5. Fixer's RETURN (read last)
Its counts match mine (10 red on pre-fix, the eight mutants' red counts, the file counts). It says the test file's own census
oracle `_whole_days` still uses whole seconds. True and harmless today: no golden file has a fraction (my census: fraction 0).

## Verdict: FIX-NEEDED (tests only). The src is right. Two survivors on the new L-16 line:
- GAP 1 (real files reach it): no test has a SHOWN left-cut bar whose part rounds DOWN at six places (part * days just below k).
  Add e.g. a 6-day bar 3/2 08:00 to 3/8 08:00, Stop 3/4 08:00 (k 2, 0.333333, 1.999998), window from 3/3: span + legend,
  Timeline and Compare. Red under `int(part * days)`.
- GAP 2 (hand-made record only): no test pins "off grid, nearest whole day, HALF UP". Add a hand-built item part 0.5 of a
  5-day bar, window cut 2 (2.5 -> 3 > 2): span + legend. Red under `round(part * days)` and `int(part * days)`.
