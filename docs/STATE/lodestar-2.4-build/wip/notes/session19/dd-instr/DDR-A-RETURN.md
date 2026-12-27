# DDR-A RETURN (session 19, lead A185) — document: $B/dd/ATTACK-DDR.md; notes: $B/notes/DDR-A.md
status: DONE (nothing tracked edited, nothing committed / pushed; worktrees removed at the end)
1 APPLY ORDER — SURVIVED: DD-v3 on f197e16 "a1 CLEAN"; on +P-B ONE failed hunk lodestar_studio.js:797 -> `git apply -3` rc=0, no markers;
  R12 live diff vs DD: disjoint, no failure; R3 FAILS page_model (lodestar_studio.py:691), R4 FAILS _preview (server.py:897) -> keep both
  edits (saved patches/R34-on-DD-resolved+Q10b.patch, clean on f197e16+DD and on P-B+R12+DD). Order P -> R1+R2 -> DD -> R3+R4 holds.
  b1 (DD+R3+R4+Q10b): ruff clean, mypy 2.5.0 "Success: no issues found in 195 source files", 12 pin files green, interop 21,
  R3's known pin 1 failed (as designed).
2 KNOWN CONFLICT — FELL for DD alone, SURVIVED combined: DD-only `TOTAL {'entry500': 1, 'route500': 35}` + `TOTAL2 {'route500': 40}`
  + /api/today 500; DD+R3+R4+Q10b `{'entry500': 0, 'route500': 0}`, `TOTAL2 {'route500': 0}`, each refusal by name, echoed=False.
  Q10b's record-key bound NECESSARY: m_noQ10b (R-proto-v2 + DD) `TOTAL2 {'route500': 40}`; with it "untouched: True".
  9999-06-30 / 9999-12-31 / 0001-01-01 never crash (too far): witnesses must use e.g. 9999-03-01. No unbounded door found.
3 TYPED DATE WINS — SURVIVED: typed.py 34 pass on DD (state, takeaway, legend, record, reload, new load, /api/today, Swap, restore,
  Title-only); t0 control "22 pass / 14 fail". TEETH: MT2 (typed ignored on Timeline) "2 failed, 23 passed" (only W9, T7p).
4 ALERT — FELL (PRODUCT): "FAIL A typed date: alert still shows … got=False" (W6 guarded by onepager_today is None);
  "FAIL A restored reversed pair" = L1's cost (PRIOR's date in no export byte: law1_w6.py).
6 NUMBERS: 72 files, 67 status, differ 0, named 274, K moves exactly Hard_File.mpp + golden Hard_File 2->1 (= typed geometry on t0);
  shaded 10,375 (my instrument) vs DD's 8,688; census script lost; K_moves [] at clock 2027-06-30. pyz under 3.10 -I == 3.13
  (md5 2c4f8199…). TEXT: set_today docstring + OnePagerSession comment false under DD.
lead_ruling_needed: Rule F1 (W6 alert must show under a typed date — PRODUCT) and F2 (R4 must ADD Q10b's record-key bound — 40 HTTP 500s without it), plus N3/N4 (typed-wins witness; commit the census with a pinned clock) before DD / R3+R4 build.
