# STAGE D2 (LODESTAR 2.5.0) — progress shading, the extra fields and driving slack on the slide — THE PLAN (REVISED)

REVISED by `D2-revise`, 2026-12-05 from 12:46Z, after the attacks `truth` (D2T-01..06) and `build` (D2B-01..08). Every change an
attack made is marked `[D2T-nn]` / `[D2B-nn]`; the table of rulings with the evidence lines is `$B/plan9/REVISION-D2.md`. The reviser
re-ran every finding on its own copies (`$B/scratch/D2-revise/t` = `git archive 254ea1f9 …`, `…/proto` = a copy of the planner's
prototype; imports proven) — notes `$B/notes/D2-revise.md`.

Planner `D2-plan`, session 8 (A174), 2026-12-05, from 12:17Z (`date -u`). Model: NOT the lead's — every fact below carries the
command or probe that printed it; the lead re-runs before use. B = `/tmp/claude-0/s/422178489013/scratchpad/build`.
Tree judged: `254ea1f9` as the scratch copy `$B/scratch/D2-plan/t` (`git archive 254ea1f9 src tests tools pyproject.toml lodestar
docs/STATE/lodestar-2.4-build`; import proven: `PYTHONPATH=$PWD/src python -c "import schedule_forensics as s; print(s.__file__)"` →
`…/scratch/D2-plan/t/src/schedule_forensics/__init__.py`). The main tree's head was `a54b6a97` when read (documents only since
`254ea1f9`: `git diff --stat 254ea1f9 a54b6a97` lists 15 files, all under `docs/STATE/`).
THE PROTOTYPE (section f): `$B/scratch/D2-plan/proto` = that copy + `probes/make_proto.py` + `probes/make_proto2.py` (import proven:
`…/proto/src/schedule_forensics/__init__.py`). Probes and outputs: `$B/scratch/D2-plan/probes/`. Notes: `$B/notes/D2-plan.md`.
Sources read: COMMON-S8 (whole), the brief (whole); CONTRACT: the ask, rulings 1-18, G1-G10, G34, G35 (head), G38-G45, G49-G51,
R-L1, D6, D7, the stage table, "What stage F owes"; STAGE-RULES (whole); plan8: REST-OF-C-PLAN §(a), REVISION8 (head), the brief P2
(whole, as the model); S8-lead.md's LESSON (a sub-stage's must-hold list is the planner's guess — only the lead's whole regression
set finds the file nobody named); both maps (whole). NOT read whole: the five painters (their bar, label, run and legend code was
read: `lodestar_slide.js` items + legend; `pptx._label`, `_dates`, `shape`, `freeform`; `pdf._path`, `freeform`; the two
layouts' `pack`/`draw`/`scene`); `onepager.js` / `onepager_compare.js` were NOT read (the map's §2 is carried, UNVERIFIED by me).

