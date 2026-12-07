# R20-v RETURN — FIX-NEEDED (one surviving material mutant; wt/G2 never edited)
Import printed every run: wt/G2/src (scratch runs: scratch/R20-v/<copy>/src). Py 3.13.18, pytest 9.1.1, pytest-cov 7.1.0, coverage 7.18.0.

**(a)** CI cmd scoped (00:42, load 0.44): lp11 min 0.690 s, stress 4.572 s, child untraced, parent traced True, "2 passed" (fail-under 17% = scoping). No cov (00:42, 0.58): 0.677 / 4.377 s, "2 passed".
**(b)** Code read: subprocess tracing = a1_coverage.pth (COVERAGE_PROCESS_START/_CONFIG; patch=subprocess sets _CONFIG; patch=execv only hits os.exec*, not subprocess), pytest-cov<=6 pytest-cov.pth (COV_CORE_SOURCE). pytest-cov 7.1.0 sets none. Probe (scratch/R20-v/probe): KEPT child traced (CTracer) under COVERAGE_PROCESS_START, patch=subprocess(+execv,fork,_exit), pytest-cov 5.0.0 (venv5); STRIPPED untraced in all. Under CI default, KEPT is also untraced.
**(c)** M1 keep-env: red BY NAME `[False, False, False] == [True, True, True]` under PROCESS_START, patch=subprocess, pytest-cov 5.0.0; GREEN under CI default (equivalent there: no variable exists). M3 `[4, 4, 4] == [5, 5, 5]` red. M4 `{'items': 186...} == {'items': 185...}` red. M5 sleep 2.5 s (< bound) `3.2009... <= 3.0` red; sleep 6 s stress `10.3287... <= 10.0` red. M6 first-run: green (0.782 s); NOT equivalent (first up to 25% over min), survives on 3x slack.

**Defects**
1. M2 (no `_em.cache_clear()`) SURVIVES and is MATERIAL on stress: base min 4.187 s vs mutant `times 4.171, 1.698, 1.885 s, min 1.698 s` "1 passed" (LP11 immaterial: 0.685 vs 0.647). R-20's "COLD each run" is unasserted. Proven fix (scratch/R20-v/fixp): child records `op._em.cache_info().currsize` before each timing, parent asserts `== [0]*3`: green; with M2 red by name `[0, 37392, 37392] == [0, 0, 0]`.

**(d)** Whole file `--cov` "23 passed in 580.27s" (fail-under 25% = scoping); no cov "23 passed in 248.99s"; test_record_2_2 "22 passed"; ruff check "All checks passed!"; format "1854 files already formatted".
**UNVERIFIED**: CI runner timing; 3.11/Windows; sys.monitoring positive (sysmon fell back to CTracer).
