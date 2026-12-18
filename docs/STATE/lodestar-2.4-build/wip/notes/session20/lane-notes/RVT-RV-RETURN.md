# RVT-RV RETURN — re-verify of RVT-FIX (tests only; NUMBERS guard)
VERDICT: HOLDS. 0 PRODUCT, 0 TEETH; 3 TEXT nits (docstring words, no assert affected); 1 NOTE. No STOP, no src byte, nothing committed.

Tree: F = git archive aba695c + RVT-on-aba695c.patch (sha256 778a432c…, == wt/RVT-FIX's `git diff --binary HEAD`); 3 test files,
+132 / -0 (RVT-FIX said +130: it is 132). Mutants in copy M ($B/mut/RVT-RV/M), restored and filecmp'd; M == F at the end.
Imports printed from the copy's src (PYTHONPATH trap set). Notes: $B/notes/RVT-RV.md; instruments + logs: $B/runs/RVT-RV/.

GREEN: the 8 new test ids 8 passed on F; the 3 whole modules 208 passed. ruff 0.16.9 check + format --check on the 3 files: clean.

RED BY NAME (each run on the 3 whole modules; in EVERY case only new ids failed, the 200 older tests all survived):
- rvF5b round(part,3): long_bars[1100-days],[2762-days-middle],[2762-days-day-2],[999999-days] + every_done_day sweep.
- four-place cut: long_bars[999999-days]. five-place cut: long_bars[999999-days].
- rvD5: two_decimal_day[8.33h],[7.75h]. rvC1: read_as_note_stands_before_its_dates_swapped_note.
- Mine: rvRV1 (T-1) part to 3 significant digits -> long_bars[1100],[2762-middle],[999999] + sweep; rvRV2 (T-2) `_DAY_SUFFIX`
  day `[0-9.]{1,3}` -> both two_decimal_day ids; rvRV3 (T-3) the swap note dropped when the row has a note -> the order test.
  Each failed set was exactly the set my exact arithmetic predicted.

T-1 ORACLE INDEPENDENT: the test's expected day is Fraction + math.floor (never shade_shows), asserted == k. My own Fraction
oracle (arith.py) reproduces every case (3 places: 556/1381/3/16000; 4: only 999999 -> 15800; 5: only 999999 -> 15840).
TRACKED-FILE-SIZED BAR: confirmed independently (MPXJ -> MSPDI, stdlib parse): Large Test File2.mpp UID 7376, 78 %,
2019-04-15 -> 2026-11-06 = 2,762 days, the longest partly-done non-summary bar (Leveled: 2,716).

TEXT (tests/reports/test_onepager_progress_layout.py docstrings; fold in stage E or now, no assert changes):
- X-a: sweep docstring "a part cut to three places is a day off for DOZENS of these k" — exact count is 1,762 of 2,761.
- X-b: "the Large Test File family's longest bar is 2,762 days" — the longest PARTLY-DONE NON-SUMMARY bar; partly-done summary
  bars run 4,335 days (SRC-RV: the reader shades 2,762 at most, i.e. summaries not shaded — testimony, not re-measured).
- X-c: "commands in the builder's notes" (all 3 new docstrings) points at scratchpad notes, which are not durable; no other
  test in the tree uses the phrase.
NOTE N-a: the four- and five-place cuts are caught ONLY by the synthetic 999,999-day case; on the 2,762-day bar they are
equivalent (0 of 2,761 k move; a 4-place cut can move a day only past ~9,900 days, longer than any bar I measured).

UNVERIFIED: the full suite (CI judges); summaries' exclusion from shading (taken from SRC-RV); other 70 tracked files not parsed by me.
