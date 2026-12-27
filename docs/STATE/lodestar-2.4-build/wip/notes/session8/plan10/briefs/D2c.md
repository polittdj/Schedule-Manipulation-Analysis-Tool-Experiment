# Brief D2c — the two exporters draw the span, the mark, the run (PLAN 10: plan9's D2c KEPT, moved after P3)

Your id: `D2c`. Group G6 with D2b' and P6a (no shared file); after G4 (P3 — the n-slide packaging of `pptx.py` / `pdf.py` — and
D2a1) and G5 (D2a2) are carried in (REVISED by P10-revise: D2a' is split; you need both halves). Read `$B/plan10/briefs/_COMMON-10.txt` WHOLE first, then plan9's `_COMMON-D2.txt` and plan9's brief BELOW, which
stands: draw INSIDE the one-slide body P3 factored out, so every slide of a deck gets it; add ONE test that a 2-slide deck carries
`Done: …` shapes on BOTH slides. `progress_x` is the layout's (now from `done_part`, REVISED [P10T-01]): you read it, you never compute it.
Never end your turn on a run.

────────────────────────── plan9's brief D2c, as attacked and revised (TESTIMONY under the header above) ──────────────────────────
# Brief D2c — THE TWO EXPORTERS: the completed span and its mark, the slack run and the two legend kinds in the PowerPoint and the PDF (group G2)

Your id: `D2c`. Group G2 with D2b and D2t (no shared file); after D2a is carried in. Read `$B/plan9/briefs/_COMMON-D2.txt` (part of
this brief). CONTRACT parts: D6, G8, G9, G19 (grep), G27, G38, G49. Plan sections (b.3), (b.5), (b.6), (b.7), (d).

## You OWN
`src/schedule_forensics/reports/pptx.py`, `src/schedule_forensics/reports/pdf.py`, `tests/reports/test_onepager_painters.py`,
NEW `tests/reports/test_onepager_progress_exports.py`.

## IN (anchors by name: `LANE_PALETTE`, `_INK`, `_MUTED`, `contrast_ink`, `inside_ink`, `_Slide.shape`, `_Slide.freeform`, `_label`
## (both modules), `render_onepager_pptx`, `render_onepager_compare_pptx`, `render_onepager_pdf`, `render_onepager_compare_pdf`,
## `_Page._path`, `_Page.shape`, `_Page.freeform`, `_ROUND_F`, `_legend_glyph`, `_item_descr`)
1. `pptx.LANE_TONE`: ten hex beside `LANE_PALETTE`, each the TONE RULE (common block) over `LANE_PALETTE[i]` and `contrast_ink(
   LANE_PALETTE[i])` — NUMBERS — the lead's model checks this. (Planner's values, Python `round`, to be re-derived half-up: `1E3C64
   D99464 26512C 502967 D1B060 6DB3B3 682133 37461F 30486B 5B472E` — `probes/tone.out`.) `pdf.py` imports it as it imports
   `LANE_PALETTE`. Compute them with the common block's INTEGER half-up (REVISED [D2B-04]); the print palette has no `.5` tie
   (`$B/scratch/D2-revise/probes/tone_round.py` lists no `export:print` channel), so the planner's ten values should stand —
   your test, not this sentence, decides.
2. The completed span, plan (b.3), for every placed item with `progress_x is not None`, right after its bar, before the check, the
   dates and the label, in `LANE_TONE[lane.color % 10]`: PPTX `s.freeform(pptx.done_span_points(x0, x1, y0, h, progress_x),
   fill=tone, closed=True, line=None, line_pt=0, name=f"Done: {p.name}")` (the helper: the roundRect outline, radius `min(w, h) *
   0.16667`, 8 segments per quarter arc, clipped to `x <= px`); PDF: `q`, `x0 y (px − x0) h re W n`, the bar's own `roundRect` path
   filled in the tone with the bar's white line, `Q`. Both slides; with `DATE_RUNS` on or off.
   PDF CLIP (REVISED [D2B-07]): `_Page.shape` has no clip today (READ `pdf.py`) — add ONE primitive (`_Page.clipped(...)` or a
   `clip=(x, y, w, h)` argument of `shape`) used by the span and the mark; each is preceded by `_Page._mark`'s comment
   (`% Done: <name>`, `% Done mark: <name>`), which is how a test counts them in the content stream.
