# D2p-v2-r2 RETURN — second verify (NUMBERS), wt/D2p @ 52435142 + diff. uptime 06:22, load 1.9
STATUS: FIX-NEEDED. The product is correct. Two tests are missing.

DEFECTS (probes in scratch/D2p-v2-r2/probes)
1. Mutant X16 survives. It colours the progress legend key from the slide's FIRST SWIMLANE (`laneHue(L,0)`) instead of colour 0. Tests: progress "35 passed"; page_space `-k schedule_case` "33 passed". My oracle: "legend progress: box hue / tone colour" on deck14 pages 2-3, where lane 0 has colour 3 (20 problems). Fix: test T6's key on a deck page.
2. Mutant X17 survives. It draws the mark only when `px < x1 - 0.5`. A real long bar one day short of done (`mine:nearly`, x1-px = 0.175 pt) gives "0 marks, want 1"; the tests still read 35 / 33 passed. Fix: add that case to T2.

WHAT I RAN
- LENS A: my own DOM oracle in Chromium (oracle.js). Scope: 48 layouts (D2b's 33 and my own: cuts, a sub-1-pt span, 11 and 13 lanes, every deck14 page, `nearly`), in 4 views + print. Result: "TOTAL PROBLEMS 0" (331 spans, 300 marks; lowest contrast 4.85). HEAD's painter: 2400 problems.
- REAL PRINT (page.pdf, poppler at 384 dpi): 170 samples, 0 bad, 1 page each. HEAD: 82 bad.
- RED/GREEN: progress HEAD "30 failed, 5 passed" → "35 passed". Studio new mutation test red with the old sweep.
- My mutants red by name: X4 (T11 c2-target-255/1000), X7 (T7, colour 0 falsy), X9 (T6), X14 (T8 bright/print), X18 (T1, T6).
- GATE clean (ruff, format 1938, mypy 195, bandit 0, node). Tripwire "22 passed". Guards "493 passed, 2 skipped". Installer: wheel lockstep only. Pyz: 2 lockstep reds (slide.js, studio.css). REBUILD NEEDED.
- Must-holds and name-files green, except `test_r10…[jarvis]` (red on HEAD too).

FINDINGS
- With date_runs off, `--accent-contrast` over Bright/print tones is 1.89–2.46:1. Unreachable: `DATE_RUNS` is always True.

UNVERIFIED: paper on a physical printer.
