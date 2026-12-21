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
- 20:2xZ OPERATOR (verbatim, on 'merge 2.8.0 first, or fix the bands first'): "Fix the bands first". So band strength joins 2.8.0: new test build 3 and a PASS before the merge. White/Grey stays 2.8.1.
- Correction (QC-2): B-A-NOTES' "Gold 2.50, Teal 3.18, Orange 3.32 on white" is wrong. Recomputed: 3.25, 4.15, 4.33. The README line pushed in
  `ffa2c91` that rested on it is corrected.
- Band strength, measured (`PART-C-band-strength.py.txt`, five views, ten hues). PROPOSED, waiting for the operator's yes on a picture:
  band 7 % -> 16 % (today's name-block strength), name block 16 % -> 28 %, screen AND exports.
  - Text on the band stays readable: at 16 % the lowest is 4.29:1 (status red in Bright, the data-date line and slip arrows, graphics)
    and 4.59:1 (muted text, Dark).
  - Bars: at 16 % nine of ten hues keep 3:1 against their own band in Bright; only Gold falls short (2.76). In the
    dark views Blue, Purple, Rose and Olive fall short with today's shades; the least-lighter-shade rule re-run at 16 % fixes
    them (Dark k = 11, 12, 12, 6). Gold: the exports already outline every item in white (3.25:1); the screen has no outline
    and would gain one in the slide's ground.
  - Seen on the mock-up: the labels' white halo shows more on a stronger band. To judge in the build.
  - Cost: export bytes MOVE (a default session is no longer byte-identical to 2.7.0), so the integrator's proof must be redone with one named
    class, "band tint", and the byte pins re-pinned once.
- OPERATOR approved the picture (verbatim): "Build these bands". 16 % / 28 %, screen, PowerPoint and PDF.
