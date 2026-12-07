DRAFT at e3c2e81 before G2 - the attacker re-checks every AFTER-G2 line at the G2 head
# Brief D2p (PLAN-R, G3) — THE BROWSER PAINTERS: the finished part (span + mark), the slack run, two legend kinds, F-2

id `D2p` · G3 beside Px (no shared file) · after D2b, D2c · worktree `$B/wt/D2p` at the G2 carried-in head the lead names (else STOP) ·
notes `$B/notes/D2p.md` · scratch `$B/scratch/D2p/`. **Read `$B/planR/briefs/_COMMON-R2.txt` WHOLE (part of this brief; THE A177
BLOCK wins), then `$B/planR/LEAD-RULINGS-A176.md` WHOLE.** Base: plan9 `D2-PLAN.md` b.3 (span, DONE MARK, reveal), b.5, b.6, b.7a and
plan9's D2p brief, as amended here; plan10's D2p header (`paint` draws ONE slide). `docs/DESIGN-SYSTEM.md`, the `ui-change` DoD.
Planner's probes (re-run): `$B/scratch/D2p-brief/probes/` `heads.py`, `cmp_head.py` (+`cmp_head_lib.py`), `excel_pct.py`,
`paint_head.py`, `sweep_head.py`, `server_sched.py` (`cd <tree> && PYTHONPATH=$PWD/src:$PWD/tests:$PWD/tests/lodestar python -u <p>`),
`node jsfns.js <tree>`; `readers.txt`.