SCOPE. IN: D6 whole except ruling 16. OUT: ruling 16 in every form (the delta basis — its delta on the slide is NOT planned; the
data map §5: no D6 sentence needs it); every control of the page (stage C); stage E; stage F (version, README, installers); any new
NUMBER — the painters paint what the documents hold; the two derivations below (`progress_x`, the slack run's text) are marked.

## (a) What D6 asks, sentence by sentence, against the tree (`254ea1f9`)

| # | D6 / rule | status | evidence (command → line) |
|---|---|---|---|
| 1 | `Placed.progress` (the percent) | NOT BUILT | `grep -rn "ADDED_2_5" src tests tools --include=*.py \| wc -l` → `0`; `Placed` ends at `finish_w` (read: `onepager.py::Placed`) |
| 2 | `progress_x` (where the completed span ends) | NOT BUILT — a DERIVATION (b.2) | as 1 |
| 3 | completed span = hue mixed 35 % toward "the theme's ink", a token per hue and view, a table for print | NOT BUILT; NEEDS A RULING (the lead's): as written it FAILS AA on light views and print | `probes/tone.py` (copy t) → `lodestar:bright \| A_toward_label_ink \| 2.83`, `export:print \| A_toward_label_ink \| 2.99` (inside ink on the tone); option C → `lodestar:bright \| C_away_from_inside_ink \| 8.50`, min over all 10 views/tables `6.56` (polaris:jarvis) |
| 4 | clipped to the bar's shape | NOT BUILT (no painter clips: map §2, `grep -ci clip` → 0 in all five — carried) | design b.3 |
| 5 | legend "Shaded: % complete" when any item carries a percent | NOT BUILT; NEEDS A RULING (every schedule item carries a percent, 0.0 when the file stores none: data map p2 `uid 4 percent 0.0`) | REVISED [D2T-01]: the entry shows exactly when a kept item HAS a `progress_x` (b.5) — the proto's "percent > 0" drew the entry with nothing shaded: `P1 item 1 … progress None progress_x None` / `P1 legend kinds [… 'progress' …]` (`$B/scratch/D2-revise/probes/p_timeline.py` on proto) |
| 6 | extras: ` · <label> <value>` after the name, each selected field with a value | NOT BUILT (`build_layout` has no `extra_fields`; data map p4 F3 `[]`) | proto: `T item 1 'Activity 1 · Stage (Text3) S1<b>& · Phase (Text2) P1<b>&'` (`probes/sched_same.proto.out`) |
| 7 | slack run `DS 12.00 d` / `(was 15.00 d, −3.00 d)`, change always signed, U+2212, `+0.00 d` | NOT BUILT; the change is HELD (`CompareRow.slack_change_days`, data map p2) | proto: `C item 1 … slack 'DS 2.00 d (was 1.00 d, +1.00 d)'`; `format_signed_days(-3)` → `−3.00 d`, MINUS `0x2212` (re-run) |
| 8 | neutral ink, never the date-status colours | NOT BUILT — and `PlacedCompare.delta`, the existing run slot, IS painted in status colours by painters 1, 3, 4, 5 (map §2, read in `lodestar_slide.js`: `"lss-delta " + … "is-st-" + slug(p.status)`; `pptx` Compare passes `run_color`) → a NEW field `slack` | muted ink on the ground: `lodestar:* 5.62..12.85`, `polaris:* 5.0..5.95`, export `_MUTED` on white `5.83` (re-run) |
| 9 | the target reads `DS 0.00 d (target)` | NOT BUILT | proto: `C item 4 slipped … slack 'DS 0.00 d (target)'` |
| 10 | a legend entry names the target, by name only while drawn, else "Unique ID N" (G49) | NOT BUILT; "drawn" = SELECTED (`lodestar_schedule._with_state`, data map §4) | b.6 |
| 11 | run + legend only while "show driving slack" is on; data whenever a target is set (G38) | the DATA part BUILT (B4/B6: tables, record); the PAINTING NOT BUILT | proto Z3 (target set, show off) = pristine bytes (f) |
| 12 | tables: three columns, G34's words | BUILT (stage B6, `SLACK_HEADERS`; map) | carried, not re-run |
| 13 | a change of slack alone is not a change-log entry | BUILT by construction (status is judged on dates; slack is not read by `_status`) — a test is owed (D2a) | read: `_status(start_delta, finish_delta)` |
| 14 | layout fields in `ADDED_2_5`, never `ADDED_2_4` (G43) | NOT BUILT | 1 |
| 15 | both lists schedules (no slack drawn in a mixed pair, G39) | the state BUILT; the painting NOT | data map p4 `F9 mixed: … prior_slack None` |
| 16 | ruling 15: the page's "the slide draws none of this yet" | FOUND: `web/lodestar_studio.py::_SLACK_WHERE` ends "the slide itself does not draw driving slack yet." (grep `draw driving slack yet` → that line only; no test pins it: `grep -rln "_SLACK_WHERE\|draw driving slack yet" tests src` → `src/…/lodestar_studio.py` only) | → D2e |

## (b) THE DESIGN

### b.1 The layout fields — `ADDED_2_5` (`reports/onepager.py`, beside `ADDED_2_4`)
`ADDED_2_5_ITEMS = ("progress", "progress_x", "slack")`, `ADDED_2_5 = ADDED_2_5_ITEMS` (no slide field). Both item classes gain all
three, last, with defaults that draw nothing: `progress: float | None = None`, `progress_x: float | None = None`, `slack: str = ""`
(the Timeline never sets `slack`; one tuple for both classes keeps every strip symmetric, as `ADDED_2_4_ITEMS` is). `CompareRow`
(a document, not a layout) gains `current_percent: float | None = None`, last, set in `compare_onepager_docs` from the CURRENT
item (`from_current` and the matched row) — the Compare slide's only way to a percent (data map p4 `F2 … []`).
The EXTRAS take NO field: they are FOLDED INTO `label` (b.4) — so painters draw them with no change, the oracle measures them as
the label it already measures, and a long one wraps onto rows of its own like any long name (proto, the UNCHANGED oracle:
`probes/oracle_extras.py` → `E12 items 12 … faults 0 [] … widest label 295 own-rows 4`). G43 anticipated "the runs of the extras"
as fields; none is needed (a design choice: LEAD Q1).

### b.2 `progress_x` — NUMBERS — the lead's model checks this
One function, `reports/onepager.py::progress_x(a, b, drawn, percent) -> float | None`, called by both layouts:
- `a = x_of(s)`, `b = max(x_of(f), a + 3)` where `(s, f) = when_drawn(start, finish, milestone)` of the CURRENT dates — the bar
  BEFORE a window cuts it, with the slide's 3-pt floor (the same `xe = max(xe, xs + 3)` both packs apply); `drawn = (x0, x1)` the bar
  AS DRAWN (`Placed.x0/x1`; Compare `pk.cur`).
- `percent is None` or `percent <= 0` → `None`. `p = min(100.0, percent)` (the reader already clamps to 0..100: data map p3
  `E4 … stored 33.3, 150, -5 → 33.3, 100.0, 0.0` — carried; the layout clamps again because a restored record is text: a record
  whose percent cell reads "150" IS restored as 150.0 — `p_restore.py` on proto → `tampered restore: accepted` /
  `tampered items [('1', 150.0, True), …]`; READ `session_payload._values_of`: an isfinite check, no range check).
- `px = a + p / 100 * (b - a)`; `px <= drawn[0]` → `None` (the done part lies wholly before a window's left edge); else
  `min(px, drawn[1])`. `Placed.progress = min(100.0, percent)` — THE CLAMPED value [D2T-03] — exactly when `progress_x is not None`,
  else `None`; so `progress` always lies in `(0, 100]`, as the oracle's `progress_field` demands. (The restore's own missing range
  check is in `session_payload.py`, a file no D2 sub-stage owns: the lead's item, L5.)
- ONE COMPUTATION [D2T-01]: `scene()` (both layouts) computes every kept bar's `progress_x` from its dates — x is a function of dates
  and of `t0`, `t1`, `x0`, `x1` only, all known before packing — keeps them by uid, decides the legend entry from them (b.5), and
  `draw()` writes the same values onto the items. Never a second predicate.
- Calendar-linear in x over the bar's drawn dates — NOT MS Project's working-time "complete through" date (the reader holds no
  Stop/Resume: UNVERIFIED that it could). So the shading is APPROXIMATE across non-working days [D2T-06]: 50 % of Mon 3/2–Fri 3/13
  ends 5.5 calendar days in, where the working-time point is the end of Fri 3/6 (5.0) — `p_timeline.py` on proto → `P2 …
  progress_x in days after 3/2 5.5 today in days after 3/2 7.0`. The operator's O1 says "approximate". A milestone (file-marked, G4/G28/G42), a risk, a ghost, a REMOVED row: `None`. A summary
  drawn as a bar: its own percent. 100 % → `progress_x == x1` (the whole bar in the tone) AND today's check (G8, `item_done`).
  Elapsed durations: irrelevant (x is from dates). A 3-pt bar at 50 % → `a + 1.5`. A bar cut by the window on both sides: `p` of
  the TRUE span, clamped to what is drawn. Proto: `T item 1 … progress 40.0 x0..x1 666.67 669.67 progress_x 667.87` (a 3-pt bar,
  40 %: 666.67 + 1.2); `C item 1 … progress 100.0 px 587.67 x0..x1 584.67 587.67`; `C item 2 … progress 50.0 px 594.04 x0..x1
  592.54 595.54`.

### b.3 What each painter draws for the completed span
The tone is a TOKEN PER HUE AND VIEW (b.7). The span = THE BAR'S OWN SHAPE, painted again in the tone, CLIPPED TO `x <= progress_x`
— so the left corners are the bar's own in every painter and the right edge is square. Painted right after the bar, before the
check, the dates and the label (z-order: bar, span, check, dates, label). Nothing else changes.
1. `lodestar_slide.js`: a `<clipPath id=…>` holding `<rect x=p.x0 y=p.y-barH/2 width=p.progress_x-p.x0 height=barH>` and a copy of
   the bar `<rect … rx=1.2 class="lss-glyph lss-done-span" fill="var(--viz-N-done)" clip-path="url(#…)">`; ids unique per paint
   (`"lss-pc-" + paintSerial + "-" + itemIndex`); `aria-hidden`.
2. `onepager.js` / 3. `onepager_compare.js`: the same with class `op-done-span` / `opc-done-span`, fill `var(--lane-K-done)`.
4. `pptx.py`: no clip primitive → `s.freeform(points, fill=tone, closed=True, line=None, name=f"Done: {p.name}")` where `points` =
   the bar's roundRect outline (radius `min(w, h) * 0.16667`, DrawingML's default — `pdf._ROUND_F`) sampled at 8 segments per
   quarter arc, intersected with the half-plane `x <= progress_x` (one Sutherland–Hodgman edge). One helper,
   `pptx.done_span_points(x0, x1, y0, h, px) -> list[tuple[float, float]]`, tested to stay inside the bar by ≤ 0.01 pt.
5. `pdf.py`: `q`, the rectangle `x0 y (px−x0) h re W n`, then the bar's own `roundRect` path filled in the tone with the bar's own
   white line, `Q` — the same call that drew the bar, clipped.
Bar painted with the switch `DATE_RUNS` off or on: the same. A bar narrower than 1 pt: drawn as computed (no floor — the oracle
judges the field, not the pixels).

THE DONE MARK [D2T-02] (a lead decision, L2, and the operator's O1-A): the tone alone is often close to invisible — hue:tone
separation is `1.07 .. 1.84`, 49 of 80 hue × view pairs below 1.5:1, none at 3:1 (`$B/scratch/D2-revise/probes/p_sep.py` on t →
`pairs 80 below 1.5:1 49 at/above 3:1 0`, worst `lodestar:contrast hue 5 5BFF9E tone 94FFC0 sep 1.07`) — and NO tone can reach 3:1
from its hue while keeping the inside ink at 4.5:1 for 45 of the 80 pairs (`r_feasible.py` → `rows 80 with a tone at sep>=3 AND
inside ink>=4.5: 35`), so a separation floor in D2t is REFUTED as a remedy. Instead every painter draws, when
`progress_x < x1` (strictly: none at 100 %, none where a window cut the bar's right end before its done point), a MARK: the bar's own
shape clipped to `max(x0, progress_x − 1) ≤ x ≤ progress_x` (one point wide, inside the bar), filled in the bar's existing INSIDE INK
— which is `≥ 4.78:1` against both the hue and the tone in every view and the print table (`r_feasible.py` → `MARK polaris:daylight
… 4.78`, `MARK export:print … 4.78`, all others higher), past WCAG 1.4.11's 3:1 for a graphic. No new token, no new layout field (the
mark is a function of `progress_x` and `x1`). Z-order: bar, span, mark, check, dates, label. Names: `lss-done-mark`, `op-done-mark`,
`opc-done-mark`; deck/PDF shape name `Done mark: <item name>`; oracle glyph `done-mark`. A date or a label set inside the bar may
cross the mark (same ink): UNVERIFIED legibility — D2p renders that case and looks.
1. Browser painters: a second `clipPath` (`…-m` id) with the rect `max(x0, px−1) .. px` and a second copy of the bar in the inside
   ink (`var(--viz-H-contrast)` as `laneInk` gives it / Polaris² `var(--lane-K-ink)`), `aria-hidden`.
2. `pptx.py`: `done_span_points(x0, x1, y0, h, px, left=None)` gains `left` (a second half-plane `x >= left`); the mark is
   `freeform(done_span_points(…, px, left=max(x0, px − 1)), fill=ink, name=f"Done mark: {p.name}")`.
3. `pdf.py`: the same `q … re W n … Q` clip as the span with the rect `max(x0, px−1) .. px`, the bar's path filled in the ink.
THE SPAN IN THE REVEAL [D2B-06]: LODESTAR's span and mark carry `class="lss-glyph …"` and the bar's own `style` (`transform-origin`
and `--d`), so `.lss.is-reveal .lss-glyph{animation:ls-grow…}` (`lodestar_studio.css`) grows them with their bar, never before it.
PDF CLIP [D2B-07]: `_Page.shape` has no clip today (READ) — D2c adds one primitive (`_Page.clipped(x, y, w, h, prst, …)` or a `clip=`
argument) used by span and mark; every PDF span/mark is preceded by `_Page._mark`'s comment `% Done: <name>` / `% Done mark: <name>`.

### b.4 The extras' run — LAW 1 — the lead's model checks this
`reports/onepager.py::extras_text(extras, fields) -> str` = `"".join(f" · {label} {value}" for key, label in fields if value)`,
`·` U+00B7, in SELECTION order (`fields` = `OnePagerDoc.extra_fields` / `CompareDoc.extra_fields`), a field whose value is `""`
skipped, values AS HELD (`display()`: no cut, no escaping in the layout — each painter escapes as it does a name). Appended to the
label AFTER the whole label: a bar with dates at its ends → `Name · Stage S1`; a milestone → `Name (3/9/26) · Stage S1`; a bar
whose dates have no place → `Name (3/2/26 – 3/6/26) · Stage S1`. `build_layout` gains `extra_fields: Sequence[tuple[str, str]] =
()` (its only caller, `web/onepager.py::_onepager_layout`, passes `doc.extra_fields` in BOTH calls: grep → lines 247 and 256 only).
Compare: the CURRENT side's values (`r.current_extras`) with `doc.extra_fields` (CURRENT's selection); a row with no current
side (REMOVED, a duplicate's prior copy) carries none (LEAD Q4). Ink: the label's (outside: the label ink; inside a bar: the bar's
inside ink — which the tone keeps AA, b.7).

### b.5 The legend entries
- `("progress", "Shaded: % complete", -1)` after `done`, exactly when some KEPT item of `scene(k)` (`seq`, the rows the capacity
  step keeps — as `done` is decided) has `progress_x is not None` as b.2's ONE COMPUTATION gives it, on both slides [D2T-01] — so a
  schedule at 0 % (or an Excel list: percent `None`) draws no entry and its bytes do not move (f), and a bar whose done part lies
  wholly before a window's left edge draws no entry either (the proto's "percent > 0" drew one there: `P1 legend kinds […
  'progress' …]` with `progress_x None`). Glyph: the activity symbol's 10 × 5 box in the FIRST
  lane hue (LODESTAR `--viz-3`, `PAL[0]`; Polaris² `--lane-1`; exports `LANE_PALETTE[0]`), its left 6 pt in that hue's tone.
- `("slack", <words>, -1)` after `progress` on Compare when any shown row carries a slack run. Words (LEAD Q6 for the exact
  sentence): `DS: driving slack to <name> (working days)` while CURRENT's `SlackInfo.target_name` is non-empty, else
  `DS: driving slack to Unique ID N (working days)`. Glyph: the text `DS` in the run's face and the neutral ink (as `new` draws
  "NEW"). LAW 1 — the lead's model checks this.
  A LONG NAME [D2T-04, D2B-05] (lead decision L3): the whole legend steps down with the entry's width (`LEGEND_SIZES = (6.5, 5.75,
  5.0)`, then `legend_zone`'s emergency `max(2.0, …)`): proto → `name 255 … legend_pt 5.0 … faults []`, `name 400 … legend_pt
  3.94…`, and a 1000-character name runs OFF the slide — `legend slack x 108.0 w 1070.5 right 1178.5` (W = 960) with the oracle
  naming it `Fault(kind='off_slide', where='legend:8', …)` at `legend_pt 2.0` (`$B/scratch/D2-revise/probes/p_longname_r.py 1000`).
  RULE (default): the entry carries the name only while `22 + label_width(entry, 1.0) * LEGEND_SIZES[-1] <= x_right − LEGEND_X0`
  (the entry fits one legend row at 5.0 pt — `legend_zone`'s own width test at its smallest normal size); otherwise it reads
  `DS: driving slack to Unique ID N (working days)` — G49's own words, nothing cut, no new constant. The target's own row still
  reads `DS 0.00 d (target)`. The slack entry is computed by `slack_legend(doc, x_right)` (no `assert` in `src` [D2B-08]: the entry
  is added only when a run exists, so the caller guarantees a target; a guard returns `""`).
- Every painter's legend branch learns BOTH kinds: today an unknown kind falls into the lane-chip `else` (map §2; carried: `pptx.
  LANE_PALETTE[-1 % 10]` → `8C6D46`).
- "Complete" (`done`) already shows on EVERY schedule slide (`item_done` is `False`, not `None`, below 100 %: proto `T legend
  [… ('done', 'Complete'), ('progress', 'Shaded: % complete') …]` with every item at 40 %). Pre-existing; LEAD Q3.

### b.6 The slack run — NUMBERS and LAW 1 — the lead's model checks this
`reports/onepager_compare.py::slack_run(r: CompareRow, doc: CompareDoc) -> str`, `""` unless ALL of: `doc.prior_slack` and
`doc.current_slack` are both not `None` (both lists schedules: a mixed pair has `prior_slack None`, data map p4 F9), CURRENT's
`target is not None`, CURRENT's `show_slack`, the row has a current side, `r.current_slack_days is not None`, and the row is not a
risk. Then, with `v = format_value_days(r.current_slack_days)`:
- the target's own row (`r.uid == str(target)`): `DS {v} (target)` — whatever the change switch;
- `show_change` and `r.prior_slack_days is not None` and `r.slack_change_days is not None`:
  `DS {v} (was {format_value_days(prior)}, {format_signed_days(change)})`;
- otherwise `DS {v}` (an ADDED row; a prior refusal or off the prior's trace; two day lengths — the change is `None` there, and
  no "was" in another day length is set beside it: LEAD Q5).
- TWO DAY LENGTHS, SAID [D2T-05, in part]: when a run is drawn and `slack_day_note(doc)` is non-empty, `build_compare_layout`
  appends that sentence to the layout's `notes` — the PAGE then shows it under "Read with an assumption" beside the slide (READ
  `lodestar_studio.py`: `assumed = lay_notes + tuple(cdoc.notes)`). The slide FACE has no notes area and gains none (the Excel
  export's "Notes" table already carries the sentence: READ `onepager_compare.py`, `Table("Notes", …, slack_day_note(doc) …)`).
  Proto today: `TWODAYS slide notes [] day note Driving slack change not computed: …` (`p_slack_cases.py`).
`format_value_days` is NEW in `reports/schedule_slack.py`: `format_days(v).replace("-", MINUS)` — U+2212 for a negative VALUE, as
the drawer's `_days` writes it; `format_days` itself stays ASCII (pinned: `test_schedule_slack.py::test_days_are_the_products_
minutes_to_days_and_format_days_writes_them_one_way`). The run follows the label AFTER `delta` (blank today: `LABEL_VARIANCE =
False`), in the run's face (the delta's mono face; the layout measures `" " + " ".join(x for x in (delta, slack) if x)` with
`MONO_CHAR_W`), in the NEUTRAL ink: LODESTAR `--text-muted`, Polaris² `--muted`, exports `_MUTED` — and, when the label stands
inside its bar, the bar's inside ink (never a status colour). REMOVED rows: no run (G34). Proto runs: `DS 2.00 d (was 1.00 d,
+1.00 d)`, `DS 1.00 d (was 0.00 d, +1.00 d)`, `DS 0.00 d (target)`.

### b.7 The tones — NUMBERS — the lead's model checks this
ROUNDING, EXACT [D2B-04]: half-up is computed in INTEGERS, `tone_c = (13 * hue_c + 7 * pole_c + 10) // 20` (= ⌊0.65·hue + 0.35·pole
+ ½⌋ with no float). Python's `round` (the planner's `probes/tone.py`) differs on exactly four channels, all `.5` ties
(`$B/scratch/D2-revise/probes/tone_round.py` → `channels 240, disagreements 4`): `lodestar:dark` hue 1 blue 223 (round: 222),
`lodestar:bright` and `lodestar:print` hue 3 blue 249 (248), `polaris:apollo` hue 7 green 171 (170). The print table has no tie, so
`LANE_TONE` stands as listed below.
THE RULE (my default, LEAD Q2 / OPERATOR Q1): the tone = the bar's hue mixed 35 % (per channel, sRGB, rounded half-up to an integer)
AWAY FROM the bar's inside ink — toward white when the inside ink is darker than the hue, toward black when it is lighter. Then
the bar's existing inside ink is the tone's too (the mix moves luminance away from the ink: monotone), so a date, a name or a run
inside a bar keeps ONE ink across `progress_x` — no text is split, no second ink token exists. D6's literal rule (toward the view's
label ink) fails 4.5:1 for that ink on every LODESTAR hue in Bright and print (2.83) and on three export hues (`C55A11 … 3.00`,
`B8860B … 3.73`, `1F8A8A … 3.16`: map §3, carried). Separation hue:tone under the rule: dark views `1.07..1.45`, light views and print
`1.46..1.84` (`probes/tone.out`) — too close to SEE in the dark views on their own, hence THE DONE MARK (b.3) [D2T-02]. Consequence
in pictures: on screen (all four views) the finished part is LIGHTER than the bar; in
the exports 7 of the 10 print hues (white ink) get a DARKER finished part and 3 (black ink) a LIGHTER one.
Tokens: LODESTAR `--viz-N-done` (N 1..6) in `:root` (dark), `[data-theme="bright"]`, `"contrast"`, `"console"` and the `@media print`
block, LITERAL hex (no `color-mix`); Polaris² `--lane-K-done` (K 1..10) in its four themes; exports `reports/pptx.py::LANE_TONE`
(ten hex, beside `LANE_PALETTE`; `pdf.py` imports it as it imports `LANE_PALETTE`). The values are what the rule computes
(`probes/tone.py` prints the print table: `C print hue 1 2E5C9A tone 1E3C64 …` … `hue 10 8C6D46 tone 5B472E`) — the builders
re-derive and PIN them by a test that computes them independently (b.8, D2t, D2c).

