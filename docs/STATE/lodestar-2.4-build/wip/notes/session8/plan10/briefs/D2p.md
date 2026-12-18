# Brief D2p — the three browser painters (PLAN 10: plan9's D2p KEPT, moved after P6)

Your id: `D2p`. Group G7 with P6b (no shared file: P6b owns `lodestar_studio.js` and its new browser test); after G6 (D2b',
D2c, P6a) is carried in. REVISED by P10-revise: P6 is split; P6c re-owns `lodestar_studio.css` and `test_lodestar_studio_browser.py` in G8
AFTER you — keep your CSS classes self-contained and say their names in your return. Read
`$B/plan10/briefs/_COMMON-10.txt` WHOLE first, then plan9's `_COMMON-D2.txt` and plan9's brief BELOW, which stands: `paint(host, L)`
draws one slide; P6's page calls it once per slide — the browser test that a 2-slide schedule shows done spans in BOTH hosts moves
to D2e' (P6b's hosts are built beside you in the same group).
POLARIS²'s painters are unpaged. Never end your turn on a run; ONE browser at a time.

────────────────────────── plan9's brief D2p, as attacked and revised (TESTIMONY under the header above) ──────────────────────────
# Brief D2p — THE THREE BROWSER PAINTERS: the completed span and its mark, the slack run and the two legend kinds on LODESTAR's slide and Polaris²'s two pages (group G3, alone)

Your id: `D2p`. Group G3, ALONE; after G2 (D2b, D2t, D2c) is carried in. Read `$B/plan9/briefs/_COMMON-D2.txt` (part of this brief).
CONTRACT parts: D6, G8, G9, G19 (grep), G38, G49. Plan sections (b.3), (b.5), (b.6), (b.7), (d). `docs/DESIGN-SYSTEM.md` and the
`ui-change` skill's Definition of Done. The tokens (`--viz-N-done`, `--lane-K-done`) are D2t's, carried in; the oracle has NO role
for the slack run (REVISED [D2B-03]: it is judged inside its label's `<text>`).

## You OWN
`src/schedule_forensics/web/static/lodestar_slide.js`, `onepager.js`, `onepager_compare.js`, `lodestar_studio.css`, `app.css`;
`tests/lodestar/test_lodestar_page_space_browser.py`, `tests/web/test_onepager_page_space_browser.py`,
`tests/lodestar/test_lodestar_studio_browser.py`, NEW `tests/lodestar/test_lodestar_progress_browser.py`.

## IN (anchors by name: `lodestar_slide.js` `paint`, `legend`, `laneHue`, `laneColor`, `laneInk`, `PAL`, the item loop's bar `rect`,
## `doneBadge`, the label's `tspan class "lss-delta …"`; `onepager.js` / `onepager_compare.js` their bar rect, `laneVar`, label and
## legend code (READ THEM WHOLE FIRST — the planner did not); `lodestar_studio.css` `.lss-delta`, `.lss-label.is-in`)
1. The completed span, plan (b.3): for an item with `p.progress_x != null` (and its bar drawn), right after the bar: a `clipPath`
   (id `lss-pc-<serial>-<i>` — unique per paint; Polaris² `op-pc-…` / `opc-pc-…`) holding a rect `x0 .. progress_x` × the bar's height,
   and a COPY of the bar rect (same x, width, height, `rx 1.2`) in `var(--viz-H-done)` (LODESTAR, `H = laneHue(L, p.lane)`) /
   `var(--lane-K-done)` (Polaris², K as the bar's `laneVar`), class `lss-done-span` / `op-done-span` / `opc-done-span`,
   `aria-hidden="true"`, `clip-path="url(#…)"`. Never on a milestone, a risk or a ghost (the layout gives none: draw only what it gives).
   REVISED [D2B-06]: LODESTAR's span carries `class="lss-glyph lss-done-span"` AND the bar's own `style` (the `origin` string:
   `transform-origin` and `--d`), so the reveal (`.lss.is-reveal .lss-glyph{animation:ls-grow…}`, `lodestar_studio.css`) grows it
   with its bar — never before it.
1a. THE DONE MARK (REVISED [D2T-02]; plan b.3): for an item with `p.progress_x < p.x1` (strictly), right after the span: a second
   `clipPath` (id `…-m`) with the rect `max(x0, progress_x − 1) .. progress_x` × the bar's height, and a second copy of the bar in the
   bar's existing INSIDE INK (LODESTAR: what `laneInk` gives the bar's inside text, `var(--viz-H-contrast)`; Polaris²: `var(--lane-K-ink)`),
   class `lss-glyph lss-done-mark` (+ the bar's `style`) / `op-done-mark` / `opc-done-mark`, `aria-hidden`. No new token.
2. The slack run (LODESTAR and Polaris² Compare): after the label's LAST line and after the delta tspan, `<tspan class="lss-slack">`
   / `"opc-slack"` with `" " + p.slack` — CSS: the delta's face (mono, 600), `fill: var(--text-muted)` (Polaris² `var(--muted)`), and
   inside a bar (`.is-in .lss-slack`) the bar's inside ink (`var(--bar-ink, …)` as `.lss-label.is-in`). Never an `is-st-*` class.
   Text by `textContent` only (the `el()` helper) — LAW 1.
3. The legend kinds: `progress` → the 10 × 5 activity box in the first lane's hue (`var(--viz-` + PAL[0] + `)`; Polaris² `--lane-1`)
   with its left 6 pt in that hue's done tone; `slack` → the text `DS` (as `new` draws "NEW") in the run's face and the neutral ink;
   each painter's legend `if/else` names both BEFORE its lane-chip `else`.
4. `onepager.js` (Polaris² Timeline) gets 1, 1a and 3 only (the Timeline carries no slack).
5. Print: LODESTAR's `@media print` (Bright's tokens) shows the span in the print tone; `print-color-adjust: exact` already set — verify.

## OUT
The exporters (D2c), the tokens (D2t), the oracle (D2b), the studio's sentence (D2e). No new `/api/state` key; no new class declaring
`visibility`; colours only from tokens.

## Red first
- NEW `tests/lodestar/test_lodestar_progress_browser.py` (one browser at a time; a schedule pair through the REAL server, as the C-core
  file's `plan()` does, or a layout JSON handed to `paint`):
  `test_the_slide_paints_one_done_span_per_shaded_item_inside_its_bar` — REVISED [D2B-01, BLOCKING]: Chromium reports a clipped
  element's UNCLIPPED box (`$B/scratch/D2-revise/probes/clipbox.py <tree>` → `span getBBox [10, 100] gBCR [18, 100]` for a span
  clipped to width 40, the same as the bar), so NO box test. Assert: (i) count of `.lss-done-span` == the layout's `progress_x` count;
  (ii) each span's `clip-path` is `url(#id)` naming a `clipPath` in the SAME `<svg>`; (iii) that clipPath's one rect has `x == p.x0`,
  `width == p.progress_x − p.x0`, `y`/`height` the bar's (±0.01); (iv) the span's own rect equals the bar's (`x`, `y`, `width`,
  `height`, `rx`); (v) in a screenshot of a wide bar at 40 % (one per view), the pixel at `(x0+px)/2` on the bar's mid-line is the
  resolved TONE and the one at `(px+x1)/2` the resolved HUE (± 2 per channel — measure and report; UNVERIFIED whether
  anti-aliasing needs more). RED today: none painted.
  `test_the_slide_paints_one_done_mark_per_bar_done_short_of_its_end` (REVISED [D2T-02]) — count of `.lss-done-mark` == count of
  `progress_x < x1`; its clip rect `max(x0, px−1) .. px`; its computed `fill` == the bar's inside ink; none on a 100 % bar.
  `test_the_span_and_the_mark_grow_with_their_bar` (REVISED [D2B-06]) — each carries `lss-glyph` and the bar's `style` string. `test_the_slack_run_is_painted_after_the_label_in_the_neutral_ink` (computed `fill` == `--text-muted` resolved;
  never a status colour; RED today), `test_the_legend_paints_progress_and_slack_with_their_own_glyphs` (RED today: lane chip),
  `test_every_text_over_a_done_span_reaches_wcag_aa[dark|bright|contrast|console|print]` (the computed ink against the TONE resolved
  under that text; RED by EYE: append in memory a rule setting one `--viz-N-done` to its hue mixed toward its ink).
