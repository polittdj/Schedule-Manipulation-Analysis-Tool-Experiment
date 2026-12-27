# D2p-v2-r1 RETURN: second verify, NUMBERS, of D2p (wt/D2p @ 52435142 + diff, fix-v2 included). uptime 05:33, load 1.9
STATUS: FIX-NEEDED. The product is correct; one test gap.

DEFECT
1. Mutant R2 survives. It takes the span's tone from the lane's slide position (`PAL[p.lane % 6]`) instead of `laneHue`. Command: `probes/mutants.py` (scratch `mut/`).
   - Runs under R2: progress red only on the twin whose anchor moved (`test_mutation_a_span_painted_before_its_bar_is_named`, a no-op); page_space "76 passed in 220.27s"; studio "80 passed in 61.11s".
   - My oracle under R2 prints "CATEGORIES {'fill': 715}", for example "d2b:t3-ssi-timeline-window/dark item 23 … span: fill rgb(199, 180, 255) want rgb(255, 221, 149)".
   - Cause: no test checks a span's colour where position or index mod 6 differs from colour mod 6. T1 and T2 use two lanes, T11 only counts spans, and T7 only checks bands.
   - D2b's t3 and c3 SSI cases each carry 2 such shaded items.
   - Fix (tests only): T11 asserts each span's fill equals the resolved `--viz-PAL[color%6]-done`.

MY OWN ORACLE (`probes/oracle.py`)
- Scope: 45 layouts (D2b's 33, my 4-page Timeline and 5-page Compare decks with 13 lanes, a sub-1-pt span, a LAW 1 pair) × 4 views + print.
- Painted box = element box ∩ clip rect.
- Results:
  - 1535 spans and 370 marks are exact to `progress_x`, in the right tone and ink.
  - 130 runs.
  - 715 lanes: band = chip = PAL[colour%6]. F-2 probe: the 11-lane slide plus every page of three decks, 0 problems; HEAD: 180.
  - Legend: 170 progress keys and 35 DS keys. The DS ink-box centre error is at most 0.085 pt.
  - Lowest contrast over the span: Dark 10.06, Bright and print 8.54, High contrast 11.5, Console 9.97.
  - LAW 1 clean.
- Cross-check against D2c's PPTX file: all 307 spans and 74 marks match, and the legend boxes and DS cell match.
- Totals: "PROBLEMS 0"; HEAD "PROBLEMS 2521", red in every category.

RED/GREEN
- HEAD src + build tests: progress "28 failed, 5 passed"; page_space "23 failed, 12 passed".
- Build: progress 33 passed, studio 80, page_space 76.

MUTANTS, red by name: R1 (legend hue, T6), R3 (DS baseline, T6), R4 (clip half height, T1/T2), R5 (no origin, T1/T3), R6 (slack in `<title>`, T10[compare]). R2 survived (above).

TESTS AND GATE
- Tripwire "22 passed". Guards "493 passed, 2 skipped".
- Installer: wheel lockstep only. Pyz: 2 lockstep reds. REBUILD NEEDED.
- The must-hold files and every file that names a changed name are green.
- ruff, format, mypy ("195"), bandit 0 and node: clean. No assertion was loosened.

UNVERIFIED: paper print.