### b.7a The slack run in the oracle and the DOM [D2B-03]
The DOM reader (`page_space_painters.SVG_TEXTS`) reads `<text>` elements and THEIR class only (READ: `querySelectorAll('text')`,
`cls` = the `<text>`'s class) — a `<tspan class="lss-slack">` never becomes a role. So NO oracle role `slack` exists: the run is part
of its label's `<text>` and of the oracle's label box (`_Builder.text(… extra=" ".join(x for x in (delta, slack) if x))`), and
`dom_scene` already compares the painted string with the model's (`t["text"] != box.text` → a problem). "A painter that drew nothing"
is caught by `painted.problems == []` (`dom_scene`'s "in the model, never painted" / "painted …, the model has …") — NOT by `unplaced`,
which skips a model text it never found (`unplaced.py` on t → `unplaced on a painter that drew nothing: []` while `dom_scene
problems: 24 ["in the model, never painted: …`). The CSS classes `lss-slack` / `opc-slack` stay (they carry the neutral ink).

### b.8 Capacity — what gives way (LEAD Q7)
NOTHING yields first: the extras and the slack run lengthen a label; `take_row` then packs more rows, the floors step down, and past
`EMERGENCY` the last rows are left off by name, as today (`settle_capacity`). The dates at the bar keep their places (a run is part
of the NAME's extent, after the finish date). The alternative (the extras yield before a row is left off, as the legend's chips do)
is a change to `settle_capacity` — not planned.

### b.9 What the plan does NOT change
No painter computes geometry beyond the clip (b.3). `/api/state` gains no key (the fields ride in `layout`, `asdict`). No new
session attribute. The tour stays 7. The Excel export stays tables only. Every new layout code path is std-lib and Python 3.10.

## (c) The sub-stages (one owner per file at a time; groups' members share no file)

| id | one line | OWNS | after | group |
|---|---|---|---|---|
| D2a | the layout: `ADDED_2_5`, `progress_x` (one computation, clamped) [D2T-01, D2T-03], `extras_text`, `slack_run`, `format_value_days`, `CompareRow.current_percent`, the two legend entries (long-name rule [D2T-04]), the day sentence in the notes [D2T-05], `build_layout(extra_fields=)` | `reports/onepager.py`, `reports/onepager_compare.py`, `reports/schedule_slack.py`, `web/onepager.py`; tests: `test_onepager_date_runs.py`, `test_onepager_window.py`, NEW `tests/reports/test_onepager_progress_layout.py` | F carried in? NO — F owns `lodestar_studio.py`/`size_notes` (in `onepager.py`!): **D2a starts after F is carried in** | G1 |
| D2b | the oracle: the new rules (incl. `done-mark`), schedule-shaped cases, NO new role [D2B-03] | `tests/reports/page_space_oracle.py`, `page_space_painters.py`, `page_space_population.py`, `test_onepager_page_space.py`, NEW `tests/reports/test_onepager_progress_oracle.py` | D2a | G2 |
| D2t | the tones: CSS tokens of the four LODESTAR views + print and the four Polaris² themes, pinned | `web/static/lodestar_tokens.css`, `web/static/sf-themes.css`, `tests/web/test_onepager_bar_ink.py` | D2a | G2 |
| D2c | the two exporters: the span, the MARK [D2T-02], the PDF clip primitive [D2B-07], the slack run, the legend kinds, `LANE_TONE` | `reports/pptx.py`, `reports/pdf.py`, `tests/reports/test_onepager_painters.py`, NEW `tests/reports/test_onepager_progress_exports.py` | D2a | G2 |
| D2p | the three browser painters: span, MARK [D2T-02], run, legend; clip judged by attributes + pixels [D2B-01] | `web/static/lodestar_slide.js`, `onepager.js`, `onepager_compare.js`, `lodestar_studio.css`, `app.css`; `tests/lodestar/test_lodestar_page_space_browser.py`, `tests/web/test_onepager_page_space_browser.py`, `tests/lodestar/test_lodestar_studio_browser.py`, NEW `tests/lodestar/test_lodestar_progress_browser.py` | D2b, D2t | G3 |
| D2e | the page's line (ruling 15), the five-painter render judge, the archive, the renders | `web/lodestar_studio.py`, `tests/reports/test_onepager_painters_render.py`, NEW `tests/lodestar/test_lodestar_progress_page.py`, `lodestar/LODESTAR.pyz` (rebuild) | all | G4 |

Why this order: every painter reads D2a's fields; the class names D2p paints are FIXED here (`lss-done-span`, `lss-done-mark`,
`lss-slack`, `op-done-span`, `op-done-mark`, `opc-done-span`, `opc-done-mark`, `opc-slack`), so no G2 member waits for D2p — D2b
maps NO class to a role [D2B-03]; D2c judges its bytes against the layout
(`test_onepager_painters.py` reads the layout, not the oracle). The ARCHIVE: no sub-stage before D2e rebuilds it (two groups would
collide on one binary); `tests/lodestar/test_lodestar_pyz.py`'s lockstep tests are EXPECTED red in G1-G3 worktrees and are named so
in each return; the lead rebuilds at each carry-in (so the group's regression set reads the archive green) and D2e at the end.
Shared files re-checked after the revision: `grep` of each brief's "You OWN" block — no file is owned by two members of one group
(REVISION-D2.md, "shared-file check").

## (d) THE ORACLE (D2b; tests only; typed from this plan, never imported from the layout)
Each rule is a FAULT kind added to `FAULT_KINDS` with a `test_mutation_*` twin that plants the fault and sees it named:
- `progress_field` — `(progress is None) != (progress_x is None)`; `progress` outside `(0, 100]`; `progress_x` set on a milestone, a
  risk, an item with no current shape (a ghost, REMOVED); `progress_x` outside `[x0, x1]` (1e-6).
- `progress_x` — the oracle RECOMPUTES b.2 from the layout's own timescale (`t0`, `t1`, `x0`, `x1` of the slide, the item's
  `start`/`finish` — Compare `current_start`/`current_finish` — and `progress`) and holds the field to it within 0.01 pt. A layout
  that drew the span over the WHOLE bar at 40 % trips it.
- `slack_text` — the run matches `^DS (−?\d+\.\d\d) d( \(target\)| \(was (−?\d+\.\d\d) d, ([+−]\d+\.\d\d) d\))?$` (no ASCII
  `-` anywhere); `was + change == now` in `Decimal`; at most one `(target)` per slide; no run on a REMOVED row or a risk.
- `slack_legend` — a run on the slide ⇔ one legend entry of kind `slack`; `progress_legend` — a `progress_x` ⇔ one entry `progress`
  (the layout now decides the entry by the same predicate [D2T-01], so a D2a built to this plan passes D2b's window cases; D2b keeps
  a window case where the done part lies wholly before the left edge: no `progress_x`, no entry).
- `done-mark` [D2T-02] — the scene emits, for each item with `x0 < progress_x < x1`, a glyph `done-mark` `max(x0, px−1) .. px` × the
  bar's y-extent, owned by the item and treated as part of its own bar by every overlap rule (a text of the item inside its bar may
  stand on it; nothing else can reach it without first being on the bar).