- `tests/web/test_onepager_page_space_browser.py`: the same three for Polaris²'s two pages from a hand-built layout JSON (Polaris² never
  holds a schedule document — CONTRACT G34; plan (e) row 12, UNVERIFIED); `test_every_text_inside_a_bar_is_set_in_its_bars_contrast_ink`
  MUST HOLD.
- `tests/lodestar/test_lodestar_page_space_browser.py`: the DOM scene of a schedule slide (shown runs, extras, a target) —
  `painted.problems == []` (REVISED [D2B-03]: `dom_scene`'s problems catch a dropped or altered slack run; `unplaced` cannot — it skips
  a text it never found), and `unplaced` / `misplaced` empty.
- `tests/lodestar/test_lodestar_studio_browser.py::test_every_text_reaches_wcag_aa_in_every_view[…]` MUST HOLD; if `_sweep` judges a
  text over a span against the BAR's colour, say so and extend it to the tone (map §4: how `_sweep` finds a background is UNVERIFIED).
MUST HOLD: `tests/lodestar/test_lodestar_frame_browser.py`, `tests/web/test_onepager_bar_ink.py`, every browser file that `grep -rln
"lodestar_slide\|onepager_compare.js\|onepager.js" tests` names (ONE at a time; list them with their times).

## Renders (LOOK at at most 10)
One schedule pair with shaded bars, extras and a target (show + change on): LODESTAR in the four views and print (5), Polaris²
Compare in two themes (2), the legend close-up in Dark and Bright (2), one crowded case (1). Write what you saw for each — and
for each LODESTAR view: can the finished part be told from the rest WITHOUT the mark (cover it mentally) and WITH it; does a date
or a name inside a bar stay readable where it crosses the mark (REVISED [D2T-02]: UNVERIFIED in the plan).

## Mutants (at most 3)
The span not clipped (its clip rect as wide as the bar at 40 %: red by (iii) and (v) — REVISED [D2B-01]); the run with
`is-st-slipped`; the mark drawn on a 100 % bar (the mark count red).

## Gate
Common gate; `node --check` on each of the three `.js`, one per call; your browser files one at a time. `lodestar_slide.js` and
`lodestar_studio.css` are archive members: "REBUILD NEEDED".
Return as the common block says, plus the renders' paths and one line each.
