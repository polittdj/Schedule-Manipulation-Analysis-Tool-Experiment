# DD-RV2 notes (session 20, lead A186). Re-verify of DD-FIX3 on T = wt/DD. 02:35Z-02:52Z (`date -u`)
- Read whole: S19-ROUND2.md, DD-V2-RETURN.md, DD-FIX3-RETURN.md, DD-FIX3.md, DD-V2's mut.py; T's diff against the DD-final tree whole.
- Base tree (f197e16 + DD-final-on-f197e16.patch, private index) = a8d19f95 (== DD-V2's recorded tree). T tree = ba9df9ed.
  Diff: ONE file, tests/lodestar/test_lodestar_status_date.py, +294 / -4; the 4 removed lines are the V4 Excel test's docstring.
  Saved: runs/DD-RV2/T-vs-final.diff.
- Oracles in the new tests re-checked by my own ElementTree read: Hard_File 2026-07-07T17:00, Hard_File_updated 2026-08-11T17:00,
  Hard_File_updated2 2026-09-10T17:00, TP1 2026-03-31T17:00, TP2 2026-04-06T07:00, LTF 2025-02-07T17:00 (1 stamp). All literals match.
- T whole module: runs/DD-RV2/WHOLE-T.txt `73 passed in 239.62s` (IMPORT = T's src).
- Mutants: runs/DD-RV2/p/mut.py (DD-V2's seven survivors copied VERBATIM, checked by exec-compare; my own M1a M1b M2a M2b M2c M3a
  M3b M4a M4b), copies under mut/DD-RV2/<name>/. Chain: runs/DD-RV2/p/chain.sh -> runs/DD-RV2/mut/<name>.txt + CHAIN.txt.
- Patch: patches/DD-final2-on-f197e16.patch sha256 9b65b348...; f197e16 + patch (git apply --cached) tree = ba9df9ed == T;
  and applied to a git-archive export of f197e16: 18 changed files and every tracked file byte-identical to T.
- T after == before: tree ba9df9ed, `git status --short` 18 lines.