- `legend_off_slide` needs no new kind: `off_slide` already names a legend text that leaves the slide (`p_longname_r.py 1000` on
  proto → `Fault(kind='off_slide', where='legend:8', …)`); D2b's population carries a 255- and a 1000-character target [D2T-04].
- THE RUN IS IN THE BOX: `_Builder.text(… extra=…)` gets `" ".join(x for x in (delta, slack) if x)` (risk: impact first); mutant:
  the oracle drops the slack from the box → a planted run that crosses the next item is NOT named → the twin must see it named.
- THE POPULATION: `page_space_population.schedule_cases()` — at least 24 layouts built straight from hand-built MSPDI (the builders
  of `tests/reports/test_onepager_schedule_tables.py`, read-only): percents 0/1/50/99/100 incl. a 3-pt bar, a milestone, a summary,
  a window cutting a bar on each side; extras 0, 2 and 6 fields incl. a 122-character value and `S1<b>&"'`; a pair with a target,
  show on/off × change on/off, an ADDED and a REMOVED row, a target that is a summary (no values), two day lengths, a mixed pair.
  Every case judged with `faults(layout, expect=…) == []` and its JSON the same as its object.
- WHAT A PAINTER THAT DREW NOTHING TRIPS [D2B-03 — REVISED]: the slack run is part of its label's text (b.7a), so a painter that
  drops it trips `dom_scene`'s `problems` (`painted …, the model has …`); every DOM test asserts `painted.problems == []` (NOT
  `unplaced`, which is silent on a text it never found). The done span and the mark are GLYPHS counted per painter: exports by D2c
  (deck XML: shapes named `Done: …` / `Done mark: …`; PDF content stream: the comments `% Done: …` / `% Done mark: …` that `_Page._mark`
  writes [D2B-07]) and DOM by D2p (`.lss-done-span`, `.op-done-span`, `.opc-done-span` and the `*-done-mark`s) against the layout's
  count of `progress_x` (marks: of `progress_x < x1`).