## You OWN (exactly)
`src/schedule_forensics/web/static/lodestar_slide.js`, `onepager.js`, `onepager_compare.js`, `lodestar_studio.css`, `app.css`;
`tests/lodestar/test_lodestar_page_space_browser.py`, `tests/web/test_onepager_page_space_browser.py`,
`tests/lodestar/test_lodestar_studio_browser.py`, NEW `tests/lodestar/test_lodestar_progress_browser.py`. Anything more:
`OWNS-CHANGE REQUESTED: <file> because <printed line>`, and STOP that part (none foreseen: tokens D2t's, oracle D2b's, pager Pb/Pj's).

## IN — anchors BY NAME (grep each in your worktree first)
`lodestar_slide.js`: `PAL`, `el`, `laneHue`, `laneColor`, `laneInk`, `doneBadge`, `legend` (its `if/else`, the lane-chip `else`),
`paint` (item loop: `origin`, bar `rect class "lss-glyph"`, `doneBadge(g, p.done_x…)`, `dateRuns`, the `tspan class "lss-delta…"`),
`window.LSSlide`. `onepager.js`/`onepager_compare.js`: `laneVar`, `laneInk`, `doneBadge`, `label`, `paint` (bar `class "op-bar"`),
legend `else if (e.kind !== "link")`, `SFOnePager`/`SFOnePagerCompare`. CSS: `.lss-label.is-in`, `.lss-delta`, `.lss-legend-new`,
`.lss.is-reveal .lss-glyph`, `@media print`; `.op-bar,.op-diamond`, `.op-item:hover .op-bar`, `.op-label-in`, `.opc-delta`.
Tests: `_SVG_SWEEP`, `_sweep`, `_contrast_failures`, `VIEWS` (studio); `_served`, `_PAINT`, `_open`, `_measure`, `_report`,
`_laid_out` (page-space files); `_INSIDE_INK`, `_contrast`, `_ink_problems`, `THEMES`. Layout (D2a, at HEAD): `Placed`/`PlacedCompare`
`progress`, `progress_x`, `slack`, `done_part`; `Lane.color` (`li % LANE_COLORS`), `Lane.index`; `op.PROGRESS_LEGEND`; legend kinds
`progress`, `slack` (color −1). Fixtures (read-only): `test_onepager_schedule_tables` `_task`, `_mspdi`, `_pair`, `_at`, `APART`,
`STAGE`, `PHASE`, `UNSELECTED`; Stop after `</Finish>`. Tokens (D2t): `--viz-N-done`, `--viz-N-contrast`, `--text-muted`;
`--lane-K-done`, `--lane-K-ink`, `--muted`.

## QC-3 — premises EXECUTED on `git archive e3c2e81` (`$B/scratch/D2p-brief/t`; import `…/t/src/schedule_forensics/__init__.py`)
- P1 fields carried, run NOT in the label (`cmp_head.py`: pair, target 4, show on, data date 3/10): `progress 100.0 px 386.45… part
  1.0` (= `x1`); `progress 40.0 px 294.9677876774193 part 0.388889 slack 'DS 0.00 d (was 0.00 d, +0.00 d)' inside True`; legend
  `('progress', 'Shaded: work done through the Stop date'), ('slack', 'DS: driving slack to Activity 4 (working days)')`;
  `LABEL 'Activity 2' [] delta ''`.
- P2 HEAD's painter on it (`paint_head.py`): `compare legend [… ['progress', 'rect', 'var(--viz-6)'], ['slack', 'rect',
  'var(--viz-6)']]` (the lane-chip `else`); `done-span/mark/clipPath elements 0 tspans 0`; `first .lss-glyph fill per item
  ['var(--viz-3)', …]` (the bar).
- P3 F-2 (`heads.py`): `lane 10 color 0 band PAL[index%6] 4 chip PAL[color%6] 3`; painted `band[10] var(--viz-4) chip[10]
  var(--viz-3)`. POLARIS² reads `laneVar(ln.color)` already: no F-2 there.
- P4 POLARIS²'s fallback (`jsfns.js`): `polaris laneVar(-1) -> var(--lane-0)` (no such token).
- P5 POLARIS² never holds a percent: `/onepager/upload` → `load_list` → `read_list` (Excel; no restore route in `web/app.py`);
  `excel_pct.py` with a "100%" cell: `percents {None} … complete {True}`, `progress_x set 0`, no `progress` entry. `percent=` is set
  only at `web/lodestar_schedule.py:218` and `session_payload.py:513`. POLARIS²'s pages never reach the new code at HEAD.
- P6 the WCAG sweep is blind (`sweep_head.py`): a tspan in the ground's colour AND a `lss-glyph lss-done-span` copy after the bar,
  filled in its `is-in` label's ink → `sweep after plants []` (it reads `text` fills; `is-in` judged on the FIRST `.lss-glyph`).
- P7 tokens: 30 `--viz-N-done` (print block included), 40 `--lane-K-done`. Archive members: `lodestar_slide.js`,
  `lodestar_studio.css`; NOT `onepager*.js`, `app.css`.
- P8 tests read an item's FIRST shape: `SVG_UNDER(…".lss-glyph")`, `querySelector('rect.lss-glyph')` (page-space), `_centre`
  (studio); `.op-bar` is COUNTED (`test_onepager_browser.py:75`, `_compare_browser.py:91`, `:297`). So span/mark go AFTER the bar,
  never class `op-bar`; `lss-done-span` is not the token `lss-done`.
- P9 a bare schedule upload draws nothing (`server_sched.py`: `upload status 303 … layout items progress_x [] legend []`, no mapping
  step); paint PYTHON-BUILT layouts with `LSSlide.paint` (`pageerrors []`) on a VISIBLE slide (example loaded first, else `['no slide
  text']`). The example list has no percent (P10): today's view sweep never sees a span.
- AFTER-G2 (Pa): a deck page is a `layout_json`/`compare_layout_json` dict `paint` draws unchanged; page k's `Lane.color` = DECK
  index % `LANE_COLORS` (read `Lane(` in `build_deck`); no new per-item field to paint. A page-local colour: F-2 holds, say so.
- AFTER-G2 (D2b): `oracle.scene()` glyph kinds `done-span`/`done-mark`; the label box text includes the run, so `dom_scene` names a
  painter that drops it; `pop.schedule_cases()`/`build_schedule(case)` (≥ 28 layouts); no new painter role. Record each name found.
- AFTER-G2 (D2c): the exporters' legend glyphs (`progress`: 10 × 5 in `LANE_PALETTE[0]`, left 6 pt `LANE_TONE[0]`, a mark or not;
  `slack`: "DS" face/ink), span `x0..px`, mark `max(x0, px − 1)..px`. Copy D2c's geometry number for number; a difference: STOP, report.

