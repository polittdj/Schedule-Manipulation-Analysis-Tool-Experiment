# R12-FIX1 RETURN — 2026-12-17 16:18Z — status DONE; lead_ruling_needed: (empty)
Notes: $B/notes/R12-FIX1.md. Tests + text only; no src code line changed (AST of intake.py and session_payload.py equal to V1's copy but for docstrings/comments).
T1 W16b +2 ids: H9 RED (both new ids), H10 RED (the largest-first id).  T2 risks width + grid test: H11 RED [20 x 1,048,576], H12 RED [16,385 wide].
T3 population test over every codec alias (>400 names): E13 RED by name.  N4 pin: RESTORE_COLUMNS=20 RED, =19 green.
X1-X5 texts done. Gate: ruff/format/mypy/bandit green; 4 touched test files 109 passed; test_schedule_read -k bad_value 23 passed.
Not run: whole test_schedule_read (docstring-only edit), py310 archive (no src code change; lead rebuilds the archive).
Note: E13 mutant also reddened test_w4 in the copy (copy lacks tracked fixtures); the named red is the T3 test.
