# D2p-builder RETURN — BUILT (wt/D2p @ 52435142; uptime 03:05, load ~2)
CHANGED: `lodestar_slide.js` — span (bar copy clipped x0..progress_x, `--viz-H-done`) + mark (iff px<x1, max(x0,px-1)..px) right
after the bar, `lss-glyph` + bar style, aria-hidden; clip ids `lss-pc-<serial>-<i>`, lazy `<defs>` after the ground; slack
`tspan.lss-slack` after the delta; legend `progress` (10x5 viz-3 + left 6 tone, no mark) / `slack` ("DS" centred x+5, legend pt);
laneHue from `ln.color` (F-2). `lodestar_studio.css` — mark ink `var(--bar-ink,var(--accent-contrast))` (R-24: D2c inside_ink;
inside_ink, equals --viz-H-contrast with date_runs on), `.lss-slack` muted/inside bar ink, `.lss-legend-ds`. `page_space_painters`
SYMBOL_CLASSES += lss-legend-ds (R-23). Studio `_SVG_SWEEP` (text+tspan; is-in vs bar AND span) + twin. NEW progress test (27).
Page-space: T11 (33 cases), census, twin.
RED/GREEN: progress HEAD "22 failed, 5 passed" (5 = T4 absence, red via M5) -> "27 passed"; T11 HEAD "22 failed, 12 passed" ->
"34 passed"; R-23 smoke label_on_glyph 6 -> 0; T13 old sweep "AssertionError: []" -> green; no-op twins red (3).
MUTANTS (red by name): M1 T1+T1(v), M2 T5, M3 T2, M4 T7[11-lanes|deck-page-4], M5 T4[before-window|first-day], M6 T9.
MUST-HOLD green; tripwire "22 passed"; guards 493 passed; installer wheel lockstep red + pyz 2 lockstep reds =
REBUILD NEEDED: lodestar_slide.js, lodestar_studio.css (scratch rebuild: green; py310 "11 passed"). Gate clean.
NUMBERS (stage E): span x0..progress_x; mark max(x0,px-1)..px iff px<x1; legend left 6 pt, box 10x5 at cy-2.5; DS at x+5, baseline
cy+0.35*legend_pt; F-2 PAL[color%6]; T1(v) worst channel 0 all views (TOL 2); WCAG 4.5 over span (5 views).
LAW 1 (stage E): run/target/extras textContent only, no `<b>`, sentinel absent (T10); no slack/done part in title/aria-label;
spans/marks aria-hidden; nothing drawn without progress_x.
OWNS-CHANGE: none.
UNVERIFIED: clip under reveal scaleX (tests reduced motion); `test_a_schedule_session_with_scripting_on_is_one_page_load` failed
once under load (alone + whole re-run green; same helper as the known race). Findings: pptx paints slack on a risk row, the oracle
does not (none today); browser Bright tones are lighter than the hue (D2t tokens), pptx darker.
