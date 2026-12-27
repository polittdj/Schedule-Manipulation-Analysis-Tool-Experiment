# D2c-v2-r1 notes (second independent verifier). started
- import proven: wt/D2c/src/schedule_forensics/__init__.py; HEAD copy scratch/D2c-v2-r1/head (git archive e3c2e81 + new test file).
- RED on HEAD src: `142 failed, 12 passed in 11.04s` (12 = alt-text pins x4, no-run x2, INS span x2, SLK/INS marks x4). GREEN on build: `154 passed in 8.90s`.
- counts span/mark: TL 4/2, CMP 4/3, SSI-T 5/4, SSI-C 5/4, SLK 1/0, INS 0/0. LANE_TONE printed = the ten; min ink:tone 8.37, mark:hue 4.78.
- LENS A probe (probes/lensA.py, out/lensA.out): every span/mark/legend/slack glyph read from deck XML + inflated PDF matches Placed and by-hand; only "mismatch" TL1 by-hand 3/7 day px 219.354839 vs layout 219.354758 (8e-5 pt: layout's 6-place part, D2a's, not D2c). Window first-day (3/5): nothing, legend absent when lone; 3/4: shown. k=0 part, 50% summary w/ Stop: nothing.
- Z0 probe (zbytes.py): 0% TL/CMP pptx+pdf, in-progress-no-Stop TL: HEAD==build bytes. Z1/Z2/Z3 `10 passed, 89 deselected`. record_2_2 `22 passed`.
- CSS: daylight hues==LANE_PALETTE and --lane-K-done==LANE_TONE; my tone rule == LANE_TONE.
- MUTANTS (out/mutants.out): X1 span tone+1 (pdf) 5 red span; X2 pdf mark left no max 1 red left_end; X3 pdf slack ink muted 1 red slack_run; X4 pptx slack before delta SURVIVES (no fixture has delta+slack; delta blank on compared rows since ADR-0545 -> equivalent on reachable); X5 pdf DS legend at 5pt SURVIVES (DS size unpinned both exporters; build correct 6.5==legend_pt); X6 pdf empty-clip guard < 1 red; X7 pptx span after check 2 red; X8 pptx mark _INK 4 red; X9 span named Done: 12 red; X10 slack into descr 2 red alt_text[SLK|SSI-C].
- DONE: RETURN written (FIX-NEEDED test-only: DS legend glyph pdf position + size unpinned, X5/X11 survive).
