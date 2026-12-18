# D2p-v2 RETURN: second verify (NUMBERS) of D2p, wt/D2p @ 52435142 + diff. uptime 04:52, load 1.1
STATUS: FIX-NEEDED. There is one test gap. The product is correct.

DEFECT
1. Mutant MV9 survives. It deletes `.lss-done-mark{fill}`, so the mark falls back to SVG's default black.
   - Runs: progress test "27 passed"; page_space `-k schedule` "34 passed".
   - Cause: T2 checks the mark's ink only in Bright, where the inside ink #000000 is the same as the default.
   - Dark (#070B11) and Console (#02110F) differ: my oracle prints "problems 9" in each.
   - Fix: run T2 in every view (tests only).

OWN ORACLE (pixels, DPR 4; notes/D2p-v2.md)
- Scope: 42 layouts (own edge cases, D2b's 33, 11 lanes, a 3-page deck) × 4 views + print.
- Bars: 3795 bars match `x0` / `progress_x` / `x1` and the bar's height. The 3515 bars the layout does not shade show no tone.
- Legend: the progress box is 10 × 5, left 6 in the tone, no mark. The DS glyph is bold, muted, at legend size, centred within 0.18 pt.
- F-2: 345 lanes have edge colour == chip colour.
- LAW 1: clean.
- Lowest inside-text contrast: 4.85.
- Problems: 0 in the four views. Print has 37, all of them my oracle's hide missing the data-date line.
- HEAD's painter fails the same oracle with 240 problems.
- Reveal under scaleX: 54 checks, 0 problems (previously UNVERIFIED).

RED / GREEN (HEAD src → build)
- progress: "22 failed, 5 passed" → "27 passed".
- page_space: "23 failed, 53 passed" → "76 passed".
- With the old sweep: "2 failed" → studio "80 passed".

MUTANTS, red by name: MV1, MV2 (T6), MV4 (T7), MV5 (T1(v), T2), MV6 (T1), MV12 (T11 `c2-target-255`).

GATE clean. Tripwire "22 passed". Guards "493 passed, 2 skipped". Installer and pyz: lockstep reds only. REBUILD NEEDED. Must-hold files green.

FINDINGS: about 11 inside texts per view sit over the 1-pt mark (R-3). Browser tones `--viz-PAL[c%6]-done` are not pptx's `LANE_TONE[c%10]` (pre-existing).

UNVERIFIED: paper print. NUMBERS / LAW 1 for stage E: all of the above.
