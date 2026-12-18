# D2p-fix-v2-r3 notes (start 08:37Z)
- edit made; ruff clean
- file: tests/lodestar/test_lodestar_progress_browser.py only (pre-fix copy scratch/D2p-fix-v2-r3/pre-fix.py)
- added NEARLY31 + _NEAR table (name, dates, done part, short share by hand); _nearly(kind); _MARKED["nearly31"]; T2 asserts done_part == literal, |gap - short*width| < 1e-6, 0 < gap < 0.1 (nearly31) / 0.5 (nearly)
- layout: nearly31 x0 112.0 x1 943.9265 px 943.8533 gap 0.07321 (hand 0.000088*831.93 = 0.07321); nearly gap 0.17552
- RED MG (scratch/D2p-fix-v2-r3/red.MG_mark_gap_010.txt): 4 failed [nearly31-dark|bright|contrast|console], 12 passed; reason "one day short of 31 years: 0 marks"
- RED X17 (red.X17.txt): 8 failed [nearly-*, nearly31-*]
- case-shape teeth: nearly31 with 2018 dates -> abs-gap assert red (0.1023 > 1e-6)
- GREEN wt/D2p whole file: 45 passed (IMPORT wt/D2p/src); ruff check + format --check clean