## BUILD (draw ONLY what the layout gives — never a part, percent or date of your own: L-1, L-15, L-16, LAW 2)
1. SPAN (`lodestar_slide.js`): a non-risk, non-milestone item with `p.x0 != null` and `p.progress_x != null`, right after the bar:
   `<clipPath id="lss-pc-<serial>-<i>"><rect x=x0 y=y−barH/2 width=progress_x−x0 height=barH>` (in one `<defs>` per svg) and a COPY
   of the bar (x, y, width, height, `rx 1.2`) `class="lss-glyph lss-done-span"`, `fill=var(--viz-H-done)` (H = `laneHue`),
   `style=origin` (grows WITH its bar, [D2B-06]), `clip-path=url(#…)`, `aria-hidden`. `serial` bumps per `paint`: K pages, a repaint on
   an arrow press (operator Q2 — the pager is Pb/Pj's) and print of every page never share an id.
2. MARK iff `progress_x < x1` strictly (none at 100 %): clip `…-m` `max(x0, progress_x − 1)..progress_x` × the bar's height, a second
   copy `class="lss-glyph lss-done-mark"` in `laneInk` (`--viz-H-contrast`), the bar's `style`, `aria-hidden`. Z: bar, span, mark,
   check, dates, label.
3. RUN iff `p.slack`: after the last line and the delta, `el("tspan", {class: "lss-slack"}, " " + p.slack)` (textContent — LAW 1);
   never `is-st-*`.
4. LEGEND, both BEFORE the chip `else`: `progress` → 10 × 5 box (`rx 1`) in `--viz-PAL[0]`, left 6 pt in `--viz-PAL[0]-done` (+ the
   mark iff D2c draws one); `slack` → `<text class="lss-legend-ds">DS</text>` as `new` draws NEW. Text = `e.label` (no word typed).
5. F-2 (L-12): `laneHue` = `PAL[((ln.color % 6) + 6) % 6]` when `color` is a number, else the index (an older layout) — bands,
   name blocks, summaries, items, inks and tones follow; colour 0 is the first hue as in the exporters' `LANE_PALETTE[color % 10]`.
6. `lodestar_studio.css`: `.lss-done-span,.lss-done-mark{stroke:none;pointer-events:none}`; `.lss-slack{font-family:var(--font-mono);
   font-weight:600;fill:var(--text-muted)}`; `.lss-label.is-in .lss-slack{fill:var(--bar-ink,var(--accent-contrast))}`;
   `.lss-legend-ds` (mono, 5px, 600, `--text-muted`). No `visibility`, tokens only; print uses D2t's print tokens
   (`print-color-adjust:exact` on `#lsSlide svg` — verify).
7. POLARIS² (`onepager.js` 1, 2, 4; `onepager_compare.js` 1-4): `op-pc-…`/`opc-pc-…`, `op-done-span`, `op-done-mark`,
   `opc-done-span`, `opc-done-mark`, `opc-slack`, `opc-legend-ds`; tone `--lane-K-done`, mark `--lane-K-ink` (K of the bar's
   `laneVar`); legend box `--lane-1`/`--lane-1-done`. `app.css`: the span takes `.op-bar`'s rest/hover stroke (LOOK: outline
   unbroken), the mark none; `.opc-slack{font-weight:600;fill:var(--muted)}`, `.op-label-in .opc-slack{fill:var(--bar-ink,
   var(--panel))}`. LEAD-DECIDE (P5): no POLARIS² page reaches this today; DEFAULT build it (five painters alike; `--lane-0` is a
   latent defect), tested on schedule JSON. No `<title>` gains anything.
8. `ui-change` DoD: four LODESTAR views + print, four POLARIS² themes; `node --check` each `.js`, one per call.

## TESTS (each SEEN red first, command + summary line in notes; ONE browser at a time; expected values = the LAYOUT's fields,
## never a witness literal (A177: all SUPERSEDED); legend words read `op.PROGRESS_LEGEND`)
NEW `test_lodestar_progress_browser.py` — fresh `LodestarServer` as `_served`; a Python-built schedule pair (inside- and outside-label
bars with a Stop, a complete task, a complete SUMMARY, no-Stop 50 %, a milestone, a done point before a window's left edge
(`done_part` set, `progress_x` None), one EXACTLY on its first day (L-16), selected extras, target + show + change) painted by `LSSlide.paint`:
- T1 `test_the_slide_paints_one_done_span_per_shaded_item_inside_its_bar[timeline|compare]`: (i) span count == items with
  `progress_x`; (ii) `clip-path` names a clipPath in the SAME svg; (iii) its rect `x == x0`, `width == progress_x − x0`, y/height
  the bar's (±0.01); (iv) the copy equals the bar; (v) per view, pixel at `(x0+px)/2` = resolved tone, at `(px+x1)/2` = hue (±2 per
  channel — measure, report). No box test ([D2B-01]). RED at HEAD: 0 (P2).
