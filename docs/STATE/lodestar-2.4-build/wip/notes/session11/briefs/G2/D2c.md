# Brief D2c (PLAN-R, G2) — THE EXPORTERS PAINT THE DONE SPAN, THE DONE MARK, THE SLACK RUN, THEIR LEGEND GLYPHS
> **LEAD RULINGS A177 — read FIRST; they win over this brief** (`$B/planR/LEAD-RULINGS-A177.md`): **R-2** the new SPAN is named
> `Done part: <item name>` — wherever this brief names, counts or matches the new span by `Done: `, read `Done part: `; HEAD's CHECK
> keeps `Done: <item name>`; the thin line stays `Done mark: <item name>`. **R-3** LEAD 2's default kept (nothing for the switch-OFF
> slide). **R-4** do NOT judge a slack run's TEXT through `page_space_oracle.scene` here (D2b changes it in parallel): read the run
> from your exports and from `Placed.slack`.


id `D2c` · group G2 (beside Pa, D2b: no shared file) · HEAD `e3c2e81` · worktree `$B/wt/D2c` (lead-made; `rev-parse HEAD` must print
`e3c2e81…`, else STOP) · notes `$B/notes/D2c.md` · scratch `$B/scratch/D2c/`. **Read `$B/planR/briefs/_COMMON-R2.txt` WHOLE — part of
this brief; its "THE A177 BLOCK" wins.** Then `$B/planR/LEAD-RULINGS-A176.md` WHOLE. Base: plan9's D2c (KEPT as amended) under plan10's
header (`progress_x` is the layout's: READ it, never compute it). Planner's probes
`$B/scratch/D2c-brief/probes/*.py` (`cd <tree> && PYTHONPATH=$PWD/src:$PWD/tests python -u <probe> [tree]`).

## You OWN (exactly)
`src/schedule_forensics/reports/pptx.py`, `src/schedule_forensics/reports/pdf.py`, `tests/reports/test_onepager_painters.py`
(ONLY if a helper must read a label's runs as a LIST — its 100 tests stay green unedited otherwise), NEW
`tests/reports/test_onepager_progress_exports.py`. Another file needed: write `OWNS-CHANGE REQUESTED: <file> because <printed line>`;
do not add it.
NOT yours: the layout (D2a's, at HEAD), browser painters (D2p), oracle (D2b), K slides (Px, G3), alt-text keys, the record.

## IN — anchors BY NAME (each `grep -cF` = 1 on HEAD; re-grep) [GA-D2c-02: NOT every one is 1 — `run, run_color =` is 2 (the risk
## and the delta branch, both in `render_onepager_compare_pptx`), `name=f"Activity: {p.name}"` is 2 per module (one per slide),
## `def text` also matches `def text_runs`; every anchor EXISTS by name at `e3c2e81` (D2c-attack re-grep)]
`pptx.py`: `LANE_PALETTE = (`, `_INK, _MUTED, _LINE, _GRID`, `contrast_ink`, `inside_ink`, `class _Slide` (`shape`, `freeform`,
`text`, `paragraphs`, `_cnv` → `_attr(name)`), `_label(`, `_done_badge` (names its disc `Done: {name}`), `_item_descr`,
`render_onepager_pptx` (bar branch `Activity: {p.name}`; legend `else:` = lane chip), `render_onepager_compare_pptx` (`run,
run_color = …`; its own legend loop), `_DONE = `.
`pdf.py`: `class _Page` (`_mark`, `_paint`, `_path`, `shape`, `freeform`), `_ROUND_F = `, `_done_badge`, `_label(`, `_legend_glyph`
(both pdf slides; `else:` lane chip), `render_onepager_pdf`, `render_onepager_compare_pdf`, `encode_runs`, `_SYMBOL_CODES = `. Layout (READ): `Placed`/`PlacedCompare` `.progress .progress_x .slack
.done_part .x0 .x1 .y .inside .done .done_x .lane`, `Layout.bar_h .date_runs .legend`, `LegendEntry`, `op.PROGRESS_LEGEND`,
`op.ADDED_2_5_ITEMS`. Fixtures (read-only, bare names): `test_onepager_schedule_tables` `_task`, `_mspdi`,
`_doc`, `_pair`, `_chain`, `_at`, `_ssi`, `APART`, `PHASE`, `STAGE`, `UNSELECTED`, `MINUS`; copy D2a's 8-line `_with` (do not import
D2a's test module). [GA-D2c-11] Also `TODAY` (`= dt.date(2026, 3, 1)`, the same date D2a's module uses). `MARKS` is NOT in
`test_onepager_schedule_tables` (it lives in D2a's module, which you do not import): type it in your file,
`MARKS = "&lt;b&gt;&amp;&quot;&apos;"` (stored XML; reads `<b>&"'`). `PHASE` / `STAGE` there are FIELD KEYS (`ext:<id>`).

## QC-3 — premises EXECUTED on `git archive e3c2e81` (`$B/scratch/D2c-brief/t`, import `…/t/src/schedule_forensics/__init__.py`)
- P1 the tone table (`tone.py`): THE TONE RULE (integer half-up, pole by the ink's luminance against the hue) over `LANE_PALETTE`
  and `contrast_ink` → `LANE_TONE 1E3C64 D99464 26512C 502967 D1B060 6DB3B3 682133 37461F 30486B 5B472E`; Python `round` gives the
  same ten (no tie); `equal daylight css True` (POLARIS² daylight's `--lane-K-done`, D2t); `min ink:tone 8.37`; mark (= the ink) vs
  hue min `4.78` (hue 10), vs tone min `8.37`; hue:tone `1.564 … 1.841`; tones LIGHTER on hues 2, 5, 6 only (black ink).
- P2 HEAD paints nothing new (`head_paint.py`): TL `deck names Done: ['Done: Activity 3']` (the CHECK), `custGeom count 0`, `W n
  clips 0`, `legend shape 'Legend: Shaded: work done through the Stop date' fill 8C6D46` (`LANE_PALETTE[-1 % 10]`: colour -1);
  CMP `Done: ['Done: Activity 6', 'Done: Activity 7']` (6 = the complete summary: a check, no shading, L-1); SLK `legend shape 'Legend: DS: driving slack to Activity 4 (working days)' fill 8C6D46`, `'DS ' in deck False`
  while the layout carries `slack 'DS 2.00 d (was 1.00 d, +1.00 d)'`.
- P3 the hand Timeline TL (`tl_fixture.py`, data date 3/1/26): `1 Lane A … part 0.428571 … x0 138.8387 x1 326.7097 px 219.3548 mark
  True check False inside True ink FFFFFF`; `3 … part 1.0 progress 100.0 … px 621.9355 mark False check True`; `5 … part 1.0 progress
  99.0 … px 809.8065 mark False check False`; `2 Lane B color 1 part 0.75 … px 407.2258 mark True … ink 000000`; `4 … part None`
  (0 %); `6 Lane B … part None … check True` (complete summary); legend `[… 'done', 'progress', …]`.
- P4 (`ssi_paint.py`, `_ssi()`, window 2025-01-01..06-30, data date 2025-02-07): `TL items 40 shaded 5 marks 4 whole 1`,
  `CMP items 40 shaded 5 marks 4 whole 1` (whole = UID 7195, 100 %); with `ls.switch(prior, current, show=True, change=True)`:
  `SWITCHED items 40 slack runs 9 inside 0 neg 1 shaded 5 legend ['progress', 'slack']`.
- P5 an inside-bar run is reachable (`inside_slack.py`): `_pair(_mspdi(_task(1, 2, last=27, percent=50) + _task(4, 30, after=1)),
  _mspdi(… _task(4, 31, after=1)), 4, show=True)` → `('1', 'Activity 1', True, 'DS 1.00 d (was 0.00 d, +1.00 d)', …)`.
- P6 (`extras_paint.py`, Stage selected, Phase not): `deck well-formed; stage S1 escaped present True | raw P1 (unselected)
  False`, `pdf … P1 in pdf False` — extras ride in the label text: a PIN at HEAD. `encode_runs("DS −2.00 d", True)` →
  `[('F2', b'DS '), ('F3', b'-'), ('F2', b'2.00 d')]`.
- P7 `span_points.py` (a prototype of item 2's geometry): `prototype cases 48 bad 0`; the rectangle mutant red on 44 (corners). `pptx_read` selects by `descr` only; spans carry none.
- P8 baselines: painters `100 passed in 128.46s`; record_2_2 `22`; schedule_shapes `8`; pdf_export (no pdfdetach) `40`;
  pptx_roundtrip `73`; legend_caption `31`; deck_fallback_schedule `28`; onepager_deck `42 passed, 6 skipped`; `test_onepager_progress_layout.py -k "stage_c_head or committed_24h"` `10 passed`
  (Z1 `37b1018de4cc18e7 41922ce8f65c9633 816c7a264841f828`, Z2/Z3 as its `Z_DIGESTS`).
- P9 `DATE_RUNS = True` is the product's; only tests flip it. With it OFF the inside ink is white on every hue, and white on the
  three LIGHTER tones reads `(2, 2.51), (5, 2.08), (6, 2.4)` (HEAD: `4.33 / 3.25 / 4.15`).

## BUILD
1. `pptx.LANE_TONE: tuple[str, ...]` — the ten literals of P1, beside `LANE_PALETTE`, with a comment stating THE TONE RULE (`(13 *
   hue + 7 * pole + 10) // 20`, pole white where `contrast_ink` is darker than the hue) and that POLARIS² daylight's `--lane-K-done`
   holds the same ten. `pdf.py` imports it beside `LANE_PALETTE`. NUMBERS.
2. `pptx.done_span_points(x0, x1, y0, h, px, left=None) -> list[tuple[float, float]]` (typed, documented, no `assert`): the bar's
   roundRect outline, radius `min(x1 - x0, h) * _ROUND_F` (`pptx._ROUND_F = 0.16667`, DrawingML's default — the same as
   `pdf._ROUND_F`), 8 segments per quarter arc, clipped (Sutherland–Hodgman, one vertical edge each) to `x <= px` and, with `left`, to
   `x >= left`; closed. NUMBERS. [GA-D2c-03] `px <= x0` (or `left >= px`) returns `[]`, and BOTH painters then paint NOTHING
   for that span / mark: `_Slide.freeform([])` RAISES (`ValueError min() iterable argument is empty`, executed at HEAD), so the
   pptx call sites guard `if pts:` (the PDF `clipped` is given no clip of zero width the same way). The layout never hands such a
   `progress_x` (`shade_shows` decides in whole days, so a shown point lies right of `drawn[0]`), but a hand-made `Placed` can:
   LAW 2 — nothing drawn, never an exception, never a guess. One test case (`px == x0` → `[]`; a hand `Placed` with
   `progress_x == x0` exports with no `Done: X` span and no `Done mark: X`, both exporters).
   [GA-D2c-13] ONE corner constant: `pdf._ROUND_F` and the new `pptx._ROUND_F` are pinned equal by a test (or `pdf.py` imports
   pptx's and drops its own) — two literals of one NUMBER may not drift.
3. THE DONE SPAN, for every placed item whose `progress_x is not None`, painted in the BAR branch right after `Activity: <name>`
   (z-order: bar, span, mark, check, LABEL, DATES — [GA-D2c-01] HEAD paints `_label(...)` THEN `_dates(...)` in all four
   renderers; plan9's "check, dates, label" is NOT HEAD's order: do not move `_dates`, or every Excel list's bytes move and
   `test_record_2_2.py` goes red), both slides (Compare: inside `if p.x0 … p.x1 is not None`, never on a milestone,
   a risk, a ghost), in `LANE_TONE[lane.color % 10]`: PPTX `s.freeform(done_span_points(p.x0, p.x1, p.y - bar_h/2, bar_h,
   p.progress_x), line=None, line_pt=0, fill=tone, closed=True, name=f"Done: {p.name}")`; PDF ONE new primitive `_Page.clipped(clip,
   x, y, w, h, fill, *, prst="roundRect", line=None, line_pt=0.5, name)` = `_mark(name)`, `q <clip re> W n <state> <path> <op> Q`;
   the span clips `p.x0 .. progress_x` over the bar's path, fill the tone, line `_WHITE` 0.5. Names: PLAN-R's
   (LEAD 1).
4. THE DONE MARK, iff `progress_x < p.x1` (strict),
   right after the span, in `inside_ink(lay, hue)`: PPTX `freeform(done_span_points(…, p.progress_x, left=max(p.x0, p.progress_x -
   1)), fill=ink, name=f"Done mark: {p.name}")`; PDF `clipped` with clip `max(x0, px - 1) .. px`, fill the ink, no line. NUMBERS.
5. THE SLACK RUN (Compare): both `_label`s take `runs: Sequence[tuple[str, str]]` (text, colour) for the LAST line instead of one
   `extra` — the delta / impact run exactly as today, THEN, when `p.slack`, `(p.slack, _MUTED if not p.inside else inside_ink(lay,
   hue))`, each prefixed `" "`, bold like the delta. Never a status colour (`_SLIP`, `_PULL`, `_DUP`, `_NEW`, `RISK_COLORS`). Timeline
   paints none (`slack` is `""`). U+2212 reaches the PDF via `encode_runs`. LAW 1.
6. THE LEGEND, in BOTH pptx loops and `pdf._legend_glyph` (an explicit branch per kind; nothing new falls to the lane chip):
   `progress` → the activity box 10 × 5 at `(e.x, cy - 2.5)` in `LANE_PALETTE[0]`, then its left 6 pt as `done_span_points(e.x, e.x +
   10, cy - 2.5, 5, e.x + 6)` (PDF: `clipped`) in `LANE_TONE[0]` — no mark — both named `f"Legend: {e.label}"` (the words come from the
   entry, i.e. `PROGRESS_LEGEND`; never a literal); `slack` → the text `DS`, bold, `_MUTED`, in the 10-pt glyph cell `(e.x, cy - 3.5,
   10, 7)` at `lay.legend_pt`, centred, named `Legend: driving slack`. Then `Legend text: {label}` as today.
   [GA-D2c-10] `pdf._legend_glyph(pg, kind, label, x, cy, color)` takes NO point size: give it a keyword (e.g. `pt: float`) and pass
   `lp` from both PDF loops — a private signature in a file you own; no test calls it (grep `tests/`: 0).
7. NOTHING ELSE: `_item_descr` and every `descr` unchanged (no slack, no done part — G27/G38, LAW 1); a slide with no `progress_x` and
   no `slack` (every Excel list; a schedule at 0 %) writes HEAD's bytes. Std-lib, Python 3.10 syntax (archive members).

## TESTS — NEW `tests/reports/test_onepager_progress_exports.py` (each SEEN red on the unchanged worktree first, unless marked PIN)
Fixtures typed in the file; each part WORKED BY HAND in a comment (L-15/L-15a; never from `_done_part`), asserted on the layout
first (the case's teeth):
TL = P3's six tasks (`_with(_task(1, 2, last=9, percent=60), stop=_at(5, "17:00:00"))`: 291600/637200·7 = 3.20 → k 3 → 0.428571;
`_with(_task(2, 9, last=13, percent=70, lane="Lane B"), stop=_at(12, "12:00:00"))`: 273600/378000·4 = 2.90 → 0.75; `_task(3, 16,
last=20, percent=100)` → 1.0, check; `_task(4, 16, last=20, percent=0, lane="Lane B")` → none; `_with(_task(5, 23, last=27,
percent=99), stop=_at(27, "17:00:00"))`: num = den → k = 4 = days → 1.0, no mark, NO check (the 24 h file's 302/385 shape);
`_with(_task(6, 23, last=27, percent=100, lane="Lane B"), summary=True)` → none, check). CMP = D2a's `_shaded_pair` re-typed (1
0.428571, 2 0.75 [PRIOR's Stop gives 0.25], 3 0.5 [205200/378000·4 = 2.17 → k 2], 6 complete summary none + check, 7 1.0). SLK =
`_pair(_chain(3), _chain(3, target_day=9), 4, show=True)`, NEG = `target_day=4`, INS = P5's pair. SSI-T / SSI-C = P4 (window, switched).
[GA-D2c-05] SSI-C is the SWITCHED pair (`ls.switch(prior, current, show=True, change=True)`, then `window_compare`, window
2025-01-01..06-30, data date 2025-02-07) in EVERY test that names it: spans 5 (`6673 3849 3858 7195 7199`), marks 4 (all but
7195), runs 9, checks 1 — the unswitched pair has the same spans/marks and 0 runs (D2c-attack `ssi_switched.py`).
[GA-D2c-07] LAW 2 cases already in these fixtures, pinned by name: SLK's 2 and INS's 1 are at 50 % with NO Stop → no span, no
mark; TL 4 (0 %) none; TL 6 / CMP 6 (complete summary) none. SLK: spans 1 (uid 1, 100 %, whole, its check kept), marks 0.
[GA-D2c-06] THE PDF's content streams are `/FlateDecode` (`_stream_obj`: `zlib.compress(data, 9)`): every PDF count, extent and
"reaches no byte" check reads the INFLATED streams (and, for "no byte", the raw file too). The PDF is y-UP (`_Page._py` = `540 - y`):
unflip before comparing a `re` / path to the layout's slide points.
- `test_lane_tone_is_the_rule_over_each_print_hue_and_its_ink` — the rule typed in the test (own luminance, own best-of
  `FFFFFF`/`1C2330`/`000000` ink) `== pp.LANE_TONE` `==` daylight's `--lane-K-done` (`sf-themes.css`). Red: `AttributeError`. And `test_every_print_hue_keeps_its_ink_at_4_5_on_its_tone_and_its_mark_at_3` (ratio typed
  in the test; min 8.37 / 4.78 printed `-rP`). Red: same.
- `test_done_span_points_stay_inside_the_bar[w-px-left]` — w 0.5, 3, 30 pt × h 6, 9 × px at 0.1 pt, the radius, the middle, x1 ×
  `left` None / `max(x0, px − 1)`: non-empty, closed, every point inside the bar's rounded rectangle within 0.01 pt and within `left ..
  px` within 1e-9 (P7's check). Red: `AttributeError`.
- `test_each_exporter_paints_one_done_span_per_shaded_item[pptx|pdf][TL|CMP|SSI-T|SSI-C|SLK|INS]` — the spans (PPTX: `Done: X` shapes with
  `<a:custGeom>`; PDF: `% Done: X` blocks containing ` W n`) are exactly the items with `progress_x` (TL 4, CMP 4, SSI 5 each; SLK 1,
  INS 0 — [GA-D2c-07] the LAW 2 ids, PINS: 0 == 0 at HEAD for INS), each
  `x0 .. progress_x` within 0.01 pt, INSIDE its bar's y-extent within 0.01 pt [GA-D2c-12: a span or mark whose right edge lies inside
  the left corner's radius is shorter than the bar — "inside", not "equal"], fill `LANE_TONE[color % 10]`,
  painted after its `Activity: X` and before its check, dates and label. The CHECKS keep `Done: X` too and stay discs (`prst="ellipse"`
  / no ` W n`): TL 3 and 6, CMP 6 and 7 — 6, the complete summary, has a check and NO span (L-1). Red: zero spans.
- `test_each_exporter_paints_one_done_mark_per_bar_done_short_of_its_end[…same ids]` — `Done mark: X` exactly where `progress_x <
  x1` (TL 1, 2; CMP 1, 2, 3; SSI 4 each — never TL 3, 5, CMP 7, SSI 7195), extent `max(x0, px − 1) .. px` within 0.01 pt, fill the inside ink typed in the test
  (TL 1 `FFFFFF`, 2 `000000`). Red: none painted.
- `test_the_slack_run_follows_the_label_in_the_neutral_ink[pptx|pdf][SLK|NEG|INS|SSI-C]` — the `Label: X` box's last line ends in the
  run, text == `p.slack` (`" " + run` after any delta), bold, `5B6675` outside / the inside ink inside (INS), never a status colour;
  NEG's U+2212 is `−` in the deck XML and a Symbol (`/F3`) `-` piece in the PDF label block; no ASCII `-` in a run; no `Tz` squeeze on
  any slack label. SSI-C: 9 runs. Red: no run painted (P2). [GA-D2c-14] "no ASCII `-`" = no `-` byte in an `/F1` / `/F2` piece of a
  run (the `/F3` piece IS the byte 0x2D, Symbol's minus: `encode_runs("DS −2.00 d", True)` → `[('F2', b'DS '), ('F3', b'-'),
  ('F2', b'2.00 d')]`). The no-squeeze premise was RE-EXECUTED with the run painted (bold AFM width of the last line + run vs the
  label's `w`): NEG 4, SSI-C 9, SSI-C unwindowed 9 runs, `over 0` (tightest −11.2 pt) — it stands.
- `test_the_legend_paints_progress_and_slack_with_their_own_glyphs[pptx|pdf][TL|CMP|SLK]` — `Legend: <PROGRESS_LEGEND>`: a roundRect
  `2E5C9A` 10 × 5 and a tone part `1E3C64` over its left 6 pt; `Legend: driving slack` a text `DS`, bold, `5B6675`; and on these slides
  no legend glyph of a kind other than `lane` is filled `LANE_PALETTE[e.color % 10]`. Red: `8C6D46` chips (P2). [GA-D2c-04] The
  `slack` glyph ONLY where the layout's legend lists kind `slack` — SLK alone (TL's and CMP's legends carry `progress` and no `slack`:
  `TL legend [... ('progress', ...), ('today', ...), ('lane', 'Lane A', 0)]`); on TL / CMP assert NO `Legend: driving slack`. HEAD
  already names the progress chip `Legend: Shaded: work done through the Stop date` (P2): the red is its FILL, not its name.
- `test_no_slack_and_no_done_part_reach_any_alt_text[TL|CMP|SLK|SSI-C]` — PIN (LAW 1, G38): with `settings` given (carrying), every
  `descr` of the deck == that of the same layout whose items have the four `ADDED_2_5_ITEMS` reset (`dataclasses.replace`); no `DS `
  in any `descr`. Teeth: M6.
- `test_a_named_item_and_its_extras_are_painted_whole_and_escaped[pptx|pdf]` — LAW 1: a task named `Area &amp; &quot;Team&quot;
  &lt;b&gt;&apos;s` (reads `Area & "Team" <b>'s`), 60 % with a Stop, `tag=MARKS`
  (`&lt;b&gt;&amp;&quot;&apos;`), only PHASE selected (Stage `S1<b>&"'` UNSELECTED), a second task with a 120-character tag: every XML
  member of the deck parses; `Done: Area & "Team" <b>'s` and `Done mark: …` read back exactly from `name`; the PDF holds `% Done: Area &
  "Team" <b>'s`; the joined label lines hold the whole selected value; `S1<b>`, `S1&lt;b&gt;` and `UNSELECTED` reach no zip member and no
  PDF byte. Red at HEAD: the two span names (the rest a pin; teeth: a scratch copy writing `name=` through `_esc` instead of `_attr`).
  [GA-D2c-09] Build it with `defs=APART` and `_doc(data, (PHASE,))` (with `_DEFS` Text3 is a twin also called "Phase"). Run it on
  BOTH slides — the Compare spans and marks are new sinks too: a pair (`_pair(..., <target uid>, show=True)`) whose CURRENT task is
  the marks-named 60 % task with a Stop and whose TARGET is marks-named too: `Done: <marks>` / `Done mark: <marks>` read back
  exactly on the Compare deck and PDF, the slack glyph's name is the constant `Legend: driving slack` (no name in it), the slack RUN
  holds no name; `S1<b>`, `S1&lt;b&gt;`, `UNSELECTED` reach nothing (inflated streams, [GA-D2c-06]).

## MUTANTS (scratch copies, each red BY NAME; cap raised to 6)
M1 span over the whole bar (`px := p.x1`) → span extent [TL|CMP|SSI]. M2 the run in `_DUP` → slack ink. M3 the mark at `<=` → mark
count (TL 3, 5; SSI 7195). M4 one `LANE_TONE` value from D6's mix (35 % toward `_INK`) → the tone tests. M5 `done_span_points` as a
plain clipped rectangle → points-inside at the corners. M6 `p.slack` written into `_item_descr` → the alt-text pin.
[GA-D2c-08] Cap raised to 7: M7 (L-1 at the painter) — a span `x0 .. x1` painted for every CHECKED item whose `progress_x` is None
(`if p.done and p.progress_x is None: px = p.x1`) → the span test red BY NAME on `[…TL]` (uid 6) and `[…CMP]` (uid 6), the
complete summary; SLK unaffected (its checked uid 1 already has a span).

## MUST HOLD (the planner's guess; grep `tests/` for every name you change, `Done: `, `Legend: `; one file at a time)
`test_record_2_2.py` (red = STOP), `test_onepager_painters.py` (`_MAIN_BYTES`, switch tests),
`test_onepager_progress_layout.py` (D2a; Z1/Z2/Z3), `test_onepager_schedule_shapes.py`, `test_pdf_export.py` (two `pdfdetach`
environment-only), `test_pptx_roundtrip.py`, `test_pptx_libreoffice_interop.py` (one run), `test_onepager_legend_caption.py`,
`test_deck_fallback_schedule.py`, `test_onepager_deck.py` (Pa deletes its six skips in G2 — compare by name), `test_onepager.py`,
`test_onepager_links.py`, `test_onepager_metrics.py`, `test_session_payload_uid.py`, `test_xml_part_parser_corpus.py`,
`tests/lodestar/test_lodestar_schedule_words.py`, `tests/web/test_onepager_compare_page.py` (pins `name="Done: …"` == checks on Excel
lists), `test_onepager_bar_ink.py`. `test_lodestar_pyz.py` lockstep: EXPECTED red, REBUILD NEEDED. `…_painters_render.py`, `…_page_space_browser.py`: the lead's.
3.10: render TL-shaped hand items (`op.OnePagerItem(…, shape="task", percent=60.0, done_part=0.428571)`) and a slack row through both
exporters under `/root/.local/share/uv/python/cpython-3.10-linux-x86_64-gnu/bin/python3.10`, `PYTHONPATH=<wt>/src`.

## NUMBERS and LAW 1 (stage E)
NUMBERS: the ten `LANE_TONE`; ink:tone ≥ 4.5 (8.37), mark ≥ 3 (4.78); `done_span_points` (radius `0.16667`, 8 per arc, the clip);
the mark's 1 pt and strict `<`; the span from `p.x0` (drawn) to `progress_x`; legend glyph 6 of 10 pt. LAW 1: no `descr` gains a
byte; the run only where the layout set `slack`; the five marks through `_attr` and `_mark`; the unselected sentinel nowhere.
LAW 2 [GA-D2c-07]: a missing value draws NOTHING — no span and no mark where `progress_x is None` (0 %, in progress with no Stop,
a summary at any percent, every Excel list's item), no run where `slack == ""`, no span for a `[]` outline ([GA-D2c-03]); the
painter never derives a part from `progress` / a percent (it reads `progress_x` only). L-1: a complete summary keeps HEAD's check
and gets no span (TL 6, CMP 6; mutant M7).

## WHAT FELL
1. plan9/plan10 counting spans by `Done: <item name>` — HEAD's CHECK is already `Done: {name}` (P2); geometry separates. LEAD 1.
2. plan9 `Legend: % complete` and D6's "Shaded: % complete" — the entry's own words (`PROGRESS_LEGEND`, L-3); the painter paints
   what the layout lists.
3. plan10's "inside P3's one-slide body" + 2-slide test — no deck at HEAD; Px (G3) owns both.
4. plan9's "Python round, to be re-derived half-up" — re-derived: no tie, the same ten, equal to D2t's daylight tones (P1).
5. plan9's "U+2212 survives into the PDF's text (`pdftotext`)" — the PDF draws it as Symbol 0x2D (P6); the test reads the stream.
6. plan9's "run in mono" — no mono face in the exporters; the layout's mono measure is the wider (no `Tz`).
7. plan9's alt-text "no `DS `" — strengthened to `descr` equality.
8. plan9's "Both slides; with DATE_RUNS on or off" — OFF, white ink on three tones falls to 2.08-2.51 (P9). See LEAD 2.
9. A175's Z constants (`f6ea4889…`) — D2a's `Z_DIGESTS` (P8) are the pins.
10. PLAN-R 1.1 / plan10 witness values (0.002597, 0.737582, …) — SUPERSEDED (A177 block); this brief's parts are by hand (TL, CMP).
11. plan9's "complete summary shaded whole from its percent" — REVERSED (L-1): no span, its check stays (L-1.6); pinned (TL 6, CMP 6).
12. `_ROUND_F` is pdf's only; pptx gains its own (pdf imports pptx, never back).

## LEAD — to rule (defaults built)
1. The span's name collides with HEAD's check (`Done: X`). DEFAULT: PLAN-R's name kept; geometry separates. Alternative: `Done part:
   <name>` (one string in each module; D2e/Pe count by it).
2. Switch-OFF slide (tests only): white ink on the lighter orange/amber/teal tones reads 2.08-2.51. DEFAULT: nothing
   (product switch on; HEAD's white there 3.25-4.33). UNVERIFIED by eye: the PPTX span has no outline (it covers the
   inner 0.25 pt of the bar's white line) while the PDF re-strokes it; the 1-pt mark under an inside label (D2e renders).

## RETURN (≤ 300 words, `$B/notes/D2c-RETURN.md` and as your answer) — the common list, plus: the ten `LANE_TONE` and the two minima;
each red/green pair; span / mark / run counts per fixture (TL 4/2/0, CMP 4/3/0, SLK, NEG, INS, SSI 5/4/9); the six mutants' red
names; Z1/Z2/Z3 and `test_record_2_2.py` lines; byte sizes of TL's pptx/pdf before and after; "REBUILD NEEDED".

## G2 ATTACK (D2c-attack, A177's G2, 2026-12-06; tree = `git -C $M archive e3c2e81 src tests tools pyproject.toml lodestar` at
## `$B/scratch/D2c-attack/t`, import `…/D2c-attack/t/src/schedule_forensics/__init__.py`; the planner's probes copied to
## `$B/scratch/D2c-attack/probes/` and re-run there, outputs `…/out/*.out`; three probes of my own: `run_width.py`, `slk_neg.py`,
## `ssi_switched.py`. M was only read.)
| id | kind | the printed evidence line | ruling |
|---|---|---|---|
| GA-D2c-01 | premise (z-order) | `pptx.py` TL: `_label(s, lay, p, (p.impact, …) if impact else None, hue)` then `_dates(s, lay, p, hue)`; CMP `_label(s, lay, p, (run, run_color) if run else None, hue)` then `_dates(...)`; pdf the same in both | ACCEPTED — item 3's "check, dates, label" is plan9's, not HEAD's; amended |
| GA-D2c-02 | anchor | `grep -cF`: `run, run_color =` 2, `Activity: {p.name}` 2 (each module), `def text` 2; every other anchor 1; `LANE_TONE` 0, `pptx _ROUND_F` 0, `def clipped` 0 (new, as the brief says) | ACCEPTED (wording only; every anchor exists by name) |
| GA-D2c-03 | robustness / LAW 2 | `pptx freeform empty -> ValueError min() iterable argument is empty` | ACCEPTED — guard + one case |
| GA-D2c-04 | test premise | `TL legend [('activity', …), ('milestone', …), ('done', 'Complete', -1), ('progress', 'Shaded: work done through the Stop date', -1), ('today', …), ('lane', 'Lane A', 0)]`; CMP the same kinds with no `slack`; `SLK legend [… 'progress', 'slack', …]` | ACCEPTED — slack glyph on SLK only |
| GA-D2c-05 | fixture ambiguity | `SWITCHED items 40 spans 5 ['6673', '3849', '3858', '7195', '7199'] marks 4 [...] runs 9 checks 1`; `UNSWITCHED … runs 0` | ACCEPTED — SSI-C = switched everywhere |
| GA-D2c-06 | test premise | `pdf._stream_obj`: `z = zlib.compress(data, 9)` … `/Filter /FlateDecode`; `_py(y) = PAGE_H - y` | ACCEPTED — inflate; unflip |
| GA-D2c-07 | LAW 2 line missing | `SLK [('1', 'DS 2.00 d …', False, True, True, 'unchanged'), ('2', 'DS 2.00 d …', False, False, False, …)` (2 at 50 %, no Stop: no `progress_x`); INS `('1', 'Activity 1', True, 'DS 1.00 d (was 0.00 d, +1.00 d)', …)` with 1 at 50 %, no Stop | ACCEPTED — LAW 2 line + SLK/INS ids |
| GA-D2c-08 | mutant gap (L-1) | `TL … 6 Lane B color 1 part None progress None … px None mark False check True`; `CMP deck names Done: ['Done: Activity 6', 'Done: Activity 7']` | ACCEPTED — M7, cap 7 |
| GA-D2c-09 | LAW 1 sink gap | the Compare renderers gain `Done:` / `Done mark:` names and the run; the brief's LAW-1 test named one slide; `_DEFS` maps Text3 to a second "Phase" (`(TEXT3, "Text2", "Phase"),  # the crafted twin`) | ACCEPTED — both slides, `APART` |
| GA-D2c-10 | anchor signature | `def _legend_glyph(pg: _Page, kind: str, label: str, x: float, cy: float, color: int) -> None:` (no size) | ACCEPTED |
| GA-D2c-11 | fixture names | `MARKS = "&lt;b&gt;&amp;&quot;&apos;"` only at `tests/reports/test_onepager_progress_layout.py:909`; `LANE, PHASE, STAGE, OWNER, FLAG = (f"ext:{n}" …)` at schedule_tables:127; `TODAY = dt.date(2026, 3, 1)` at :61 | ACCEPTED |
| GA-D2c-12 | test wording | geometry: radius `min(w, h) * 0.16667`; a clip inside the corner shortens the polygon's y-extent (P7 prototype `inside()` already tests "inside", not "equal") | ACCEPTED |
| GA-D2c-13 | NUMBERS drift | `pdf.py:129 _ROUND_F = 0.16667`; `pptx.py` has none | ACCEPTED (minor) |
| GA-D2c-14 | test wording | `encode_runs('DS −2.00 d', True)` → `[('F2', b'DS '), ('F3', b'-'), ('F2', b'2.00 d')]`; `run_width.out`: `NEG runs 4 over (nat-w>1e-6) 0`, `SSI-C runs 9 over … 0`, `SSI-C-nowin runs 9 over … 0` | ACCEPTED (wording); the no-`Tz` premise itself REFUTED as an attack — it stands with the run painted |
| A-15 | premise P1 (tones) | `LANE_TONE 1E3C64 D99464 26512C 502967 D1B060 6DB3B3 682133 37461F 30486B 5B472E` / `equal daylight css True` / `min ink:tone 8.37`; mark:hue min `4.78` (hue 10); grep of `sf-themes.css` daylight block: `--lane-1-done:#1E3C64` … `--lane-10-done:#5B472E` | REFUTED (premise stands) |
| A-16 | premises P2-P6 | `TL deck names Done: ['Done: Activity 3'] Done mark: []`, `TL legend shape '…Stop date' fill 8C6D46`, `custGeom count 0`, `W n clips 0`; P3 six lines identical (e.g. `1 Lane A color 0 part 0.428571 … px 219.3548 mark True check False inside True ink FFFFFF`); P4 `TL items 40 shaded 5 marks 4 whole 1`, `SWITCHED … slack runs 9 inside 0 neg 1 shaded 5`; P5 `('1', 'Activity 1', True, 'DS 1.00 d (was 0.00 d, +1.00 d)', …)`; P6 `pdf: '(S1<b>&' encoded True P1 in pdf False` | REFUTED (premises stand) |
| A-17 | premise P7 | `prototype cases 48 bad 0`; `grep -c 'rect mutant red'` → `44` | REFUTED (stands) |
| A-18 | premise P8 (baselines, one process each) | `22 passed` (record_2_2); `10 passed, 89 deselected` (progress_layout -k); `8 passed` schedule_shapes; `73 passed` pptx_roundtrip; `31 passed` legend_caption; `28 passed` deck_fallback; `42 passed, 6 skipped` onepager_deck; `2 failed, 40 passed` pdf_export (the two `pdfdetach`); `100 passed in 123.79s` painters | REFUTED (stand) |
| A-19 | by-hand parts (L-15/L-15a) | TL1 3/2 08:00→3/9 17:00, Stop 3/5 17:00: 291600/637200·7 = 3.203 → k 3 → 0.428571; TL2 273600/378000·4 = 2.895 → k 3 → 0.75; TL5 num = den → k = (2·4·den + den)//(2·den) = 4 = days → 1.0; CMP3 205200/378000·4 = 2.171 → k 2 → 0.5 — all equal the layout (`head_paint.out`, `tl_fixture.out`) | REFUTED (stand; no superseded witness used) |
| A-20 | L-1 / 4-arg `shade_part` / 12th cell | `def shade_part(milestone: bool, percent: float \| None, done_part: float \| None, schedule: bool)` at HEAD; the brief never computes a part, never touches the record (`NOT yours: … the record`), keeps the summary's check (TL 6, CMP 6) | REFUTED (honoured) |
| A-21 | readers keyed on names | `pptx_read.py` selects `descr.startswith(SETTINGS_DESCR)` / `ITEM_DESCR` only; no `src` reads `Done: `; `freeform` writes `self._cnv(name)` with no `descr` | REFUTED — LEAD 1's default (span named `Done: X`) breaks no reader |
| A-22 | OWNS | PLAN-R §2 D2c row = `reports/pptx.py`, `reports/pdf.py`; `tests/reports/test_onepager_painters.py`, NEW `test_onepager_progress_exports.py` = the brief's; Pa owns `onepager.py`, `onepager_compare.py`, `web/onepager*.py`, `test_onepager_deck.py` (skips), `deck_population.py`, NEW `test_onepager_deck_layout.py`; D2b owns `page_space_*.py`, `test_onepager_page_space.py`, NEW `test_onepager_progress_oracle.py` | REFUTED — exact, no file twice in G2 |
| A-23 | sources spot-checked | plan9 brief item 4 = this brief's legend glyph (`LANE_PALETTE[0]`, left 6 pt `LANE_TONE[0]`); D2-PLAN b.3 mark `max(x0, progress_x − 1) ≤ x ≤ progress_x`, strict `<`, inside ink `≥ 4.78:1`; JUDGE-D row 1 MERGE "when `done_part == 1.0` return `drawn[1]` exactly" = `progress_x` at HEAD (`if part >= 1.0: return drawn[1]`), so TL 3/5, CMP 7 carry no mark | REFUTED (read right) |
| A-24 | red twins | at HEAD: `LANE_TONE` / `done_span_points` absent (AttributeError); 0 `custGeom` and 0 ` W n` (no span/mark); `'DS ' in deck False` (no run); progress chip fill `8C6D46`; the alt-text test is a PIN with teeth M6; the LAW-1 test red on the two span names | REFUTED — each named test can fail; M1-M7 each name a test that goes red |
| A-25 | Z1/Z2/Z3 | the pin asserts `"progress" not in _kinds(lay) and "slack" not in _kinds(lay)` on the three cases: no `progress_x`, no `slack` → no new shape | REFUTED (the digests cannot move through D2c's branches; to be re-run by the builder) |
UNVERIFIED (carried): the PPTX span's missing outline over the bar's white line and the 1-pt mark under an inside label (LEAD 2: by
eye, D2e); LibreOffice's drawing of a `custGeom` span (the interop file, one run, by the builder).
