# D2a fix 2, verifier round 2 (v2): notes

V = $B/scratch/D2a-fix2/v2. B = /tmp/claude-0/s/930919576845/scratchpad/build.
I did not edit wt/D2a. `(git diff; cat <the two new test files>) | sha256sum` printed b734f3ac…94fd at the start and at the end.
I made tar copies: V/tree (wt/D2a src, tests, pyproject.toml) and V/pre (the same tests, src = r1/pre-src).
`diff -rq V/tree/src wt/D2a/src` and the same for tests printed nothing.
Import proof: `IMPORT …/v2/tree/src/schedule_forensics/__init__.py` (Python 3.13.18); `…/v2/pre/src/…`; each mutant `…/v2/mut/<name>/src/…` (mutants.txt, 14 lines).
I read the fixer's r2 RETURN last.

## 1. The change
- r2 changed tests only. `diff -r r2/pre-src wt/D2a/src` printed nothing.
- The src fix is round 1's. `diff -r r1/pre-src wt/D2a/src` shows only: `_done_part` (num and den by `// dt.timedelta(microseconds=1)`; `if k >= days: return 1.0`; `part = round(k / days, 6)`; `return part if part > 0 else None`), `shade_shows`' last line, and three docstrings.
- `_done_part` matches L-15 + L-15a word for word. `shade_shows`' last line is L-16's line verbatim: `return int(part * (finish - start).days + 0.5) > (window[0] - start).days`. Every other line of shade_shows is unchanged.
- The shade_shows docstring states: done point exactly on the first day shows nothing; off-grid part decided at its nearest whole day, half up; over ~1,000,000 days UNVERIFIED. As L-16 asks.
- The docstring nit is fixed: the test now says "Red on the tree before D2a".
- Changed tests (whole diffs read): progress_layout gains a HAND case (one-day exact half), a NOTHING case (zero length), SUB_SECOND (3), FRACTIONAL_TIE (2), the ancient bar, WINDOW_DAY (5 x 2 slides), OFF_GRID (2 x 2 slides), the dropped-item legend test, the hand-built unselected-extra test. done_part gains the ancient record test at 4 doors.

