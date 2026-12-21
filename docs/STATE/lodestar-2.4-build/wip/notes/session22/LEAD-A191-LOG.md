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
- **A0's verdict (Fable 5.2, effort high, `VERIFY-A191-fable.json`): V-A190-1..8 all HOLD.** 8 new findings. Lead ruling **R-A191-A**: since test build 3
  is needed anyway (the bands), everything cheap is fixed before it, not disclosed.
  - R-A191-1 (TEETH, LAW 1: nothing tested the marking bars' lift above a tall menu) -> `test_in_a_short_window_no_open_menu_covers_a_marking_bar`.
  - R-A191-2 (TEETH) and -3 (TEETH) -> two tests in `test_lodestar_hand_items.py`. -7 and -8 (TEETH, constructed) -> tests there too.
  - R-A191-4 (TEXT, "added by hand" twice) and -5 (PRODUCT, constructed: the restore door) -> fixed in src, red first.
  - R-A191-6 (hand items only, mark off: "Source: Added by hand") is KEPT and disclosed: the slide has no other source, and a slide with no stated
    source is worse than one that names it.
  - Mutants on a scratch copy: M18 2 red, M15b 2, RX_lf 1, the restore door 8, LW13 2, the outline rule 5, RV5e (below).
- Band change, proof: 761-case population, old tints put back: 2,283 of 2,283 files identical to 88a683f7. As built: 761 xlsx identical; 761 pptx
  differ and are identical once the "Lane:" / "Lane label:" fills are blanked; 761 pdf differ. No digest re-pinned: tests holding an earlier
  tree's bytes render with 2.7's two tints (`tints_of_2_7`, tests/conftest.py).
- Re-verify of the band diff (Opus, on `c3b613c`), first finding acted on: the page painted the name block OVER the band, so it was seen at 39.5 %
  where the exports have 28 %. `.lss-namebg` is .1429 now, seen at 28 %; a pixel test in four views and print, red first (10 of 10).
- The re-verify's full return (6 findings, claims 2, 3, 4 and 5 HOLD, 1 and 6 failed in part), and lead ruling **R-A191-B**:
  - R2-1 (name block seen at 39.5 % on the page) -> fixed above; the operator was told 28 %, and the exports they saw have 28 %.
  - R2-2 (TEETH: the `tints_of_2_7` fixture hid five of six call sites going back to 2.7's strengths; 1,735 tests passed) ->
    `tests/reports/test_onepager_band_tints.py` reads the fills out of the files, no fixture; the six sites go red one at a time, 6 of 6.
  - R2-3, R2-4 (README) -> fixed. R2-6 (stale "7 %" in two comments) -> fixed.
  - R2-5 (on Compare a PRIOR ghost wholly under its CURRENT bar is a hairline, .15 pt of it outside the outline) -> ACCEPTED and disclosed: the
    exports have always had this geometry, and the arrow and the change summary still say the move.
