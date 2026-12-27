# LS-V1 RETURN — lane S, first verifier (checkout wt/LS @ 1bd831ae; no tracked file edited)

**STATUS: FINDINGS.** Items 1-7 HOLD as built: each defect reproduced on the pre-fix archive, gone on one rebuilt in a copy (Python 3.10; 3.13 identical for items 4, 7). REBUILD NEEDED.

**PRODUCT (1, beside the lane, pre-existing; old = new).** F1: a record whose marking is present but neither word (`CUI`, empty, `Unclassified`) restores a CUI export into an Unclassified session, marking unchanged, sentence silent on it. `probes/p7.py`.

**TEETH on a LAW 1 guard (2).** T1: the PATH rule taking a relative-NAMED folder for gio / py / powershell / xdg-open survives (tools 13, bridge 263 passed; `rel/gio`, `rel/xdg-open` RAN). T2: the opener's PATH keeping such a folder survives.
**Other survivors.** T3 the opener's `except OSError`; T4 success banner as a warning.
**TEXT.** X1: server.py calls the no-metadata, no-Origin request "a program on this machine"; a browser without fetch metadata sends it too.

**Mutants.** 34 in a copy: 30 red by name (every family of the brief), 4 survive.
**N6 SETTLED: not LODESTAR.** Its own process tree under strace, 18 starts: one socket, bound 127.0.0.1, connect() 0. Lane tests alone: loopback only. The google refusals: 53 of 58 proxy sockets owned by the FULL Chromium of `lanep/probes/A/dlg/run_ls.py`. (No `ss` here.)

**Gate.** Lane files 18 / 11 / 1 / 13 / 35, txlog 63, 18 more files green; pyz 2 lockstep reds; ruff, format, mypy (195), bandit rc 0; py310 11 passed on the fresh archive.

**NOTES.** N1 Windows: `webbrowser.open` falls back to bare-name browsers when `os.startfile` fails (simulated). N3 a window ending 9999-12-31 answers 500.

**UNVERIFIED.** Windows, macOS; a real xdg-open; other browsers; 3.11 / 3.12; an edited PDF record.

**LEAD:** rule F1's remedy; rule N1 (close or record).
Detail: `notes/LS-V1.md`, `LS-V1.json`.
