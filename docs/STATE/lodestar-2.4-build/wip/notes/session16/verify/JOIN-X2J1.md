# JOIN-X2J1 — notes (JOIN fixer, R-108 J1 + X2). Started 2026-12-11T04:29:06Z
- Read: _COMMON-S16.md, STAGE-RULES.md, A181 R-97..R-100, A182 whole (R-101..R-114), LS.md, LX.md, LX-V2.json J1/X2.
- T = wt/JOIN (detached 2abbacab, lanes S+X staged). Scratch: scratch/JOIN-X2J1/.
## In progress: QC-3 assumptions, then J1 test, then X2.
## QC-3 assumptions (2026-12-11T04:31:41Z) — each attacked on the unchanged T
- A-X2a "on T the switch reaches page bars, every PPTX, every PDF, every Excel export": MEASURED TRUE (probes/x2_measure.py, re-runnable):
  after POST /marking u/c/u: /onepager, /onepager-compare, /launch bars 2 of 2 = the sentence; pptx onepager+compare slide strips (2,0);
  pdf onepager+compare pages (2,0) via pdftotext; xlsx onepager(6 sheets), compare(11), onepager-template, risks-template: every sheet
  header+footer = UNC / ADR-0113. Server _get has exactly these 4 PPTX/PDF + 4 XLSX download routes (grep Content-Disposition/_download). HELD.
- A-X2b "a test pins the toast words today": grep tests/ for 'now carry', 'page bars', 'Marked ' -> 0 pins. FELL: no pin to move;
  the pin is ADDED in the new module (brief's alternative).
- A-X2c PDF text readable without poppler: inflated content stream holds '(Unclassified \225 no CUI controls asserted) Tj' (probes/pdf_raw.py). HELD.
- A-J1a record's today cell is B7 of the sheet holding <t>today</t> on both exports (probes/rec_cell.py). HELD.
- A-J1b (LX alone leaves a CUI list under Unclassified header after the typed-date restore) and A-J1c (T refuses, session unchanged):
  measured by the new test itself on a scratch copy of LX (scratch/JOIN-X2J1/lx = cp of LX src/tests/pyproject) and on T — below.
## Built (2026-12-11T04:33:51Z)
- NEW tests/lodestar/test_lodestar_join_restore_marking.py: J1 test (8 cases: session unclassified|cui x timeline|compare x form|fetch),
  J1 control (untyped record restores, raises to CUI, workbook ADR-0113 over the list: 2 cases), X2 toast+carriers (fetch|form: 2 cases).
- X2: src/schedule_forensics/web/lodestar_actions.py toast -> "Marked {word} — the page bars and every PowerPoint, PDF and Excel export now carry it."
  (old words kept in the test module's TOAST comment). No existing pin moved (none existed: grep).
## Red / green pairs
- T before X2 edit: 1 failed, 11 passed (toast fetch-route red by its words). After: 12 passed.
- Lane X alone (scratch/JOIN-X2J1/lx = cp of wt/LX src+tests+pyproject, new file copied in): 9 failed, 3 passed —
  4 x "…the CUI list a failed restore left on the session is exported under ['Unclassified • no CUI controls asserted']" (unclassified cases),
  4 x "the refused file's list reached the workbook" (cui cases), toast words red; controls + form-route carriers green.
- Mutants (copies scratch/JOIN-X2J1/m1..m4, logs m*.log):
  m1 data date judged AFTER the session writes (E-14-F1 order, narrow revert): 8 failed, by the same two messages as LX.
  m2 session_payload.py reverted whole to HEAD (pre-lane-S): 8 failed, same.
  m3 toast's old words: 1 failed (toast fetch-route, by its words).
  m4 Timeline PDF hard-wired to the CUI sentence: 2 failed (AssertionError: /export/pdf/onepager) — the toast's PDF claim has teeth.
## Gate: running in background (scratch/JOIN-X2J1/gate/summary.txt)
## Gate (2026-12-11T04:40:51Z) — every test file naming lodestar_actions / /api/marking / "/marking" / "Marking switched" (25 files, one per run; scratch/JOIN-X2J1/gate/summary.txt):
all green except tests/lodestar/test_lodestar_pyz.py 2 failed (test_committed_pyz_is_byte_identical_to_a_fresh_build,
test_members_are_exactly_the_allowlist_and_each_is_its_source_verbatim) = lockstep, REBUILD NEEDED (already red from lanes S/X' archive members).
ruff check . All checks passed; ruff format --check . 2363 already formatted; mypy src/ Success (195 files); bandit exit 0.
3.10: py_compile of lodestar_actions.py ok; an archive built into scratch (LODESTAR-join.pyz, NOT lodestar/) run under 3.10.20 gives the new toast (probes/toast310.py).
## UNVERIFIED: none of the J1 probe of LX-V2 (scratch gone) was re-run as such — re-created as the new test (its description), run on a copy of LX.
## DONE. Next step: none (lead reads the diff; RETURN written).
