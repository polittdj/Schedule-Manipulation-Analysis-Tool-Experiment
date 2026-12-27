# R20-fix-v notes
- 01:07 read RULINGS (R-9, R-20), R20-v-RETURN (1 defect: M2 cold unasserted), R20-fix notes/RETURN. versions pytest-cov 7.1.0 coverage 7.18.0 pytest 9.1.1; a1_coverage.pth read (COVERAGE_PROCESS_START/CONFIG); pytest_cov/*.py: no environ/COV_CORE.
- applied fix: child records op._em.cache_info().currsize after clear, parent asserts == [0]*3, printed 'memo at start'.
- scratch m2: copy with cache_clear removed
- scratch m2: copy with cache_clear removed
- M2 red (01:07, load 0.47, no cov, scratch m2): lp11 'assert [0, 1376, 1376] == [0, 0, 0]'; stress 'assert [0, 37392, 37392] == [0, 0, 0]' (times 4.635, 2.080, 1.855 min 1.855 - the defect material)
- GREEN --cov (01:07:29 load 0.54): lp11 memo [0,0,0] slides [4,4,4] 0.727,0.697,0.741 min 0.697; stress 6.005,4.579,4.968 min 4.579; 2 passed 26.82s
- GREEN no cov (01:07:56 load 0.72): lp11 0.928,1.053,0.797 min 0.797; stress 5.466,5.115,4.677 min 4.677; 2 passed
- TWINS (scratch/R20-fix-v/tw_*, each from current G2):
  tw_bound no cov (01:08:43 load 0.53): `assert 0.7578177049945225 <= 0.001`, `assert 4.439912319998257 <= 0.001`, "2 failed"
  tw_sleep4 --cov (01:09:06 load 0.69): lp11 4.797,4.726,4.768 -> `assert 4.726115769000899 <= 3.0` FAILED big_schedule
  tw_sleep11 --cov (01:09:29 load 0.70): stress 17.364,16.662,17.373 -> `assert 16.66180041500047 <= 10.0` FAILED stress_list
  tw_nostrip, COVERAGE_PROCESS_START=pyproject, --cov (01:10:27 load 0.60): child coverage imported True, `assert [False, False, False] == [True, True, True]` FAILED big_schedule
- real tree + COVERAGE_PROCESS_START --cov (01:10:52 load 0.58): lp11 untraced, min 0.697, 1 passed
- whole file --cov (01:11:08-01:21:11, load ~1.0): lp11 0.688,0.685,0.734 min 0.685; stress 4.480,4.568,5.697 min 4.480; memo [0,0,0]; "23 passed in 602.03s"
- ruff check . "All checks passed!"; ruff format --check . "1854 files already formatted"; test_record_2_2 "22 passed in 2.15s" (01:21:18 load 0.85)
- wt/G2/.coverage dated 01:01 predates me (my runs used COVERAGE_FILE in scratch); gitignored.