- THE CLIP IS JUDGED BY ITS ATTRIBUTES AND ITS PIXELS, NEVER BY A BOX [D2B-01 — blocking]: Chromium reports a clipped element's
  UNCLIPPED box — `clipbox.py` → `span getBBox [10, 100] gBCR [18, 100]` for a span clipped to width 40, the same as `bar` and
  `unclipped` — so "the span's box inside its bar" can never go red. D2p asserts instead: (i) the span's `clip-path` is `url(#id)` of a
  `clipPath` in the SAME `<svg>`; (ii) that clipPath's one rect has `x == p.x0`, `width == p.progress_x − p.x0`, `y`/`height` the bar's
  (±0.01); (iii) the span's own rect equals the bar's (`x`, `y`, `width`, `height`, `rx`); (iv) the mark's clip rect is `max(x0, px−1)
  .. px`; (v) ONE pixel pair per view in the screenshot of a wide bar at 40 %: the pixel at `(x0+px)/2` on the bar's mid-line is the
  tone, the one at `(px+x1)/2` is the hue (± 2 per channel; UNVERIFIED whether anti-aliasing needs more — D2p measures and reports).
  The mutant "span not clipped" (clip rect as wide as the bar) is then red by (ii) and (v).
- CONTRAST (D2t, D2c): every hue × view × {bar, tone} × its inside ink ≥ 4.5:1, computed by the tests' own WCAG (`ratio`), and the
  tone token EQUAL to the rule's value recomputed in the test with the INTEGER half-up [D2B-04]; mutant: one tone set to D6's literal
  mix → red by name. The MARK: the inside ink against the hue AND against the tone ≥ 3:1 (WCAG 1.4.11; measured min 4.78) [D2T-02].
- FIVE PAINTERS AGREE (D2e): for one schedule pair, the pptx (LibreOffice → PDF → `pdftotext -bbox` for TEXT), the pdf (`pdftotext`),
  and the three browser painters' DOM each yield the same set of slack runs and extras-bearing labels as the layout; the counts of
  done spans and marks are read where they exist [D2B-07]: the deck's XML shape names, the PDF content stream's `% Done…` comments,
  the DOM classes — a PDF made by LibreOffice from the deck carries no countable span.

## (e) QC-3 — every load-bearing assumption of THIS plan, attacked

| # | assumption | check (executed) | result |
|---|---|---|---|
| 1 | `ADDED_2_5` does not exist; no test names it | `grep -rn "ADDED_2_5" src tests tools --include=*.py \| wc -l` (copy t) | `0` — SURVIVED |
| 2 | three defaulted item fields + `CompareRow.current_percent` do not move an Excel list's record or its six exports | proto: `PYTHONPATH=$PWD/src:$PWD/tests python -u -m pytest tests/reports/test_record_2_2.py -q -p no:cacheprovider` | `22 passed in 3.23s`; RED twin `proto_m1` (progress entry unconditional): `3 failed, 19 passed` — `…[timeline-pptx]`, `…[timeline-pdf]`, `test_mutation_a_changed_attachment_description_or_part_constant_moves_an_export_pin` — SURVIVED |
| 3 | a schedule at 0 %, no extras, no target (and a target with show OFF) draws exactly today's layout and exports | `probes/sched_same.py` run in t then in proto | identical lines `Z1 timeline zero% layout 90be6245e62167d5 pptx 185b2e2232e2821a pdf 8a78a73886e1fe42`, `Z2 … 4ad91f24e41fb719 … 3f23b7ec31fc8bec … e03a2c4b358e4414`, `Z3` = Z2; RED twin proto_m1: `Z1 … layout bf6f1cb878f9dc19 pptx 72976e3ac3aade3f pdf bb141b0bd058543d` — SURVIVED |
| 4 | exactly these pins move, and only by the new keys | proto, unpatched tests: `test_onepager_date_runs.py` → `3 failed, 89 passed, 1 skipped in 125.92s` (`test_added_2_4_is_exactly_what_both_placed_items_gained_after_their_last_field`, `test_the_layout_json_carries_the_new_keys_on_every_item`, `test_switch_off_is_the_pinned_2_2_population`); `test_onepager_window.py` → `2 failed, 13 passed` (`test_without_a_window_the_slides_are_the_pristine_slides`, `test_with_the_dates_at_the_bar_the_slides_move_only_where_the_ruling_moves_them`). With `ADDED_2_5` stripped/allowed (5 lines; `_ADDED_ITEM_FIELDS`): `3 passed in 58.10s`, `15 passed in 0.36s` | SURVIVED for these two files; the rest of the suite NOT run (S8 LESSON) |
| 5 | folding the extras into `label` needs no painter and no oracle change | `probes/oracle_extras.py` on proto, the UNCHANGED oracle | `E2 … faults 0 []`, `E12 items 12 label_pt 8.92 faults 0 [] … widest label 295 own-rows 4` — SURVIVED for the oracle; the PAINTERS' drawing of it is UNVERIFIED (no render) |
| 6 | D6's literal tone keeps the inside ink AA | `probes/tone.py` | REFUTED: `lodestar:bright … A … 2.83`, `polaris:daylight … A … 2.93`, `export:print … A … 2.99` → replaced by the "away" rule (b.7): min `6.56` |
| 7 | the neutral ink reaches AA on the slide's ground | inline probe over `test_onepager_bar_ink._all_views()` | `--text-muted`/`--muted` on the panel ground `5.0..12.85`; `_MUTED` on white `5.83` — SURVIVED against the PANEL ground only: on a lane band without the label's halo UNVERIFIED |
| 8 | `format_days` is ASCII and `format_signed_days` U+2212 with `+0.00 d` | inline | `['12.00 d', '-3.50 d', '0.00 d']`, `['−3.00 d', '+0.00 d', '+0.00 d']`, `0x2212` — SURVIVED (hence `format_value_days`) |
| 9 | the Timeline layout has ONE caller | `grep -rn "build_layout(" src --include=*.py` | `web/onepager.py:247`, `:256` only — SURVIVED; proto's patch matched exactly 2 |
| 10 | the page's "not drawn yet" line is `_SLACK_WHERE` and nothing pins it | greps in (a) row 16 | SURVIVED |
| 11 | positional `CompareRow(...)` constructions survive a trailing defaulted field | proto: `test_record_2_2.py`, `test_onepager_window.py`, `test_onepager_date_runs.py` and `probes/sched_same.py` ran on it | SURVIVED there; a Compare slide WITH RISKS (the synthetic risk row in `scene`) was not run on the proto — UNVERIFIED |
| 12 | Polaris² never holds a schedule document, so painters 2-3 never see the new fields in use | not checked by me (CONTRACT G34's scope sentence; map §2: UNVERIFIED) | UNVERIFIED — D2p paints them anyway (D6: "five painters") from a hand-built layout JSON |
| 13 | the legend can hold a long target name | REVISED [D2T-04, D2B-05]: `p_longname.py` / `longname.py` / `p_longname_r.py` on proto | REFUTED past ~255 characters: `name 255 … legend_pt 5.0 … faults []`, `name 400 … legend_pt 3.94…`, 1000 characters → `right 1178.5` and `off_slide` at `legend_pt 2.0` → b.5's LONG-NAME rule (L3); D2a tests 200, 255 and 1000 characters with the oracle as judge |
| 14 | a change of slack alone moves no status [D2B-02] | `slack_alone.py` on t (pair `_chain(3)` vs `_chain(3, target_day=9)`, target 4) | the planner's test text was FALSE for the target row: `row 1 unchanged … slack 1.00 -> 2.00` … `row 4 slipped finish 2026-03-06 -> 2026-03-09` → the test asserts only rows whose dates are equal, and is made red by a scratch mutant where `_status` reads slack |
| 15 | the progress legend and the shading agree [D2T-01] | `p_timeline.py` on proto | REFUTED as planned (`progress None progress_x None` with `'progress'` in the legend) → one computation (b.2) |
| 16 | `Placed.progress` stays in `(0, 100]` [D2T-03] | `p_timeline.py` P14, `p_restore.py` | REFUTED as planned (`P14 progress 150.0`) → clamped (b.2) |
| 17 | the tone is visible against its bar [D2T-02] | `p_sep.py`, `r_feasible.py` on t | REFUTED (`below 1.5:1 49`, a 3:1 tone feasible for `35` of 80) → the MARK (b.3) |
| 18 | a span's DOM box shows whether it is clipped [D2B-01] | `clipbox.py` (Chromium) | REFUTED (`span getBBox [10, 100]` = unclipped) → attribute + pixel checks (d) |

## (f) THE BYTE PINS (proved on the prototype — rows 2, 3, 4 of (e))
TRIPWIRES (each sub-stage runs those its brief names; the lead runs the whole regression set at carry-in):
`tests/reports/test_record_2_2.py` (an Excel list's record and its six exports — MUST HOLD, never moves);
`tests/reports/test_onepager_date_runs.py` (3 move by name: strip / allow `ADDED_2_5`); `tests/reports/test_onepager_window.py`
(`_ADDED_ITEM_FIELDS` gains `op.ADDED_2_5_ITEMS`: 2 tests); NEW `tests/reports/test_onepager_progress_layout.py::
test_a_schedule_with_nothing_new_to_draw_is_drawn_as_254ea1f9_drew_it` pinning the Z1/Z2/Z3 digests above (oracle: the pristine copy,
by `probes/sched_same.py` — independent of the new code). What MOVES on purpose: a schedule slide with a percent > 0, a selected
field with a value, or a target with "show" on — its layout, pptx and pdf (never its xlsx: map §5, carried).
LAW 1 and the record: the slide carries only the selected fields' labels and values, the slack values, and the target's name only
while it is a selected row of CURRENT (G49) — every one of which the record ALREADY carries (`rec["extras"]`, `values` cells, the
`slack` object's `name`: data map §6) — so "whatever the slide carries the exports carry" holds and a restore rebuilds the same
slide (D2a tests it). A deck opened by someone else SHOWS those values on its face: that is the export's purpose and the
operator's selection; nothing unselected, left out or unflagged is on it (no item exists for it).

## (g) UNVERIFIED (carried into the briefs)
The five painters' rendering of any new mark (no render, no browser run by me); `onepager.js`/`onepager_compare.js` source (map
§2 carried); Polaris² ever showing a schedule (row 12); the neutral ink on a lane band without the halo (row 7); MS Project's own
progress geometry (b.2; the shading is approximate across non-working days [D2T-06]); the whole regression set on the prototype
(only four files run); the released 2.2.x/2.4.0 archives reading a 2.5 deck that carries freeforms named `Done: …` / `Done mark: …`
(stage E); `_sweep`'s background model for a text over the tone (map §4); [revision] the legibility of a date or name crossing the
done MARK (same ink) — D2p renders and looks; whether one screenshot pixel pair per view is stable under anti-aliasing (D2p
measures); MS Project's 255-character name limit (D2B-05 marks it UNVERIFIED; the long-name rule does not rest on it); the Compare
window case of D2T-01 (only the Timeline was executed — the one computation covers both by construction, D2b tests both); a deck
exported with no record beside it (D2T "not reached").

## (h) Questions (REVISED — the full wording, with evidence, is in `$B/plan9/REVISION-D2.md`)
FOR THE LEAD (each with my default — the briefs build the default):
- Q1 extras folded into `label` (no field) — default YES (b.1, row 5).
- Q2 the tone rule "35 % AWAY from the bar's inside ink", integer half-up [D2B-04], replacing D6's "toward the theme's ink" — default
  YES (row 6).
- Q3 two "complete" entries on a schedule slide (`done` shows below 100 %) — default: LEAVE `done` as it is (pre-existing; G8).
- Q4 Compare extras: CURRENT's values only, none on a REMOVED row — default YES.
- Q5 two day lengths: `DS v` with no "was", and the day sentence goes into the layout's notes (the page), not onto the slide face
  [D2T-05] — default YES; the target row ignores the change switch — default YES.
- Q6 the slack legend's words `DS: driving slack to <name> (working days)` — default as written.
- Q7 nothing yields to the longer labels (rows are left off by name past the floors) — default YES.
- Q8 G49's "drawn" = a SELECTED row (`SlackInfo.target_name`), not "placed on this slide" — default YES.
- L2 (NEW) [D2T-02] the done MARK (b.3) — default YES; the alternative is shading only, with the legend saying "Shaded" over a tone
  that is 1.07–1.45:1 from its bar in the dark views.
- L3 (NEW) [D2T-04, D2B-05] a target name too long for one legend row at 5.0 pt reads "Unique ID N" in the legend — default YES
  (it deviates from G49's "by its name while drawn" only for such names; the alternative is a legend that shrinks to 2 pt and leaves
  the slide).
- L4 (NEW) [D2T-03] `Placed.progress` is the CLAMPED percent — default YES.
- L5 (NEW) [D2T-03] the restore accepts a percent cell of "150" (`session_payload._values_of`: no range check): out of D2's files —
  default: a separate item for the lead after D2 (the slide clamps; an extra field "% Complete" would still show the record's "150%").
FOR THE OPERATOR (plain words): see REVISION-D2.md, "WHAT THE OPERATOR MUST ANSWER" (O1 how the finished part of a bar looks, now
with the thin edge line; O2 extra fields and crowding). The briefs build the recommended answer of each.

## HOW TO RUN IT (the lead's sequence)
Paths: `M=/home/user/Schedule-Manipulation-Analysis-Tool-Experiment`, `B=/tmp/claude-0/s/422178489013/scratchpad/build`. Every
worktree is made by the LEAD at the head the lead names (`H` = the main tree's head after the previous group's carry-in):
`git -C $M worktree add --detach $B/wt/<id> <H>`. A builder edits only its worktree; the lead carries in by applying
`git -C $B/wt/<id> diff <H> -- <the brief's OWNED files>` to the main tree and committing (the lead alone commits). Each carry-in:
the lead re-runs the named files on the main tree BEFORE applying (RED, or a missing-name error) and AFTER (GREEN), one pytest at a
time: `python -u -m pytest <files> -q -p no:cacheprovider`; then rebuilds the archive (`python tools/lodestar/build_lodestar.py`,
then `--check`) when an archive member changed.
REGRESSION SET, once per group after its carry-in (and the rebuild): `python -u -m pytest tests/reports tests/lodestar
tests/web/test_monolith_split_contract.py -k "not pdfdetach" -q -p no:cacheprovider` (environment-only reds: the two `pdfdetach`
tests are deselected; `tests/web/test_onepager_caption_browser.py::…[3]`/`[40]` are not in this set).

