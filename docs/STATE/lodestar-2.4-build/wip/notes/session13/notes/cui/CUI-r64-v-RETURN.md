# CUI-r64-v RETURN — independent re-verify of R-64's round (W @ 3d3536c7 + uncommitted) · PASS (0 defects)
W NOT edited. Runs, probes, outputs: /tmp/claude-0/s/307120090921/scratchpad/build/scratch/CUI-r64-v/ (run.sh, queue.sh, mk.py = CSS mutant trees t_*, mkrm.py = reader mutants in rm/, law1.py, first_probe.py, *.out). Notes: notes/cui/CUI-r64-v.md. Every pytest printed FILE = that tree's own src (W: wt/cui/src).
## (a) Diff HEAD..W (every line read)
- Four files only: the module, ADR-0565, HANDOFF, SESSION-LOG. No src/, no base.css.
- Asserts: HEAD 45, W 54. All 45 byte-identical; 9 new (2 replace-count, 2x n>=PAGES, 2x faults==, 2x raises, the hand-built alphas==). The only code line removed is the old "illegible" message (no test asserted it). `_judge` unchanged.
- `_faults` before: {no marking, band holds X not want, raw ink <4.5:1}. After: the same + {size <7.5 pt} + {composited ink <4.5:1}. At alpha 1 the composite is the raw ink; below 1 it moves toward the ground. Never looser.
## (b) Alpha (own scratch trees, base.css mutated on disk)
- rgba(0,0,0,.06), both boxes: 10 contract tests red by name (every_sheet x4, unclassified, spanish, legibly x4): "illegible: ink (0.00, 0.00, 0.00) at alpha 0.06 over (1.00, 1.00, 1.00) prints as …".
  - HEAD's own module on the same tree passes all 10: red-before-green reproduced.
  - The new twin is red by name under the no-composite reader mutant (`assert [] == [...1.1:1]`), and under an inverted composite and a `_faults` that forces alpha 1.
- alpha .5: my arithmetic gives gray 0.50 at 3.98:1, below the contract's 4.5:1, so the check MUST go red. It does: "prints as (0.50, 0.50, 0.50), 4.0:1". The threshold is at alpha ≈ .53.
- `opacity:.06` on both margin boxes: 11 passed. The 14 mm band rasters (100 dpi) are byte-identical to W's on all 64 sheets of law1.py's prints (dark=882, darkest=0). Chromium ignores it: EQUIVALENT.
## (c) R-64's mutants (own copies, default fonts, contract subset): every one red by name
- 1 pt: 10 "marking is 1.0 pt". 7 pt: 10 "7.0 pt". alpha .06: 10, see (b). #fff: 10 "illegible: ink (0.67…) at alpha 1.00".
- Page strings swapped: 11 "the top margin holds [...]" (+ the strings test). text-indent -3000px: 10 "no marking at the top/bottom".
- max-height 1px: 10 "no marking at the top". `@page{margin-bottom:0}`: 10 "the bottom margin holds […]" / "no marking at the bottom".
- Reader mutants: `gs` ignored is red on the twin x2 and on the hand-built test. Q not restoring, q saving 1.0, a form not inheriting, and last-instead-of-lowest are each red on the hand-built test by its dict.
## (d) Module whole
- W: 30 passed on default fonts (93 s) and under CI's fonts-ci3.conf (87 s).
- Red copy (231cc3bf base.css, cmp-identical): 29 failed, 1 passed, 1 error, on default fonts (/help 21 sheets) AND CI fonts (/help 22). Contract tests red by name "sheet i of n: no marking at the top". The 1 pass is the hand-built reader test.
## (e) Counts in the four documents: all equal what I measured
- 30 collected / 30 passed under both font sets; red copy 29 failed / 1 passed / 1 error.
- Previous `_faults` gave 0 faults on the alpha PDF: 21 sheets, Letter and A4 (A4 /help = 21 measured).
- The alpha bands hold no pixel darker than 240: true on 64/64 of my own a06 sheets.
- The mutant lists and the five reader mutants are as stated.
## (f) Gate
- ruff 0.16.9 `check .` 0; `format --check .` 0 (1483 files).
- State-docs + standing-rules + a0923 doc: 13 passed, 16 xfailed. HANDOFF 8,255 B, one (prior); ADR-0565 highest, in both docs.
## (g) LAW 1 on the product (own poppler oracle, independent of `_Paper`)
- /help (21) and /analysis/TP5_LongSpan_Synthetic (11, via POST /upload), Letter and A4: 0 faults. Every sheet's top and bottom band words = "Controlled Unclassified Information • CUI" uppercased; glyph box 13.64 pt; band raster 882 dark px, darkest 0.
- Teeth: the red tree gives 384 faults (every band empty); the a06 tree gives 128 (text there, raster dark=0, darkest 240).
## Nits / RECORD (not defects)
1. The reader mutant "first run's alpha instead of the lowest" survives: hand-built line 70 is .25 then .5, so the test pins only "not the last". It is equivalent on real inputs: first_probe.py found 0 mixed-alpha lines in 18 Chromium PDFs (468 band lines; alphas {0.0588, 1.0}). Cheap fix if wanted: three runs .5/.25/.5.
2. ADR: "the 1 error is the mutation twins' teardown, which cannot find the block". Measured: the module browser's close re-raises the scanline twin's route assert ("the scanline rule is not where the mutation expects it").
3. Unchanged earlier nits: "42 sheet-bands" and "sheets 2-21" are default-font counts (CI: 44, 2-22); "tests/installer 75 passed" is the builder's env.
4. Recorded by the fixer, shown by no mutant here: the ground's own alpha, and an inline ExtGState.
lead_ruling_needed: none
