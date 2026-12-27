# LS-V2 RETURN — lane S, second verifier (wt/LS @ 1bd831ae; nothing edited), 2026-12-11 01:15Z

**STATUS: FINDINGS.** Items 1-7 and fixer 1's work HOLD (each original defect red on the old archive, gone on one rebuilt in a copy; 3.10 to 3.13). REBUILD NEEDED.

**PRODUCT (1), LAW 1, R-103 — F1.** A JSON record with NO marking key (PowerPoint record, PDF) restores a CUI export into an Unclassified session: marking unchanged, sentence silent. 16 of 16 raw; 4 of 4 through the page in Chromium. The workbook and the record-less deck default to CUI. R-103 (b): 48 archives read — no writer ever omits the key: the premise stands.

**TEETH on a LAW 1 guard (6):** M1, M2 (the rule's Windows branch for py / powershell: no test runs it), M3 (padded `unclassified ` lowers), M5 / M6 (an absent marking defaults to unclassified, workbook / deck), M14 (opener's PATH: one relative name sampled). **Other (2):** M11, M15. 42 mutants, 34 red by name.

**TEXT (2).** X1 "never the working folder": a FULL PATH entry naming it runs `./gio`, `./xdg-open`. X2.

**NOTES.** N3 = a crash AFTER a correct restore (`plot_window`). H1 / H2 hangs. D1: 3.10 and 3.13 differ on 119 deep-nesting cases of 3,284. D2. P1: a POST with neither fetch metadata nor Origin switches the marking. G1, W1, E1.

**Held.** Chromium: 79 of 79 new foreign vectors refused; rebinding Host 400; 127.0.0.1 only under 13 flag sets; win32 opener matches CPython's source (simulated).

**Gate.** 22 files green; pyz lockstep pair red; ruff, format, mypy, bandit rc 0; py310 11 passed.

**UNVERIFIED.** Windows, macOS; real xdg-open; other browsers.

**LEAD:** (1) X1 — pass a full-path working folder over, or fix the words? (2) D1 / D2 / H1 / H2 / P1 — this round or backlog?
Detail: `notes/LS-V2.md`, `.json`.
