# R12-FIX1 notes (Sonnet) 2026-12-17 16:15-16:2xZ, T = $B/wt/R12 (tests + text only)
T1 W16b +2 ids (wide row second; largest row number first): H9 red [both ids], H10 red [largest first] by name (copies $B/scratch/R12-FIX1/m-*).
T2 new test_w16b_the_risk_register_s_width_and_grid_are_refused_by_its_own_name (2 ids): H11 red [20 x 1,048,576], H12 red [16,385 wide].
T3 new test_w1_every_codec_name_python_knows_that_is_not_spelled_utf_8_is_refused (population: encodings aliases keys+values+module names, +hyphen spellings, minus UTF-8 any case; >400): E13 red by name.
N4 new test_n4_the_restore_workbook_s_widest_sheet_stays_under_the_grid_budget: RESTORE_COLUMNS=20 red; =19 green.
X1 intake.py docstring; X2 session_payload comment + bounds docstring (measured); X3 W13 docstring; X4 comment above _check_rows; X5 test_schedule_read docstring.
Anti-weakening: no assert removed/changed (diff vs V1's G copy removed lines = docstrings + one ids list only); AST of both src files equal to G's but for docstrings/comments.
Gate: ruff check ., ruff format --check ., mypy src/, bandit exit 0 green; 4 touched files 109 passed.