G1 — D2a, ALONE, after builder F is carried in (F edits `reports/onepager.py::size_notes`, which D2a owns).
- worktree `$B/wt/D2a` at H(F); brief `$B/plan9/briefs/D2a.md`.
- carry in: `reports/onepager.py`, `reports/onepager_compare.py`, `reports/schedule_slack.py`, `web/onepager.py`,
  `tests/reports/test_onepager_date_runs.py`, `tests/reports/test_onepager_window.py`, NEW `tests/reports/test_onepager_progress_layout.py`.
- red→green: `tests/reports/test_onepager_progress_layout.py` (red: missing names); the moved pins `tests/reports/
  test_onepager_date_runs.py`, `tests/reports/test_onepager_window.py` (the planner's `3 failed …` / `2 failed …` before the strip,
  green after); the tripwire `tests/reports/test_record_2_2.py` (green both sides — red = STOP).
- regression set; archive rebuilt.
- WAITS FOR THE LEAD'S MODEL (cannot merge before it is re-checked): `progress_x` and its clamp (NUMBERS), `format_value_days`
  (NUMBERS), `slack_run` (NUMBERS, LAW 1), `extras_text` (LAW 1), `slack_legend` and the long-name rule (LAW 1), the layout notes'
  day sentence (NUMBERS: it names both day lengths).
