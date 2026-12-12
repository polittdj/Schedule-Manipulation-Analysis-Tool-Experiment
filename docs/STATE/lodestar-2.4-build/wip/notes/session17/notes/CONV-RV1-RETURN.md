# CONV-RV1 RETURN (lane CONV loop-1 re-verifier, R-143; Opus 5.5; edited nothing). STATUS: PASS. Notes: notes/CONV-RV1.md
- DIFF: FIX1 changed only `lodestar/mpp_bridge.py` (F1 in `_identity`: a second spelling is a difference; X1: `_NONE_OURS`,
  no `_MPXJ_WAY` on the passed-over refusal, start line = the refusal's own sentence) plus tests F1/F2/X1, N2 (archive child:
  exactly one line per conversion), N4 (T12's exact match). Only what R-143 orders; no other assert moved (whole test diff read).
- MUTANTS (each re-created by me from its description; T's tests against a copy of src; scratch/CONV-RV1/mut/run.log): M1-M15
  (M9 lockstep in a repo copy), V1a, V1b, V2(=M12), V3-V8, MF1, MF2(=V1b), MF2b, MF2c, MX1a-c, MN2a, MN2b(=M14), MN4: ALL RED
  BY NAME. V1b, which survived in CONV-V1, is killed now by F2[lib/mpxj-16.2.0.jar]. MF1b equivalent (agreed). My own: RV1 (no
  `_MPXJ_WAY` on any refusal) red; RV2 (line once per process) red on T5; RV3 (2nd-spelling check for lib/ only) survives:
  equivalent in effect (NOTE: the only pinned class is hashed at its exact name).
- CENSUS (my own driver, real bridge, real Java 21): 29 .mpp "5340 / 166 / 4" (43 MSPDI 3348/99/5); daee665 vs T 0 of 72
  differ (rows, repr, counts); T 3.10 from an archive built into scratch (sha256 9ee0cddb…) with mpxj/ beside it == 3.13,
  0 of 72; 29/29 converted by db634566…. test_schedule_splits 243 passed, 0 skipped; bridge 263; pin 51.
- BROWSER: deck 13, frame 49, page_space 76, progress 45, schedule_page 161 + 1 timeout under another chain's browser ->
  re-run alone: passed. All green.
- NOTE (TEXT, minor): F1's sentence calls our correctly spelled jar the "extra" one (sorting puts upper case first).
UNVERIFIED: Windows itself (F1 simulated); the operator's file; a real race in the hash-to-load window (Q13 limit).
