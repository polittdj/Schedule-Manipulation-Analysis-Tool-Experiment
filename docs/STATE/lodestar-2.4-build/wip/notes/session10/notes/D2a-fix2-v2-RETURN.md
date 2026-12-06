# D2a fix 2, verifier round 2 (v2): RETURN

VERDICT: FIX-NEEDED, for TESTS ONLY. The src follows L-15, L-15a and L-16 word for word. It gives the right answer on every probe.
One of my three mutants on the new L-15a lines survives both new test files.
Notes: $B/notes/D2a-fix2-v2.md. Scratch: $B/scratch/D2a-fix2/v2. I did not edit wt/D2a: the sha256 of its diff plus the new files was b734f3ac…94fd at the start and at the end.
Import proof on every run: `IMPORT …/v2/<tree|pre|mut/NAME>/src/schedule_forensics/__init__.py`.
Round 2 changed tests only. The pre-fix src I used is r1/pre-src.

## Checked and right
- `_done_part` uses `// dt.timedelta(microseconds=1)`, `k >= days -> 1.0` and `part if part > 0 else None`. `shade_shows`' last line is L-16's line. Docstrings say so. The nit is fixed.
- Lens A, tree vs pre. zerodiv: `document OK … ('2', 50.0, 1.0)` vs `ZeroDivisionError`. zero_part: `done_part None`, 11-cell row, `restored` at all 4 doors, vs `0.0` and refused. edges, on my oracle plus 6 new cases: `OK 36 MISMATCH 0` vs `MISMATCH 6`.
- Lens B: MJ `1.0`. MB `None legend False`. MU `None`. edge k=2 and k=1 of 3: `None legend=False`. overflow `progress legend: False`.
- MY oracle: integer microseconds, Fraction, half up, `part > 0`, no product import. Over every task of all 11 golden files plus the document() items: `TOTAL MISMATCHES 0`. Teeth: a truncating-k copy printed `18`.
- Literals: `BAD 0` over 30 hand checks. Its whole-seconds twin printed `BAD 8`.
- Pre-fix src: `12 failed, 146 passed`, red by name as the docstrings say. Tree: `158 passed`. The gap pins (MB, MC, MJ, MK, MU) are green on pre by design: their teeth are the mutants.
- The fixer's 10 mutants, rebuilt by me: MB 9 red, MC 1, MJ 1, MK 1, MU 1, float compare 4, int(total_seconds) 3, no `part > 0` 5, half-even 2, truncate 4. Mine: X1 (num in whole seconds) 49 red; X2 (shade rounds half DOWN) 2 red.
- Files: progress_layout 96, done_part 62, deck_fallback 28, schedule_model 6, window 15, payload_schedule 94, record_2_2 22, date_runs `92 passed, 1 skipped`. Gate: ruff 0, format 0, mypy "no issues found in 195 source files", bandit 0.
- Python 3.10.20, with uvicorn STUBBED (the web package is a bare module with the real web `__path__`): exit 0, 17 cases as expected, `IDENTICAL` to 3.13.

## The gap (probes/x3.py)
X3 works in MILLISECONDS (`// dt.timedelta(milliseconds=1)` for num and den). Both new files print `158 passed`.
It is not equivalent. The reader keeps 6 fraction digits.
- A 0.5 ms bar 23:59:59.9997 to 00:00:00.0002, Stop 05:00: tree `1.0`; X3 `RAISED ZeroDivisionError`. That is defect A again.
- A 2-day bar to 08:00:00.001 with Stop 20:00:00.0009: tree `1.0` (exact share 1.5000000017, k 2); X3 `0.5`.
Every sub-second test literal is a multiple of 0.1 s, so `…measured_in_microseconds` cannot tell microseconds from milliseconds. Fix: add a sub-millisecond case with its hand value.
Minor: X4 (`part > 1e-6`) also survives. On the tree, a k=2 bar of 2,560,350 days gives `1e-06`. Absurd input; the lead decides.
Memory: none used.