G2 — D2b, D2t, D2c in parallel (no shared file), after G1.
- `$B/wt/D2b` — `$B/plan9/briefs/D2b.md` — carry in `tests/reports/page_space_oracle.py`, `page_space_painters.py`,
  `page_space_population.py`, `test_onepager_page_space.py`, NEW `test_onepager_progress_oracle.py`; red→green
  `tests/reports/test_onepager_progress_oracle.py`, `tests/reports/test_onepager_page_space.py`.
  WAITS: the `progress_x` rule (NUMBERS), the `slack_text` rule (NUMBERS), the LAW-1 sentinel test (LAW 1).
- `$B/wt/D2t` — `$B/plan9/briefs/D2t.md` — carry in `web/static/lodestar_tokens.css`, `web/static/sf-themes.css`,
  `tests/web/test_onepager_bar_ink.py`; red→green `tests/web/test_onepager_bar_ink.py`. WAITS: every tone value (NUMBERS).
- `$B/wt/D2c` — `$B/plan9/briefs/D2c.md` — carry in `reports/pptx.py`, `reports/pdf.py`, `tests/reports/test_onepager_painters.py`,
  NEW `tests/reports/test_onepager_progress_exports.py`; red→green `tests/reports/test_onepager_progress_exports.py`,
  `tests/reports/test_onepager_painters.py`, tripwire `tests/reports/test_record_2_2.py`. WAITS: `LANE_TONE` (NUMBERS), the
  slack run and the extras in the exports (LAW 1), no slack in alt text (LAW 1).