- T2 `…one_done_mark_per_bar_done_short_of_its_end`: count == `progress_x < x1`; clip `max(x0, px−1)..px`; fill == resolved
  `--viz-H-contrast`; none on the complete bar. RED: 0.
- T3 `…span_and_mark_grow_with_their_bar_and_the_bar_stays_first`: `lss-glyph` + the bar's `style`; each item's FIRST `.lss-glyph` is
  the bar (`var(--viz-N)`) — P8's pin; twin: span inserted before the bar → red.
- T4 `test_nothing_is_painted_where_the_layout_gives_nothing[…]`: complete summary (L-1), no Stop, milestone, before-window,
  first-day: no span/mark by key. Twin M5.
- T5 `test_the_slack_run_follows_the_label_in_the_neutral_ink`: last tspan of the last line = `" " + slack`; fill == resolved
  `--text-muted` outside, the group's `--bar-ink` inside; no `is-st-*`. RED: tspans 0.
- T6 `test_the_legend_paints_progress_and_slack_with_their_own_glyphs` (D2c's geometry; no lane-chip fill). RED: `var(--viz-6)` (P2).
- T7 `test_a_swimlane_band_takes_its_legend_chips_hue[11-lanes]` (F-2). RED: `band[10] var(--viz-4) chip[10] var(--viz-3)`.
- T8 `test_every_text_over_a_done_span_reaches_wcag_aa[dark|bright|contrast|console|print]`: T13's sweep on this slide (example
  loaded, then painted; print = `emulate_media`) `== []`. Twin (`srv.assets` patch of `lodestar_tokens.css`): one `--viz-N-done` set
  to its ink → named; HEAD's sweep on that twin → `[]`.
- T9 `test_two_paints_never_share_a_clip_id`: two hosts + a repaint → ids unique in the document, each `url(#…)` inside its own svg.
- T10 LAW 1 `test_the_marks_reach_the_slide_as_text_only`: extra + target name `Area & "Team" <b>'s`, sentinel `S1<b>&"'` in an
  UNSELECTED field → no `b` element, sentinel absent from `svg.outerHTML`; no `<title>`/`aria-label` holds the run or a done part.
