# R-merge notes (2026-12-06)
- 01:40Z copy t = HEAD 1425f526 (src/tests == 1807d003: `git diff --stat 1807d003 HEAD -- src tests tools lodestar pyproject.toml` empty); import proven t/src/schedule_forensics/__init__.py.
- READ WHOLE: JUDGE-D, JUDGE-P, PLAN-10, P-PLAN, REVISION-D2a-L6, D2a-r2, P0 (planP), _COMMON-P, _COMMON-D2, D2t (plan9), _COMMON-10 (head), S9-lead tail, S8-lead tail, CONTRACT rulings 19-28 + D6.
- PROBE probes/frac4136.py, wit.py (committed SSI pair = Large Test File + Leveled; NO Java): LTF in progress 270, summaries in progress 162, non-summary with Stop 108, frac min 0.002597 max 0.996289; Leveled 108, 0.002599..0.992861.
  UID 4136 LTF 80% frac 0.275048; Leveled 83% 0.276462 (finish 16:48). UID 4593 LTF 1% 0.002597, Leveled 0.002599. UID 6997 LTF 51% 0.737582, Leveled 49% 0.712773.
  => in-suite witnesses for T-01 (4593: date rule draws nothing; fraction draws a sliver) and the legend (6997).
- FINDING (mine): JUDGE-D row 8 "done_part set only 0<%<100 non-summary" + row 9 "cell only when set" + row 4 "no summary shading" collide at 100 % SUMMARIES: the record has no summary flag, so a restore can't tell a complete summary from a complete task. Default (L-1): 100 % shaded whole from the percent for every item (A175); summaries in progress unshaded. Alternative costs a record carrier.
- FINDING: pack() bar = (x_of(start), max(x_of(finish), xs+3)) then window cut + 3-pt relocation (onepager.py pack). Day-space window test exact except a 3-pt-floored bar cut at the window's left edge (JUDGE-D row 7 corner).
- ORDER chosen: G1 {D2a, P0, D2t} G2 {Pa, D2b, D2c} G3 {Px, D2p} G4 {Pb, Pq} G5 {Pj, D2e} G6 {Pe}.
- 01:5xZ QC-3 ON MY OWN PLAN — FELL: plan10's no-Stop sentence in the schedule document's notes. READ `web/lodestar_schedule.py::schedule_sentences` docstring: "the ONE function that writes them, from what its record carries … so a restored document says what the live one said (G35)"; its only caller is document() (grep `schedule_sentences(` → one call). A count of "in-progress tasks with no Stop" needs the schedule; from the record a restore cannot tell a no-Stop task from an in-progress SUMMARY (no summary flag; 162 in-progress summaries in the SSI LTF, probes/frac4136.py) → the restored note would differ (G35). => L-6 default REVERSED: no such sentence (Law 2 draws nothing; A175's lost-record sentence stays). Alternative named in PLAN-R.

## D2t brief (written)
- Probes from plan9 gone; re-derived with $B/scratch/R-merge/probes/tone.py on HEAD copy: ties = exactly the 4 channels
  (dark-1 b 223, bright-3 b 249, print-3 b 249, apollo-7 g 171); min inside:tone 6.57 polaris:jarvis (plan9 said 6.56 — round vs
  half-up), min separation 1.067 lodestar:contrast, min mark 4.78 polaris:daylight. HELD.
- test_onepager_bar_ink.py 12 passed on HEAD copy. test_target_and_theme's "complete token set" only counts header/grid tokens: HELD.
- Readers of the sheets: 10 test files (grep); browser ones (axis_titles_visual, lodestar_frame_browser) left to D2p.
- Finding for lead: polaris:daylight tones are DARKER than hues (white inside ink → black pole) — rule-correct, but not "lighter".
- P0.md: F-1 stub wording fixed (green on stub; teeth = Pa's mutant); case built via page_space_population.workbook/session.
- G1 briefs complete: _COMMON-R.txt, D2a.md, P0.md, D2t.md. Next: handback.