- carry in D2b, D2t, D2c one after another (each re-run red→green), then ONE regression set; archive rebuilt.
G3 — D2p, ALONE, after G2.
- `$B/wt/D2p` — `$B/plan9/briefs/D2p.md` — carry in `web/static/lodestar_slide.js`, `onepager.js`, `onepager_compare.js`,
  `lodestar_studio.css`, `app.css`, `tests/lodestar/test_lodestar_page_space_browser.py`, `tests/web/test_onepager_page_space_browser.py`,
  `tests/lodestar/test_lodestar_studio_browser.py`, NEW `tests/lodestar/test_lodestar_progress_browser.py`; red→green (ONE browser
  file at a time) `tests/lodestar/test_lodestar_progress_browser.py`, `tests/web/test_onepager_page_space_browser.py`; `node --check`
  on each `.js`. WAITS: the slack run's text by `textContent` and the sentinel sinks (LAW 1); the renders the lead looks at itself.
- regression set (its browser files are in `tests/lodestar`); archive rebuilt.
G4 — D2e, ALONE, after G3.
- `$B/wt/D2e` — `$B/plan9/briefs/D2e.md` — carry in `web/lodestar_studio.py`, `tests/reports/test_onepager_painters_render.py`,
  NEW `tests/lodestar/test_lodestar_progress_page.py`, `lodestar/LODESTAR.pyz`; red→green `tests/lodestar/test_lodestar_progress_page.py`,
  `tests/reports/test_onepager_painters_render.py`, then `tests/lodestar/test_lodestar_pyz.py` and
  `LODESTAR_PYTHON310=/root/.local/share/uv/python/cpython-3.10-linux-x86_64-gnu/bin/python3.10 python -m pytest
  tests/lodestar/test_lodestar_py310.py`. WAITS: the new `_SLACK_WHERE` sentence and the no-name-in-print test (LAW 1).
- regression set; the full gate (CLAUDE.md "Commands") before the PR is moved on.