`test_lodestar_page_space_browser.py`: T11 `test_every_schedule_case_as_painted_keeps_the_page[<ident>]` (AFTER-G2: D2b's cases):
`painted.problems == []`, `unplaced`/`misplaced` empty, span/mark counts per owner == the oracle's glyphs. RED on HEAD's painter
(dropped run, 0 spans); twin `test_mutation_a_painter_that_drops_the_slack_run_is_named` (`patch`).
`test_onepager_page_space_browser.py`: T12 `test_the_polaris_painters_draw_what_a_schedule_layout_gives[timeline|compare]` — a
schedule layout's JSON through `_PAINT`: T1/T2 with `op-`/`opc-` names, `.op-bar` count unchanged, no `var(--lane-0)`. RED: 0, `--lane-0`
(P4). `_INSIDE_INK` gains the span's fill: every inside text ≥ 4.5 on bar AND tone, four themes (daylight DARKER, Q3/L-14). Twin:
`page.route` rewrites `sf-themes.css` in memory (daylight `--lane-1-done` white) → named.
`test_lodestar_studio_browser.py`: T13 `_SVG_SWEEP` judges every `text` AND `tspan` by its own fill, an `is-in` text against its bar
AND its group's `.lss-done-span` (the lower ratio); `test_every_text_reaches_wcag_aa_in_every_view` and its twins unchanged; NEW
`test_mutation_a_run_or_a_span_the_old_sweep_could_not_see_is_named` (P6's two plants → both named).

## MUTANTS (cap 6; in memory or a scratch copy; each red BY NAME)
M1 span unclipped → T1 (iii)/(v). M2 run classed `is-st-slipped` → T5. M3 mark at `<=` → T2. M4 `laneHue` on `ln.index` → T7.
M5 span from `done_part` when `progress_x` is null → T4[before-window], [first-day]. M6 clip id without the serial → T9.

## MUST HOLD (planner's guess — the lead's set decides; grep `tests/` for every class/id/function you change; one file at a time, timed)
Your three edited files; `test_lodestar_frame_browser`, `_glyph_table_browser`, `_schedule_card_browser`, `_page_hygiene_browser`,
`_schedule_page_browser` (flake `…left_to_navigate_are_counted`: re-run ALONE); `tests/web/test_axis_titles_visual.py`;
`test_onepager_bar_ink.py` (91); the five POLARIS² browser files (env-only `caption_browser …[3]`/`[40]`); the 44 source readers in
`probes/readers.txt`; tripwire `test_record_2_2.py` (`22 passed`). `test_lodestar_pyz.py` lockstep EXPECTED red: REBUILD NEEDED.

## RENDERS (budget 10; `chrome_kwargs()`; `$B/scratch/D2p/shots/`; LOOK, one line each)
Schedule Compare with spans, marks, runs, extras, target: LODESTAR Dark, Bright, High contrast, Console, print (5); POLARIS² Compare
from JSON, daylight + console (2); legend close-up Dark, Bright (2); the 11-lane slide (1). Per LODESTAR view: is the finished part
told from the rest without the mark and with it; does a date or name inside a bar stay readable across the mark.

## NUMBERS and LAW 1 — stage E (list each in your RETURN)
NUMBERS: span exactly `x0..progress_x`; mark `max(x0, progress_x − 1)..progress_x` iff `progress_x < x1`; the legend's 6 pt (as D2c);
F-2's `PAL[color % 6]`; T1(v)'s measured tolerance. LAW 1: run, target name, extras as textContent only (T10); nothing of slack or a
done part in a `<title>`/`aria-label`; spans/marks `aria-hidden`; nothing drawn the layout does not carry.

## RETURN (≤ 300 words; `$B/notes/D2p-RETURN.md` and as your answer) — the common list, plus each AFTER-G2 line as found; T1(v)'s
worst channel per view; render paths, one line each; the mutants' red names; "REBUILD NEEDED: lodestar_slide.js, lodestar_studio.css".

## WHAT FELL
1. plan9/plan10 "Polaris²'s two pages get span, mark and legend" as a LIVE feature — FALSE at HEAD (P5); L-14 / operator Q3 bears on
   no POLARIS² page today. Built by default (item 7, LEAD-DECIDE), tested on schedule JSON.
2. plan9 "(v) a wide bar at 40 %" and every witness fraction — percent no longer places `progress_x` (L-15/L-15a); expectations are
   the layout's own fields (A177).
3. plan9 legend "Shaded: % complete" — `PROGRESS_LEGEND` (operator Q1) via `e.label`; no summary is shaded (A176 L-1).
4. plan9 "if `_sweep` judges against the bar, say so" — settled (P6): blind to tspans and spans; D2p extends it (T13).
5. plan9 "a pair through the REAL server as `plan()`" — a bare upload draws nothing (P9).
6. plan9 "G3 alone, after D2t"; plan10 "G7 with P6b; P6c re-owns the CSS; the 2-slide host test to D2e'" — PLAN-R: beside Px; D2t at
   HEAD (P7); Pb (G4) owns `lodestar_studio.css` next and the hosts; D2p pins ids unique per paint (T9).
7. JUDGE-P F-2 "Pe renders it" — L-12: fixed red-first here (T7); Pe looks.
8. plan9 "Polaris² tones lighter" — daylight DARKER on hues 1, 3, 4, 7, 8, 9, 10 (D2t): no test says "lighter".
UNVERIFIED: T1(v)'s anti-aliasing; a date crossing the mark; the clip under the reveal's `scaleX` (tests run reduced motion); inside
ink on the tone with the date-runs switch OFF (`--bar-ink` only with `L.date_runs`; on in the product); every AFTER-G2 line.


## LEAD AMENDMENTS (A177, 2026-12-07) — LEAD-RULINGS-A177.md R-21 to R-25 WIN over every line above. Head = 52435142 (G2 pushed); worktree $B/wt/D2p.
