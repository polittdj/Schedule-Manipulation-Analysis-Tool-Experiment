# DD-FIX3 notes (session 20, lead A186; R-192). Tests only, tests/lodestar/test_lodestar_status_date.py.
- 01:55Z read S19-ROUND2 + DD-V2-RETURN whole; T = wt/DD; private TMPDIR tmp/DD-FIX3; mutants built by runs/DD-FIX3/p/mut.py
  (DD-V2's mutator, dst mut/DD-FIX3) -> X1 X2 X4a X4b Z2a X14 X15, each one change in a copy of T's src.
- STEP 1 (survive): the PRE-FIX module (runs/DD-FIX3/test_lodestar_status_date.before.py, 62 tests) copied into each mutant;
  chain p/chain_old.sh -> runs/DD-FIX3/OLD.txt.
- STEP 2: witnesses appended ("DD-FIX3" section). Std lane+include `std:Active` through the REAL doors gives the same K as
  DD-V2's injected lane: Compare 3 @2026-09-10 / 2 @2026-12-12, Timeline Hard_File 1 @2026-07-07 / 2 @2026-12-12 (k.py).
- Only existing-assert change: the V4 Excel test's docstring (TEXT-1); old text kept as a comment; assertions untouched.
