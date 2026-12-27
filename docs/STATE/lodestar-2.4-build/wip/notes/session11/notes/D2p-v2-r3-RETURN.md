# D2p-v2-r3 RETURN (wt/D2p @ 52435142 + diff, not edited). uptime 08:28, load 2.9
STATUS: FIX-NEEDED. One test is too weak. The product is correct.

DEFECT
1. The mark threshold is only tested down to 0.1755 pt. My mutant MG (`px < p.x1 - 0.1`) survives: `probes/runmut.sh MG_mark_gap_010 - <progress file>` printed "41 passed in 23.26s". A real layout reaches it: a bar from 2000-01-01 to 2030-12-31, done to the day before, has x1-px 0.0732. Under MG my reader printed "nearly-31y: nearly31 marks 0 want 1" (build: 0). Fix: a T2 case with a gap near 0, such as a 200-year bar (0.0116) or px = x1 - 1e-6.

WHAT I RAN (scratch/D2p-v2-r3; import printed)
- My own DOM reader `probes/r3.py`, in Chromium, 4 views. It covered every deck14 page, two nearly bars, c1, c2-change, c3 and t3. Result: "TOTAL PROBLEMS 0".
  - The key is --viz-3 on every page.
  - The nearly bars draw 1 mark.
  - Span, mark, DS and run follow R-24.
  - Every band equals its chip.
  - Controls: HEAD 630, X16 2, X17 1.
- X16 "2 failed" [deck-page-2|3]; pre-fix file "35 passed".
- X17 "4 failed" [nearly-*]; pre-fix file "8 passed".
- Build "41 passed".
- My own mutants, each red by name: MA (tone), MB (box from the last lane), MF (lane index), MC (0.18), MD (rounded), ME (done_part).
- page_space schedule_case "33 passed"; ruff and format clean.

UNVERIFIED: DS vertical centre 0.225 pt off (tolerance 0.6); print.
