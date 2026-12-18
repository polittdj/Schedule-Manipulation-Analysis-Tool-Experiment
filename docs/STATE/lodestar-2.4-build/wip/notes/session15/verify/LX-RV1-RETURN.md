# LX-RV1 RETURN — PASS (lane X after fixer 1); REBUILD NEEDED
(a) DIFF: fixer touched only R-97's items — new tests/web/test_workbook_marking_per_request.py; SWITCH_TITLE pin moved BY NAME (old value
in its comment; _title_problem and _OVERCLAIM untouched); tour sentence, switch title, lodestar/README.md, README.md, DESIGN-SYSTEM.md,
the xlsx.py comment (no byte of _CUI_HEADER_FOOTER). server.py / app.py / xlsx.py code identical to verifier 1's tree. No assert deleted or loosened.
(b) MUTANTS: all 24 of LX-V1's run on a copy of the fixed tree (3 files): 23 RED by name; V7 and V11 (T1) now RED in BOTH per_request
tests; V13 survives (equivalent on reachable inputs, N2, unchanged). No LAW-guard survivor.
(c) T1 reproducer (v7_behaviour.py) on T: both directions follow. X1: no shipped "always keep" sentence left (grep).
(d) LX-B's probe_hash on T vs the pristine hashes: 184 exports; CUI 92/92 byte-identical; UNC xlsx 43/43 only sheet XML moved, every sheet
the sentence; 49 other UNC exports identical. 3.10 archive (built in a copy), 54 exports through real routes: 36 CUI = ADR-0113, 18 UNC = sentence.
(e) GATE: 21 files one per run: 20 green; test_lodestar_pyz 2 lockstep reds (expected). ruff 0, format 0, mypy 195 OK, bandit 0. 3.10 probe OK.
STILL STANDING (backlog): TEETH — reverting the tour and lodestar/README to "Excel always keeps CUI" passes 4 test files (nothing pins the
corrected words but the title). NOTES — toast in lodestar_actions.py (lane S) incomplete; stale test comments (_OVERCLAIM, test name,
test_exports docstring); ADR-0540 (a) superseded, for the ADR at close-out; R-97 carry-in order (lane S first or together) stands.
UNVERIFIED: real Excel print; Windows/macOS.
lead_ruling_needed: none.
