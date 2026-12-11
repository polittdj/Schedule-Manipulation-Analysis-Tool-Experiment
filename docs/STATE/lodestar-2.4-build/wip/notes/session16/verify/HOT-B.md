# HOT-B — builder of the POLARIS print hotfix (DESIGN-H-v3 v5), lead A182
Start 2026-12-11T05:17:55Z. T = wt/HOT (detached a6e81648, clean at start: status empty, nothing cached).
Read whole: _COMMON-S16, STAGE-RULES, R-100 (A181), R-101/R-104/R-112/R-116 (A182), lanes/HOT.md, DESIGN-H-v3, H-v3.patch.
Scratch: $B/scratch/HOT-B/
## Progress
### QC-3 (before any edit), 05:20Z-05:40Z — scratch trees: scratch/HOT-B/{main,v4,v5} = `git archive HEAD` of T (+ H-v3.patch for v5; v4 = v5 minus the 3 Z lines). v5 base.css cmp == H-D3's prototype.
- Import proof: `PYTHONPATH=T/src:T/tests python -c "import schedule_forensics as s; print(s.__file__)"` -> `.../wt/HOT/src/schedule_forensics/__init__.py`.
- A1 defect red on main, CHEAP route (H-A2 wtC.py/rdC.py, margin 0 injected): `help-L-0 sheets 23 no_top 2..23 no_bot 1..23`; `zoom175-L-0 35 no_top 2..34`; `zoom09-A5-0 37 no_top 2..37`; guarded 175 % `sheets 1` marked (hgt 24.63, main's bar wraps). SURVIVED.
- A2 defect red on main, REAL DIALOG (drvC.py, xvfb-run, full Chromium 1243, ticket read back `margins 1 (None) Letter 100 hf False bg False`): `main-help-L-None sheets 23 no_top 2..23 no_bot 1..23`. SURVIVED.
- A3 RULE Z (newest premise): cheap route v4 `zoom175-L-0 43 no_top 1..43 hgt []`, v4 guarded 175 % `no_top 1 hgt []`; v5 `zoom175-L-0 26 no_top '' no_bot '' hgt 20.88`, guarded `hgt 20.88` whole; v4 0.9 A5 `39, hgt 12.9` vs v5 `44, hgt 14.33` (Z also restores 100 % at 0.9). REAL DIALOG: `v4-z175-help-L-None 43 no_top 1..43`; `v5-z175-help-L-None 26 all marked` = `v5-help-L-None 26`. SURVIVED (red on v4, green on v5, both routes).
- A3b theme.js is the only root-zoom setter (`grep style.zoom`: theme.js:74, :97, inline, not !important) -> an author `!important` print rule outranks it. SURVIVED.