## 2. Lens A and lens B probes, rerun (tree vs pre)
- zerodiv.py: tree `document OK items 2 [('1', 100.0, 1.0), ('2', 50.0, 1.0)]`; pre `document RAISED ZeroDivisionError integer division or modulo by zero`.
- zero_part.py: tree `Build percent 50.0 done_part None`, row of 11 cells, `restore: restored` at json, pptx, pdf, xlsx. Pre `done_part 0.0`, a 12th cell `'0.0'`, every door refuses it.
  (Tree's layout line says `legend progress True`: that slide also holds Design, 100 %. Build alone has no legend: the test asserts it.)
- edges.py, now on MY oracle, plus 6 new cases: tree `OK 36 MISMATCH 0`; pre `OK 30 MISMATCH 6` (.9 s tie got 0.5; sub-second bar ZeroDivisionError; 7,000-year k=1 got 0.0; Stop at midnight got None; a 7-digit fraction got None; k=1 at 1.4999 days got 0.0).
- survivors.py: `MJ … 1.0`, `MB part 0.5 progress_x - x0 None legend False`, `MU … None`. edge.py: k=2 of 3 `progress_x-x0=None legend=False` (pre: `1.434e-05 legend=True`); k=1 of 3 `None legend=False`. overflow.py: `progress legend: False`.
- Census, MY oracle (probes/myoracle.py: ElementTree, my own instant parser in integer microseconds, Fraction, half up, `part > 0`): all 11 golden files, every task plus document() items: `TOTAL MISMATCHES 0`. Teeth: a truncating-k product copy gave `TOTAL MISMATCHES 18`.

## 3. The new tests
- Literals by hand (probes/literals.py, no product import): `BAD 0` over 30 checks. Red twin (oracle cut to whole seconds): `BAD 8`.
  Worked: den 0.5 s = 500000 us; k = 36001 / 1 / 0; tie at 129600.75 s; 0.9 s gives 2.0000017 -> k 2 -> 1.0; 0.4 s gives 1.4999965 -> 0.5; 2,560,350 days (7010 x 365 + 1700 leap days); 1/2560350 = 3.9e-7 -> 0.0 -> None; 0.666667 x 3 + 0.5 -> 2, not > 2; 0.333333 x 6 + 0.5 -> 2 > 1; 0.5 x 5 + 0.5 -> 3 > 2; 0.46 x 5 + 0.5 -> 2.
- Pre-fix src (r1/pre-src): `12 failed, 146 passed`. Red by name: sub-second [stop-0500-next-day], [stop-at-midnight]; tie [0.9]; ancient (layout); window day [k-2-of-3-on-the-first-day] x2 slides; off grid [three-tenths…] x2; ancient record x4 doors. Tree: `158 passed`.
- Green on pre by design (pins of behaviour the pre-fix src already had; their teeth are mutants): exact-half one-day (MJ), zero length (MU), sub-second [before-midnight], tie [0.4], window day k-1-of-3, k-2-of-4, a-day-past, k-2-of-6, off grid [half], dropped item (MC), unselected extra (MK).
- Mutants (probes/mutate.py; each a scratch copy; the two new test files):
  MB_ge 9 red; MC 1; MJ 1; MK 1; MU 1; M_float_compare 4; M_int_total_seconds 3; M_no_part_gt_0 5; V2_shade_half_even 2; V2_shade_truncate 4. Same counts and names as the fixer's.
  Mine: X1 num in whole seconds (`// timedelta(seconds=1)`, den in us): 49 red. X2 shade half DOWN (`math.ceil(x - 0.5)`): 2 red [half-a-day-past-the-cut-rounds-up] x2.
  X3 num and den in MILLISECONDS (`// timedelta(milliseconds=1)`): `158 passed`. SURVIVOR.
  Extra X4 `part > 1e-6` instead of `part > 0`: `158 passed`. SURVIVOR.
- X3 is not equivalent (probes/x3.py, reader-accepted 6-digit fractions):
  tree `0.5 ms bar across midnight, Stop 05:00 -> done_part 1.0`; X3 `-> RAISED ZeroDivisionError`.
  tree `2-day bar, tie at +0.75 ms: Stop +0.9 ms -> done_part 1.0`; X3 `-> done_part 0.5`. Hand: share 1.5000000017 -> k 2 (exact); in ms 1.4999999913 -> k 1.
  So a millisecond build brings defect A back below 1 ms, and no test sees it. Every sub-second literal in the tests is a multiple of 0.1 s.
- X4: a k=2 bar of 2,560,350 days is `1e-06` on the tree (edges.py `7000-year bar k=2 … got 1e-06 OK`); X4 would give None. Absurd input; minor.

## 4. Files and gate (on V/tree, no cache)
progress_layout `96 passed`; done_part `62 passed`; deck_fallback `28 passed`; schedule_model `6 passed`; window `15 passed`; payload_schedule `94 passed`; record_2_2 `22 passed`; date_runs `92 passed, 1 skipped` (skip: `LODESTAR_PRISTINE_SRC is not set`).
ruff check `All checks passed!` exit 0; ruff format `858 files already formatted` exit 0 (my copy: src+tests); mypy `Success: no issues found in 195 source files`; bandit exit 0.
Python 3.10.20: probes/py310.py, uvicorn STUBBED (web package replaced by a bare module with the real web `__path__`). Exit 0. 10 `_done_part` cases and 7 `shade_shows` cases, all as expected. Output equals the 3.13 run past the version line: `IDENTICAL`.

## Verdict
FIX-NEEDED, tests only. The src is right. One survivor (X3) on the L-15a line. Fix: add a sub-millisecond case to `test_a_bar_of_under_a_second_across_midnight_is_measured_in_microseconds` (e.g. 23:59:59.9997 to 00:00:00.0002, Stop 05:00 -> 1.0; den 500 us) or a tie decided by a sub-ms fraction. Optional: an ancient k=2 case (`1e-06`) for X4.
Memory: none used.
