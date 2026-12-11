# JOIN-X2J1 — RETURN (R-108 J1 + X2), 2026-12-11 UTC. Notes: notes/JOIN-X2J1.md

STATUS: DONE. REBUILD NEEDED (lodestar_actions.py is an archive member).

BUILT
- J1: NEW `tests/lodestar/test_lodestar_join_restore_marking.py`, run through the real routes on two live LODESTAR servers. One exports a CUI list with its `today` cell typed over (2/7/2025 becomes serial 45695). The other is a session marked unclassified or cui that holds other lists. That session takes the file through the form or fetch restore route, on the timeline or Compare page. Then both list workbooks are read. The rule tested: a workbook that carries the CUI list prints ADR-0113's words; on top of that, nothing of the refused file reaches any workbook, and the refusal is said by name with the session unchanged. Control: the same record with its date untouched restores, raises the session to CUI, and its workbook prints ADR-0113's words over the list.
- X2: the toast in `web/lodestar_actions.py` now reads "Marked {word} — the page bars and every PowerPoint, PDF and Excel export now carry it." I measured that this is true first: the bars on /onepager, /onepager-compare and /launch, 2 PPTX, 2 PDF and 4 XLSX all follow the switch. The pin is ADDED in the new module and checks the words plus each carrier after each switch. No earlier pin existed (grep: 0), so none moved.

RED / GREEN
- T before the X2 edit: 1 failed, 11 passed (the toast). After: 12 passed.
- Copy of lane X alone: 9 failed, 3 passed. The 4 unclassified cases fail with "…exported under ['Unclassified • no CUI controls asserted']". The 4 cui cases fail with "the refused file's list reached the workbook". The toast fails on its words.
- Mutants, each in a copy:
  - m1, the date judged after the session writes: 8 failed, by J1's name.
  - m2, session_payload.py reverted to HEAD: 8 failed, by J1's name.
  - m3, the old toast words: 1 failed.
  - m4, the Timeline PDF hard-wired to CUI: 2 failed.

GATE: 25 test files that name what I changed, one per run: all green except test_lodestar_pyz.py (2 lockstep tests, REBUILD NEEDED). ruff, format, mypy and bandit are clean. A scratch archive run under 3.10.20 shows the new toast.

FILES: src/schedule_forensics/web/lodestar_actions.py; tests/lodestar/test_lodestar_join_restore_marking.py (new, not staged).
UNVERIFIED: LX-V2's own e_probe was not re-run (its scratch is gone). I re-created it from its description as this test.
lead_ruling_needed: none.
