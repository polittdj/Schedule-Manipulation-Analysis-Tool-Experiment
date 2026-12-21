# Lead A191 log (LODESTAR 2.8.0 close-out), started 2026-12-21 20:10Z
- Branch head at start `a7150cf7`; every commit after `5c4335f2` is A190's and touches notes only (diffed). `main` = `290c518`.
- `git diff 6a2a02e3 88a683f7` is empty: a verify of one covers the other.
- A0: one Fable 5.2 re-verifier (effort high) on worktree `/home/user/wt/a191-frozen` (88a683f7); its scratch and NOTES.md in
  `/home/user/wt/a191-verify/`.
- A, done before its verdict (nothing in it depends on the verdict): VERSION 2.8.0, pyproject 1.0.324, README (2.8.0, Limits of 2.8,
  "Not in 2.8"), USER-GUIDE (2.7 and 2.8), the version pins, the pyz. ADR-0580 and the state docs are drafted in the scratchpad.
- Part C diagnosed early (`PART-C-band-probe.py.txt`): the band runs the full width at 7 % in 2.7.0 and in 2.8. Bright: 2.8's band is a
  little stronger. Dark, High contrast and Console: 2.8's is FAINTER (about 40-75 % of 2.7's distance from the ground),
  because item 11's lane hues are darker than the old --viz hues. PowerPoint and PDF: bytes unchanged. Not a missing band; a side effect
  of item 11 that no builder or verifier disclosed. Goes into ADR-0580's limits; the fix is Part C's band strength (2.8.1).
- The three A188 branches are already gone from the remote (`git ls-remote`, 20:11Z).
- The operator's .exe request (20:2xZ): Part F of NEXT-LEAD-PROMPT.md.