2a. THE DONE MARK (REVISED [D2T-02]; plan b.3): for every placed item with `progress_x < x1` (strictly), right after its span: PPTX
   `s.freeform(done_span_points(x0, x1, y0, h, progress_x, left=max(x0, progress_x - 1)), fill=ink, closed=True, line=None,
   line_pt=0, name=f"Done mark: {p.name}")` where `ink = inside_ink(lay, hue)` (the bar's existing inside ink) — `done_span_points`
   gains the keyword `left=None` (a second half-plane `x >= left`); PDF: the same clip as the span with the rect
   `max(x0, px − 1) .. px`, the bar's path filled in that ink. None at 100 % and none where a window cut the bar's right end.
3. The slack run: `_label`'s one `extra` becomes runs — the delta / impact run as today, THEN, when `p.slack`, `(" " + p.slack,
   _MUTED if not p.inside else inside_ink(lay, hue))`, bold like the delta run. Never a status colour.
4. The legend: kind `progress` → the activity box (10 × 5) in `LANE_PALETTE[0]` with its left 6 pt in `LANE_TONE[0]`, shapes named
   `Legend: % complete`; kind `slack` → the text `DS` in `_MUTED`, bold, named `Legend: driving slack`; then each entry's label as
   today. Both slides. No kind falls into the lane-chip `else` any more by accident: add an explicit list of kinds each legend loop
   knows and a test.
5. Alt text: NOTHING of slack (G38/G27) — `_item_descr` unchanged; the run lives in the label's text box only. The shape NAME of a
   label stays `Label: {p.name}`.

## OUT
The browser painters, the CSS, the oracle (D2b), the render judge through LibreOffice/poppler of all five (D2e).

## Red first (`tests/reports/test_onepager_progress_exports.py`; layouts from the builders of `test_onepager_schedule_tables.py`)
- `test_lane_tone_is_the_rule_over_each_print_hue_and_its_ink` (computed in the test) and
  `test_every_print_hue_and_its_tone_keep_the_inside_ink_at_4_5_to_1` (`ratio` typed in the test, as `_short_print_hues` is).
- `test_each_exporter_paints_one_done_span_per_shaded_item_inside_its_bar[pptx|pdf]` — count of `Done: …` shapes (pptx XML) / `% Done:`
  comments before clipped fills (pdf content stream) == count of `progress_x`; each span's x-extent `x0 .. progress_x` within 0.01 pt and inside its bar.
  RED today (none painted). A painter that drew nothing trips the count.
- `test_done_span_points_stay_inside_the_bar[…]` — widths 0.5, 3, 30 pt; px at 0.1, the radius, the middle, x1; and with `left`
  (`max(x0, px − 1)`): every point inside the bar and within `left .. px`.
- `test_each_exporter_paints_one_done_mark_per_bar_done_short_of_its_end[pptx|pdf]` (REVISED [D2T-02]) — count of `Done mark: …`
  shapes (deck XML) / `% Done mark:` comments (PDF content stream) == count of items with `progress_x < x1`; fill == the inside
  ink; none on a 100 % bar. RED today.
- `test_the_slack_run_is_painted_after_the_label_in_the_neutral_ink[pptx|pdf]` — text, order, colour `_MUTED` (outside) / inside ink
  (inside), never `_SLIP`/`_PULL`/`_DUP` or a status colour; the U+2212 survives into the PDF's text (`pdftotext`) and the deck's XML.
- `test_the_legend_paints_progress_and_slack_with_their_own_glyphs[pptx|pdf]` — shape names; RED today (lane-chip fallback, `8C6D46`).
- `test_no_slack_reaches_any_alt_text` — the deck's `descr` attributes and the PDF's structure hold no `DS ` (LAW 1 / G38).
- `test_an_extras_label_is_painted_whole_and_escaped[pptx|pdf]` — `S1<b>&"'` and a 122-character value: the XML is well-formed, the
  PDF string escaped, no text cut (LAW 1 — the lead's model checks this).
- In `test_onepager_painters.py`: extend `_blocks` / `_run_problems` (or add beside them) so a label's runs are read as the LIST of
  runs; the existing `test_both_exporters_paint_each_date_run_in_the_cell_the_layout_reserved` and
  `test_a_name_inside_its_bar_is_set_in_the_bars_inside_ink` MUST HOLD.
Pins: MUST HOLD `tests/reports/test_record_2_2.py` (the six exports of an Excel list — byte-equal), `tests/reports/test_pdf_export.py`
(its two `pdfdetach` reds are environment-only), `tests/reports/test_pptx_export*.py` (grep the names), `tests/reports/
test_onepager_progress_layout.py` (D2a's Z1/Z2/Z3 digests — a schedule at 0 % is byte-equal), `tests/reports/test_deck_fallback_
schedule.py`, `tests/reports/test_onepager_painters_render.py` (one run: LibreOffice).

## Mutants (at most 3)
Span painted over the whole bar; the slack run in the status colour; the mark painted on a 100 % bar (the mark count red).

## Gate
Common gate; your two files; the must-hold list. `pptx.py`, `pdf.py` are archive members: "REBUILD NEEDED"; the 3.10 probe renders one
schedule pair's pptx and pdf.
Return as the common block says, plus: the ten `LANE_TONE` values, the min inside-ink:tone, and the byte sizes of the probe's pptx/pdf
before and after.
