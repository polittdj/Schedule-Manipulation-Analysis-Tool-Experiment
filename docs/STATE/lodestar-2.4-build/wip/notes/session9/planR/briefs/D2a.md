# Brief D2a (PLAN-R) — THE LAYOUT AND THE RECORD: the finished part as the FRACTION of the file's instants (plan10's value, A175's form), extras, the slack run (group G1, beside P0 and D2t)

Supersedes `$B/plan9/briefs/D2a.md`, `$B/plan9/briefs/D2a-r2.md` and plan10's D2a1 / D2a2 / W / S / P1a (their D2 parts). Stand-alone:
everything you need is here or named here. Your id: `D2a`. Group G1, beside `P0` (tests only, three NEW files) and `D2t` (two CSS
sheets and one test): no file is shared. Your worktree `$B/wt/D2a` is made by the LEAD at the head the lead names (HEAD of the
branch, `1425f526` or later; its src/tests equal `1807d003`'s); absent, or not at that head: STOP and say so.
READ FIRST, whole: `$B/planR/briefs/_COMMON-R.txt` (part of this brief — its rules bind you), `$B/COMMON-S8.md`,
`docs/STATE/lodestar-2.4-build/STAGE-RULES.md`, `$B/planR/PLAN-R.md` section 1.1, section 4 (L-1 … L-6) and section 8 (R-attack's findings as ruled), `$B/planR/JUDGE-D.md`
(WHY the fraction, and the rows 1-12 you build to). Then `$B/plan9/REVISION-D2a-L6.md` §2.4 and §5 ONLY as the history of the record's
form (its `[L6A-nn]` marks are cited below; its Stop DATE is REPLACED by the fraction). CONTRACT by heading: "### D6", rulings 22-28,
and the bullets G8, G10, G26, G27, G28, G29, G34, G35, G38, G43, G44, G49. `$B/plan9/D2-PLAN.md` sections (b.4)-(b.6) for the extras
and the slack run (KEPT), and `$B/plan9/briefs/D2a.md`'s "Red first" list for the wording of the extras/slack tests (KEPT).
Every probe under `$B/scratch/D2-plan/` or `$B/scratch/D2-revise/` is GONE; the live ones: `$B/scratch/R-merge/probes/`
(`frac4136.py`, `wit.py`), `$B/scratch/L6-plan/probes/` (`sched_zero.py`, `bar_end.py`, `restore_range.py`, `hand_stop.py`),
`$B/scratch/L6-fold/probes/`, `$B/scratch/R-judgeD/probes/judge_d.py`, `$B/scratch/R-attack/probes/` (`census.py`,
`corner_geo.py` + `shade.py`), `$B/scratch/R-fold/probes/` (`ra01.py`, `ra01b.py`, `ra04.py`, `ra05.py`, `ra07.py`; each takes the
tree as `$PWD` or argv[1]) (read them; copy what you need into your scratch). The `[RA-nn]` marks below are R-attack's findings as
R-fold ruled them: PLAN-R section 8 (the table) and `$B/notes/R-fold.md` (the printed lines).

## You OWN (edit only these; anything else you must touch: STOP and say so)
src: `src/schedule_forensics/reports/onepager.py`, `src/schedule_forensics/reports/onepager_compare.py`,
`src/schedule_forensics/reports/schedule_slack.py` (`format_value_days` only), `src/schedule_forensics/reports/session_payload.py`,
`src/schedule_forensics/web/onepager.py` (`_onepager_layout`'s two `build_layout(` calls only), `src/schedule_forensics/web/
lodestar_schedule.py`, `src/schedule_forensics/web/onepager_actions.py` (`_from_shapes`' two schedule sentences ONLY).
tests: `tests/reports/test_onepager_date_runs.py`, `tests/reports/test_onepager_window.py`, `tests/reports/test_onepager_schedule_model.py`
(one pin), `tests/reports/test_session_payload_schedule.py` (one pin, two docstrings), `tests/reports/test_deck_fallback_schedule.py`
(THREE of its `SAID_*` constants — `SAID_TIMELINE`, `SAID_COMPARE`, `SAID_MIXED` — and one new test; `SAID_MIXED_THE_OTHER_WAY` does
NOT move [RA-09]), NEW `tests/reports/test_onepager_progress_layout.py`, NEW
`tests/reports/test_session_payload_done_part.py`.
NOT owned (read only): `reports/schedule_read.py` (you IMPORT its private `_parse_datetime`, as `onepager_risks.py` imports
`_lane_key`); `reports/pptx.py`, `reports/pdf.py` (D2c's in G2; their docstrings stay); every painter, CSS, the oracle
(`tests/reports/page_space_*`), the studio; of `web/onepager_actions.py` everything but `_from_shapes`' sentences
(`RESTORE_COLUMNS = 13` already holds a 12-cell row; `_facts`, `listed()`, the alt text do NOT change).

## IN — anchors by name (find each in YOUR worktree before any edit; QC-3)
`reports/onepager.py`: `OnePagerItem` (+ `_repr_since_2_4`, `_ITEM_FIELDS_2_4`, `milestone`), `ADDED_2_4`, `ADDED_2_4_ITEMS`,
`ADDED_2_4_SLIDE`, `Placed`, `build_layout` (its inner `x_of`, `scene` — "the legend first" block and the `head` list —, `pack` —
`xe = max(xe, xs + 3)` and the window cut `xs, xe = max(xs, x0), min(xe, x1)` with the 3-pt relocation —, `draw`), `item_done`,
`drawn_dates`, `when_drawn`, `overlaps`, `plot_window`, `item_label`, `slide_label`, `legend_zone`, `LEGEND_SIZES`, `LEGEND_X0`,
`label_width`, `settle_capacity`, `size_notes`, `SlackInfo`, `layout_json`. `reports/onepager_compare.py`: `CompareRow`,
`PlacedCompare`, `compare_onepager_docs` (`from_current`, `from_prior`, the matched row built POSITIONALLY to `cur.extras`, a risk's
synthetic row), `compare_json`, `build_compare_layout` (`x_of`, `scene`, `pack`, `draw`), `slack_day_note`, `_status`,
`_summary_box`. `reports/schedule_slack.py`: `format_days`, `MINUS`. `web/onepager.py::_onepager_layout` (two `build_layout(`
lines). `web/lodestar_schedule.py`: `document` (the `OnePagerItem(` it builds), `_stored_dates`, `schedule_sentences` (READ its
docstring: notes are written only from the record — G35; you add NO note). `reports/schedule_read.py`: `SchedTask` (`summary`,
`milestone`, `percent`, `start`, `finish` — datetimes), `value`, `_parse_datetime`, `_read_task`. `reports/session_payload.py`:
`VALUES_WIDTH`, `VALUES_HEADERS`, `_values_row`, `_percent_text`, `_days_text`, `_values_of`, `schedule_from_record`, `_iso`,
`_INT`, `PayloadError`, `MAX_EXTRAS`. `web/onepager_actions.py::_from_shapes`.
WITNESSES to re-run once in your notes, each against the line PLAN-R or REVISION-D2a-L6 printed on this tree's src:
`cd $B/wt/D2a && PYTHONPATH=$PWD/src:$PWD/tests python -u $B/scratch/R-merge/probes/wit.py` → `Large_Test_File.mspdi.xml.gz 4593 1.0
False False 2025-02-07 08:00:00 2025-07-01 17:00:00 2025-02-07 17:00:00 0.002597` and `… 6997 51.0 … 0.737582`;
`frac4136.py` → `UID 4136 Large_Test_File_Leveled.mspdi.xml.gz 83.0 … round6 0.276462` and `non-summary with Stop 108`, `summaries
in progress 162`; `$B/scratch/L6-plan/probes/sched_zero.py` → `Z1 timeline zero% layout f6ea4889558fa403 pptx 78b4ba81b05128d6 pdf
f6631152bf977a24` (Z2, Z3 below); `bar_end.py` → `x1 == b and x0 == a (bitwise) 6446`; `restore_range.py` → `percent '150':
restored, … 150.0`. [RA-01] `$B/scratch/R-fold/probes/ra01.py <worktree>` (reads two COMMITTED fixtures, no Java) →
`Hard_File_updated4_24h.mspdi.xml.gz 267 99.0 2026-10-27 13:00:00 2026-10-29 11:12:00 Stop 2026-10-27 13:00:00 0.0`, `… 302 99.0 …
1.0`, `… 385 99.0 … 1.0`, `… 389 67.0 … 0.75`, `Large_Test_File2.mspdi.xml.gz 6997 52.0 … 0.091498`, `… 4593 1.0 … 0.002286`, `… 4136
79.0 … 0.164845`; `ra01b.py <worktree>` → built as `_ssi()` builds a document (`FieldMapping(lane="std:WBS", include="std:Active")`)
the 24 h file has `items 141` (267/302/385/389 all items) and Large Test File 2 `items 2124` (6997, 4593 items).

## What you build
1. `ADDED_2_5_ITEMS = ("progress", "progress_x", "slack", "done_part")`, `ADDED_2_5 = ADDED_2_5_ITEMS`, beside `ADDED_2_4`, with a
   comment saying what they are and that a digest equal to 2.4.0 strips them beside `ADDED_2_4`. `Placed` and `PlacedCompare` gain,
   LAST, documented: `progress: float | None = None`, `progress_x: float | None = None`, `slack: str = ""`, `done_part: float | None =
   None` (the SHADE PART item 3 used for this bar — Compare: CURRENT's bar — whether or not a window hides it; `None` on a milestone,
   a risk, a ghost, a row with no current bar; painters ignore it; the oracle D2b recomputes `progress_x` from it).
2. THE FRACTION ON THE ITEM AND THE ROW — NUMBERS — the lead's model checks this.
   - `OnePagerItem` gains, LAST: `done_part: float | None = None` (docstring: the share of the task's own Start→Finish span, in
     wall-clock time, that the file's stored Stop says is done — MS Project's Gantt progress bar ends at Stop (CONTRACT ruling 24,
     the operator's "At the Stop date"); set only for a non-summary, non-milestone task with `0 < percent < 100` and a Stop; `None`
     for every Excel list's item). `_ITEM_FIELDS_2_4` unchanged (the repr prints it only when set).
   - `web/lodestar_schedule.py`, beside `_stored_dates`, exactly (typed, documented, no `assert`):
     ```
     def _done_part(task: SchedTask) -> float | None:
         if task.summary or task.milestone or task.percent is None or not 0 < task.percent < 100:
             return None                      # a summary draws no progress (every Gantt Chart view of the files); 100 % is the layout's
         stop = _parse_datetime(value(task, "std:Stop") or None)
         start, finish = task.start, task.finish
         if stop is None or start is None or finish is None or finish <= start:
             return None                      # LAW 2: no Stop stored -> no span, never a guess
         part = round((stop - start) / (finish - start), 6)
         return None if part <= 0 else min(part, 1.0)
     ```
     `document()` passes `done_part=_done_part(task)`. NO percent × length anywhere; NO Actual Start / Actual Duration walk (the
     operator chose the Stop date: plan10's `PROGRESS_END`, `walk_through` and sub-stage W are NOT built).
   - `CompareRow` gains, LAST: `current_percent: float | None = None`, `current_done_part: float | None = None` — the CURRENT item's
     `percent` / `done_part`, set in `from_current` AND in the matched row BY KEYWORD after the positional `cur.extras` ([L6A-F1]: no
     test at HEAD sees the matched row's keywords — your Compare tests pin a MATCHED row). Nothing else of `CompareRow` changes; its
     status is never judged on slack or the done part. `compare_json` needs no conversion for a float — your test still dumps a matched
     row.
3. ONE COMPUTATION — the decision in DAYS, the x only in `draw()` — NUMBERS — the lead's model checks this. (WHY: `x0` is the
   gutter's, chosen by the frame solver AFTER `scene()` — REVISION-D2a-L6 A7: 7 distinct `x0` over the population; so `scene()`
   cannot know an x.) In `reports/onepager.py`, exactly (typed, documented, no `assert`):
   ```
   def shade_part(milestone: bool, percent: float | None, done_part: float | None) -> float | None:
       if milestone or percent is None or percent <= 0:
           return None
       if percent >= 100:
           return 1.0                       # complete: the whole bar, from the PERCENT (L-1: summaries included)
       return done_part                     # None: the file stores no Stop, or a summary -> nothing (LAW 2)

   def shade_shows(start: dt.date, finish: dt.date, part: float | None, window: Window | None) -> bool:
       if part is None:
           return False
       if window is None:
           return True                      # part > 0, so a + part*(b - a) > a = the drawn left end
       if not overlaps(start, finish, window):
           return False
       if part >= 1.0 or start >= window[0]:
           return True                      # the bar's left end is not cut
       return part * (finish - start).days > (window[0] - start).days   # the done point lies past the window's first day

   def progress_x(part: float, a: float, b: float, drawn: tuple[float, float]) -> float:
       if part >= 1.0:
           return drawn[1]                  # EXACTLY the bar's drawn right end (never re-derived: a + 1.0*(b - a) need not equal b)
       return min(max(a + part * (b - a), drawn[0]), drawn[1])
   ```
   `a` and `b` are the UNCUT bar as `pack` makes it: `a = x_of(start, x0)`, `b = max(x_of(finish, x0), a + 3)`; `drawn` = the placed
   `(p.x0, p.x1)` after the window cut and the 3-pt relocation. Timeline: `scene()` adds the legend entry from `any(shade_shows(*
   drawn_dates(it), shade_part(it.milestone, it.percent, it.done_part), window) for it in shown)` (kept items; `seq`'s synthetic
   risks carry `percent None`); `draw()` calls the SAME two functions on the SAME item and window, and `progress_x(...)` only when
   `shade_shows` is true. Compare: ONE helper `current_shade(r, window) -> float | None` = `shade_part(bool(r.current_milestone),
   r.current_percent, r.current_done_part)` when the row has a current start and finish, else `None`, and `shade_shows` on the
   current dates — used by `scene()` over `seq` and by `draw()` with `drawn = pk.cur`. `Placed.progress = min(100.0, percent)`
   (CLAMPED, L4) iff `progress_x is not None`, else `None`; `Placed.done_part` as item 1 says.
   THE ONE CORNER (L-2) [RA-07]: a bar floored to 3 pt and cut at the window's LEFT edge — there the day test and the points can
   disagree, and ONLY ONE WAY: the days say HIDDEN while `a + part·3 > x0` would draw a sliver (when the days say shown the points
   agree — the floor only widens `b − a`; so the clamp to `drawn[0]` never bites on a shown bar). The day test decides: no
   `progress_x`, no `progress` entry from it. It NEVER occurs on the SSI pair (R-attack `corner_geo.py`: 0 floored-and-cut of 29,376
   windowed bars at `x0` 112 / 214, re-run by R-fold: `{'bars': 29376}`), so the test is HAND-BUILT — R-fold `probes/ra07.py`: a bar
   on two calendar days (finish date = start date + 1) starting the day before the window's first day, window 365 days, part 0.9 →
   `x0 112.0 window 365d dur 1d part 0.9: days say False, points say True (raw 112.427 vs x0 112.000, floored True)` (also at `x0`
   214, and at 730 days with part 0.6). Assert in the test that the bar IS floored and cut (its `x_of(finish) − x_of(start) < 3`,
   start < window[0]), then that nothing is drawn. Write the SSI count (expected 0) in your notes (NUMBERS).
   A bar whose shading ends at `drawn[1]` while `percent < 100` (`part == 1.0`, or a window cut its right end) draws NO done mark
   (`progress_x < x1` fails) and NO check — the 24 h file's UIDs 302 and 385 (99 %, Stop == Finish instant) are such bars: build a
   hand case of the same shape AND test the committed file itself [RA-01] (Red first, `test_the_committed_24h_file_and_…`).
4. `extras_text(extras, fields)` as `$B/plan9/D2-PLAN.md` (b.4) — LAW 1 — the lead's model checks this. `build_layout(…,
   extra_fields=())` (new keyword, last); `_onepager_layout` passes `doc.extra_fields` in BOTH its calls. Appended AFTER the whole
   label in `pack` (the 2.2 label of a milestone / a bar with no date place, and the `runs=True` name a bar takes with its dates), so
   `place_label` / `place_runs` measure it. Compare: `extras_text(r.current_extras, doc.extra_fields)` for a row with a current side
   (`r.current_finish is not None`), `""` otherwise; never on a risk. Nothing yields (ruling 25); `settle_capacity` unchanged.
5. `schedule_slack.format_value_days(v)` = `format_days(v).replace("-", MINUS)` — NUMBERS. `format_days` NOT changed (its ASCII pin
   stands).
6. `slack_run(r, doc)` exactly as `$B/plan9/D2-PLAN.md` (b.6) — NUMBERS and LAW 1. In `build_compare_layout.pack`: `run = "
   ".join(x for x in (delta, "" if risk else slack_run(r, doc)) if x)`; `extra_w = text_w(f" {run}", label_pt, MONO_CHAR_W) if run
   else 0.0` (the risk fold rule kept); `PlacedCompare.slack = slack_run(r, doc)` (risk `""`); `delta` stays the delta alone.
7. Legend entries, in BOTH `scene()`s, after `done`: `("progress", PROGRESS_LEGEND, -1)` with `PROGRESS_LEGEND = "Shaded: work done
   through the Stop date"` exactly when item 3's `shade_shows` holds for some KEPT item/row (the words are the OPERATOR's — PLAN-R
   question 1 — so ONE constant, and no test may hard-code the words twice: tests read `op.PROGRESS_LEGEND`); Compare also
   `("slack", slack_legend(doc, x_right), -1)` when any kept row's `slack_run` is non-empty. `slack_legend`: `f"DS: driving slack to
   {name} (working days)"`, `name = current.target_name` while it is NON-EMPTY [RA-04] (plan9 b.5's clause: `SlackInfo.target_name`
   is `""` for a target that is set but not a drawn row — G49) AND `22 + label_width(entry, 1.0) * LEGEND_SIZES[-1] <= x_right -
   LEGEND_X0`, else `f"Unique ID {current.target}"` (L3); no target → `""` and no entry; NO `assert`. LAW 1. (R-fold `probes/ra04.py`:
   the rule without the clause prints `'DS: driving slack to  (working days)'`; with it `'DS: driving slack to Unique ID 4 (working
   days)'`.)
8. THE RECORD CARRIES THE FRACTION; THE RESTORE CHECKS EVERY CELL IT READS — LAW 1 and NUMBERS. `session_payload.py`:
   `VALUES_WIDTH = 12`; `VALUES_HEADERS` gains `"Done part"` LAST; every "eleven" in its comments/docstrings says "eleven, and a
   twelfth — the done part — only on a row that carries one"; the module docstring's list of a row's values names it.
   `_values_row`: `*([] if item.done_part is None else [repr(item.done_part)])` LAST — a row with no done part is written ELEVEN
   cells, byte for byte as HEAD wrote it ([L6A-01]: a blank 12th cell on every row moved the Z1/Z2/Z3 pptx/pdf digests — `w12` printed
   `Z1 … pptx 97c5794c3ec956c7 pdf d72a28b34a87f8b4` — and the operator's test build refuses such exports "… wider than eleven
   cells"). `_values_of`: unpack `row_text, uid, percent_text, shape, days_text, *shown, part_text` — TRAP: bumping the width alone
   puts the 12th cell into `shown`, and `any(shown[len(extras):])` then refuses every in-progress row as a value with no field.
   Refuse, by name, worded as the others (`said = f"the values of row {row} of {where}"`), in this order:
   `f"{said} carry a percent complete outside 0 to 100"` (after the isfinite check; L5);
   `f"{said} carry a percent complete no export writes"` (`_percent_text(percent) != percent_text`; [L6A-08]);
   `f"{said} carry a done part that is not a number between 0 and 1"` (set, and not a finite float with `0 < v <= 1`);
   `f"{said} carry a done part no export writes"` (set, and `repr(round(v, 6)) != part_text`: `"0.50"`, `".5"`, `"0.1234567"`);
   THE PARSER [RA-05]: `v = float(part_text)` inside `try` / `except ValueError` → `math.nan` — NOT the percent's `_NUMBER` regex
   (under `_NUMBER` `".5"`, `"1E-06"` and `" 0.5"` are refused as "not a number", not as "no export writes" — R-fold
   `probes/ra05.py`: `'.5' _NUMBER: not a number between 0 and 1 | float: no export writes`). `float` accepts `"nan"`, `"inf"`,
   `"1_0"`: the finite / range test refuses them;
   `f"{said} carry a done part, but no percent complete between 0 and 100"` (set, and not `0 < percent < 100`);
   `f"{said} carry a done part on a milestone"` (set, and `shape == "milestone"`).
   NO check of the part against the row's dates. `schedule_from_record`: the tuple gains `done_part`; `replace(it, percent=…, shape=…,
   extras=…, slack_days=…, done_part=…)`. An eleven-cell row (the test build's, or this build's with no done part) pads to twelve: no
   done part, no span, no refusal. A wider row: "… wider than twelve cells".
   LAW 1 (A175's D-3, the lead's L-4) — the lead's model checks this: the record carries the done part of EVERY in-progress non-summary
   task of each document's list — drawn or not: the PRIOR side's (no Compare slide shades it) — the very rows whose percent and shape
   it carries today (G26); nothing of a task outside the list. A fraction of the task's span carries its finished point to about a
   day given the row's dates; it is a stored field the analyst did not select. Write it so; never "a value the slide already shows".
9. TWO DAY LENGTHS, SAID: in `build_compare_layout`, when any kept row carries a non-empty `slack` and `slack_day_note(doc)` is
   non-empty, append that sentence to the layout's `notes`. NUMBERS.
9a. THE DECK THAT LOST ITS RECORD NAMES WHAT IT LOST (CONTRACT G27; A175's D-1 (a), the lead's L-5). The alt text does NOT gain the
   done part. In `web/onepager_actions.py::_from_shapes`, the two sentences for a schedule slot (`marked`) — default words, the lead's
   to change: Timeline `"… Any extra fields and each task's finished part (where its shading ends) were in the record this deck has
   lost, with the schedule's swimlane field, include flag and left-out tasks."`; Compare `"… Any extra fields, each task's finished
   part (where its shading ends) and the driving slack were in the record this deck has lost, with {whose} swimlane field, include
   flag and left-out tasks."` — the finished-part clause ONLY when CURRENT is a schedule (`"current" in marked`) [RA-09]: a Compare
   slide shades CURRENT's bars only, so a pair whose PRIOR alone is a schedule lost no drawn shading (its done parts were in the
   record — LAW 1 D-3 — but never on the slide); that sentence stays HEAD's word for word. An Excel list's sentence (no `marked`)
   does NOT change (ADR-0544/0545 pins). EXPECTED red, by name (R-fold's prototype of exactly this edit, `$B/scratch/R-fold/proto`:
   `3 failed, 22 passed`; pristine `25 passed`): `test_deck_fallback_schedule.py::test_a_deck_that_lost_its_record_keeps_shape_and_
   percent_and_says_what_it_lost[timeline]`, `[compare]`, `::test_a_mixed_pairs_deck_rebuilds_its_schedule_by_position_and_its_list_
   as_before[current]` — `SAID_TIMELINE`, `SAID_COMPARE`, `SAID_MIXED` move with the words. `…as_before[prior]`
   (`SAID_MIXED_THE_OTHER_WAY`) MUST stay green unedited.
10. NO NEW NOTE ON THE DOCUMENT (PLAN-R L-6): plan10's "N in-progress tasks carry no Stop date" sentence is NOT built — a schedule
   document's notes are written only from the record (`schedule_sentences`, G35), and the record cannot tell a task with no Stop from
   an in-progress summary.
11. THE PINS MOVE BY NAME, each SEEN red on your change before its edit, green after:
    `test_onepager_date_runs.py::test_added_2_4_is_exactly_what_both_placed_items_gained_after_their_last_field` (the two
    `added_fields(...) == set(op.ADDED_2_4_ITEMS)` allow `| set(op.ADDED_2_5_ITEMS)`), `::test_the_layout_json_carries_the_new_keys_
    on_every_item` (the length adds `len(op.ADDED_2_5_ITEMS)`), `::test_switch_off_is_the_pinned_2_2_population` (strip only: both
    `drop = …ADDED_2_4…` sets add `ADDED_2_5`, the worker's by `getattr(op, "ADDED_2_5", ())`); `test_onepager_window.py::
    test_without_a_window_the_slides_are_the_pristine_slides`, `::test_with_the_dates_at_the_bar_the_slides_move_only_where_the_
    ruling_moves_them` (`_ADDED_ITEM_FIELDS` gains `*op.ADDED_2_5_ITEMS`); `test_onepager_schedule_model.py::test_an_excel_lists_
    document_and_items_are_what_they_were` (`NEW_ITEM` gains `"done_part": None`, last); `test_session_payload_schedule.py::test_a_row_
    is_padded_to_its_width_and_a_longer_one_refused` ("wider than eleven cells" → "wider than twelve cells"; its docstring's "a values
    row of twelve" → "of thirteen"; AND its `values[0].append("")` → `row.extend([""] * (sp.VALUES_WIDTH + 1 - len(row)))` — under
    item 8 that row is written ELEVEN wide, so one appended cell is a LEGAL twelve and the test would read `Restored(…)`; A175's
    executed twin: with the extend `94 passed`, without it `1 failed, 93 passed`); `test_deck_fallback_schedule.py`'s THREE `SAID_*`
    constants (item 9a; `SAID_MIXED_THE_OTHER_WAY` stays [RA-09]). Docstring only, no pin: `::test_a_values_row_is_eleven_cells_where_its_last_extra_is_blank`'s "padded to
    eleven" → "padded to twelve" (its `[10, 11]` stands — TP1 stores no Stop; do NOT rename it).
    MUST NOT MOVE: `SWITCH_OFF_POPULATION_SHA256 = "e20e78d622b7104c267a5158a81ad0d40f66dfa8b60ce5e0ecc6115910a01681"` (if it does:
    STOP); the Z1/Z2/Z3 SIX export digests (item 8's rule keeps them); `tests/reports/test_record_2_2.py` (`22 passed`). At HEAD the
    date-runs and window files read `92 passed, 1 skipped` and `15 passed` (REVISION-D2a-L6 A17 — re-run them first).

## OUT
Every painter, token, CSS, the oracle, the studio page, `schedule_read.py`, `reports/pptx.py` / `pdf.py` (D2c's; the alt text gains
NOTHING), `onepager_actions.py` but `_from_shapes`' sentences, the pages (stage P: Pa in G2), the archive (do not rebuild), the
CONTRACT (G10/G26/G27/G44 say "eleven" and "shape and percent", D6 says "Shaded: % complete": the lead amends them).
No new number but the marked derivations (items 2, 3, 5, 6).

## Red first — NEW `tests/reports/test_onepager_progress_layout.py` (RED on your worktree before your edit: missing names)
Fixtures: `test_onepager_schedule_tables`' builders (`_task`, `_mspdi`, `_doc`, `_pair`, `_chain`, `_at`, `_ssi`, `APART`, `PHASE`),
read-only; a Stop by `xml.replace("</Finish>", f"</Finish><Stop>{_at(day, time)}</Stop>", 1)` on ONE task's XML (as
`$B/scratch/L6-plan/probes/hand_stop.py`); a summary by inserting `<Summary>1</Summary>` the same way. EXPECTED x values computed IN
THE TEST from the layout's `t0`, `t1` (ISO text: parse them), `x0`, `x1` and the item's dates — `a = x0 + (start - t0).days / (t1 - t0).days * (x1 - x0)`,
`b = max(<the same for finish>, a + 3)`, `x = a + part * (b - a)` — and EXPECTED fractions from the fixture's own instants
(`(stop - start) / (finish - start)`, rounded to 6), within 1e-9 — never by calling the code under test.
- `test_added_2_5_is_the_four_new_fields_of_both_placed_items_after_2_4s` — exact tuple, order, last.
- `test_a_schedule_with_nothing_new_to_draw_is_drawn_as_the_stage_c_head_drew_it` — copy the fixture and digest code of
  `$B/scratch/L6-plan/probes/sched_zero.py` into the test; constants WITH the command that made them (`cd <an archive of HEAD> &&
  PYTHONPATH=$PWD/src:$PWD/tests python -u sched_zero.py`): `Z1 timeline zero% layout f6ea4889558fa403 pptx 78b4ba81b05128d6 pdf
  f6631152bf977a24`; `Z2 compare no-target layout 83c54d04b71ef67a pptx c6a929362ec820ae pdf 982220c41b4022b3`; `Z3 compare target-4
  show-off layout 83c54d04b71ef67a pptx 71bf5f645bb1024f pdf 97ebc79a1ec1fb34`. Red twins: a scratch copy whose `progress` entry is
  unconditional → Z1 moves (name the line); a copy that writes a blank 12th cell on every row → Z1 pptx `97c5794c3ec956c7` pdf
  `d72a28b34a87f8b4`, Z2 pptx `023f6cddd5853bee` pdf `b3f1e8d2daa0b039`, Z3 pptx `2b3177405c5455e5` pdf `4795984808f5e4b9` (layouts
  unmoved).
- `test_the_finished_part_is_the_fraction_of_the_files_instants[…]` — JUDGE-D's three hand cases, where a DATE rule fails: a 10-day
  task 3/2 08:00 – 3/13 17:00 at 90 % with Stop 3/13 13:00 → `done_part == 0.985348` and `progress_x < p.x1` (NOT the whole bar); a
  5-day task 3/2 – 3/6 at 20 % with Stop 3/2 17:00 → `0.085714` and `progress_x > p.x0` (NOT nothing); a one-day task 3/2 at 50 %
  with Stop 3/2 12:00 → `0.444444`, `progress_x == a + 0.444444 * 3` strictly inside the 3-pt bar (RECHECK row 67: not the left
  edge). Each: `Placed.done_part` equals it and `progress == percent`.
- `test_the_committed_file_s_witnesses[…]` — through `_ssi()`: PRIOR (Large Test File) UID 4593 `done_part == 0.002597` (1 %, Stop
  17:00 on its start day — the case a DATE rule draws as not started), UID 6997 `0.737582` (51 %), UID 4136 `0.275048` (80 %);
  CURRENT UID 4593 `0.002599`, 6997 `0.712773` (49 %), 4136 `0.276462` (83 %) — each equal to the test's own arithmetic on the
  reader's `std:Stop`, Start and Finish; then the item laid out ALONE (`op.build_layout([it], dt.date(2025, 2, 8), "t")`) →
  `progress_x == x` and, for 4593, `p.x0 < progress_x` (a sliver). 6997: `Placed.progress == 51.0` with `done_part 0.737582` —
  the docstring says why the legend does not say "% complete" (JUDGE-D row 6).
- `test_the_committed_24h_file_and_large_test_file_2_witnesses[…]` [RA-01] — two COMMITTED fixtures, read as `_ssi()` reads its pair
  (`sr.read_mspdi(gzip.decompress((FIXTURES / rel).read_bytes()), rel)`, then `ls.adopt(ls.document(s, sr.FieldMapping(lane=
  "std:WBS", include="std:Active"), source=Path(rel).name, digest="d"), None)`; `FIXTURES` imported from
  `test_onepager_schedule_tables`): `golden/ssi_hardfile_24h_uid155/Hard_File_updated4_24h.mspdi.xml.gz` (a 24-hour calendar) →
  UID 267 (99 %, Stop == its Start instant) `done_part is None`, and laid out ALONE: `progress_x is None`, `progress is None`, no
  `progress` legend entry — 99 % complete and NOTHING shaded, as MS Project draws a bar whose Stop is its Start (say so in the
  docstring; teeth: a scratch mutant that keeps a `0.0` part instead of `None` draws a zero-width span AND a `progress` entry — red); UIDs 302 and 385 (99 %, Stop == Finish instant) `done_part == 1.0`,
  `progress_x == p.x1` by `==`, no done mark, no check; UID 389 (67 %) `0.75`. `golden/fuse_ltf/Large_Test_File2.mspdi.xml.gz` →
  UID 6997 `0.091498` at 52 % (A174's "52 %, 9 % shaded": the other side of the legend case — 6997 is 51 % / 74 % shaded in Large
  Test File), UID 4593 `0.002286`, UID 4136 `0.164845` at 79 %. Every expected fraction ALSO computed in the test from the reader's
  `std:Stop`, Start and Finish (the numbers above are R-fold's `ra01.py` line, re-run). Each item laid out alone with a data date the
  test names; expected x by the test's own arithmetic (above).
- `test_only_non_summary_tasks_in_progress_with_a_stop_carry_a_done_part` — over BOTH `_ssi()` documents: the set of item Unique IDs
  with `done_part is not None` equals the set the TEST computes from the reader (`not summary and not milestone and 0 < percent < 100
  and _parse_datetime(value(t, "std:Stop") or None)` among the document's items) — 108 each (NUMBERS); no summary item carries one:
  162 in-progress summary TASKS in each file, of which 161 are ITEMS — UID 0, the project summary, is left out (`left_out` reasons
  `{'project': 1}`) [RA-06]: assert 161 items, never 162. And L-1's count [RA-03]: the 117 COMPLETE summary items of each document
  carry `done_part is None` and `shade_part(False, 100.0, None) == 1.0` — each is shaded whole from its percent (assert the 117,
  NUMBERS; R-attack `census.py` / R-fold re-run: `complete summaries 117 items 117`).
- `test_no_stop_no_span[…]` — 50 % with no `<Stop>` → `done_part is None`, `progress_x is None`, `progress is None`, no `progress`
  legend entry; 0 %; `percent None` (an Excel list); an in-progress SUMMARY with a Stop → `done_part None`, nothing drawn.
- `test_complete_is_the_whole_bar_exactly[…]` — 100 % (no Stop needed) → `progress_x == p.x1` by `==`, the check drawn; a COMPLETE
  SUMMARY → the whole bar too (L-1; its item `done_part is None`); 99 % with Stop == its Finish INSTANT → `done_part == 1.0`,
  `progress_x == p.x1`, no check (24 h UIDs 302/385's shape). TEETH, say them in the docstring, prove them with the mutant "no `part
  >= 1.0` branch": a 100 % bar whose right end lies within 3 pt of a window's LEFT edge is RELOCATED (`(xs, xs + 3)`), so `a + 1.0 *
  (b - a) = b < p.x1` — that case goes red; name every case that goes red under the mutant (an uncut bar may also differ by a float
  ulp: report which).
- `test_the_window_decides_in_days[…]` — a 30 % bar 3/2 – 3/27 with Stop 3/10 under the window 3/16 – 4/30 → `None` and NO `progress`
  entry; Stop 3/20 → `x`; Stop after the window's right end → `== p.x1`; the SAME three on the Compare slide (a current bar under a
  window); and `test_a_floored_bar_cut_at_the_window_s_left_edge_is_decided_in_days` — the corner of item 3 [RA-07], HAND-BUILT (a
  bar on two calendar days starting the day before a 365-day window, part 0.9; assert it IS floored and cut, then `progress_x is None`
  and no `progress` entry although `a + 0.9 * 3 > p.x0`); the SSI count (expected 0) in your notes. Teeth: a scratch mutant deciding
  by points (`a + part * (b - a) > drawn[0]`) turns it red.
- `test_the_legend_and_the_span_are_one_computation` — over every case above and the Compare slide: `any(p.progress_x is not None for
  p in lay.items) == any(e.kind == "progress" for e in lay.legend)`; it MUST include a slide whose only in-progress item is `0 <
  percent < 100` with NO Stop (else the mutant "the legend when any item carries a percent" passes it) — name it.
- `test_the_compare_slide_shades_the_current_bar_only[…]` — ADDED shaded (its done part), a MATCHED row (one changed, one unchanged)
  shaded at CURRENT's done part (PRIOR's Stop differs in the fixture, so a row built from PRIOR fails), REMOVED none, a ghost none, a
  current milestone none; `CompareRow.current_done_part` / `current_percent` are CURRENT's on the matched rows too.
- `test_the_comparison_as_plain_data_carries_the_current_done_part` — `json.dumps(oc.compare_json(…))` of a pair whose MATCHED row AND
  an ADDED row carry a done part; the matched row's `current_done_part` reads back as the float.
- `test_the_extras_follow_the_whole_label_in_selection_order_and_skip_empty_values`, `test_a_field_not_selected_never_reaches_a_label`
  (LAW 1), `test_the_slack_run_reads_as_the_plan_says[…]`, `test_the_slack_legend_names_the_target_only_while_it_is_selected` (LAW 1;
  it MUST include a target that is SET but not a drawn row — `target_name == ""` — reading `"DS: driving slack to Unique ID {t}
  (working days)"`, and assert no legend text contains `"to  ("` [RA-04]),
  `test_two_day_lengths_put_the_day_sentence_beside_the_slide`, `test_a_long_target_name_stays_on_the_slide[200|255|1000]`,
  `test_a_change_of_slack_alone_changes_no_status` (a pin: passes on HEAD; teeth = mutant 4), `test_the_layout_json_carries_progress_
  slack_and_done_part` — each as `$B/plan9/briefs/D2a.md`'s "Red first" list words it (the slack cases as listed there).

## Red first — NEW `tests/reports/test_session_payload_done_part.py` (helpers: `test_session_payload_schedule`'s `_export`, `_restore`,
## `_json`, `_json_restore`, `_as_restored`, `Session`, read-only — find each by name first)
- `test_a_record_carries_each_items_done_part_and_a_restored_pair_lays_out_the_same_slide[pptx|pdf|xlsx]` — a pair whose CURRENT has
  an in-progress task with a Stop, a COMPLETE summary and an in-progress summary: the live compare layout HAS a `progress_x` (assert
  it — the test's teeth), the record's row carries `repr(part)` in cell 12 and every other row is ELEVEN cells, and the restored
  session's `compare_layout_json` equals the live one (the summaries included — L-1); the Timeline likewise.
- `test_an_older_record_without_the_cell_restores_with_no_span` — the same record with every values row cut to eleven cells:
  restored, no refusal, every item `done_part is None`, no `progress_x` on the in-progress bar (the 100 % bar still whole).
- `test_a_record_whose_percent_lies_outside_0_to_100_is_refused_by_name[150|-5|1e3|100.0001]` — on a row with NO done part (on a row
  that carries one, the done-part rules fire first for `0`/`100` and the test proves nothing of the range rule — [L6A-08]).
- `test_a_percent_no_export_writes_is_refused_by_name[-0|-0.0|0.0|100.0|050|1e2|5e-1]` and `test_every_percent_an_export_writes_
  restores[37.5|33.333333333333336|0.30000000000000004|1e-07|99.99999999999999][pptx|pdf|xlsx]` (A175's executed lists).
- `test_a_done_part_no_export_writes_is_refused_by_name[…]` — `"abc"`, `"nan"`, `"0"`, `"-0.1"`, `"1.5"` → "… not a number between 0
  and 1"; `"0.50"`, `".5"`, `"0.1234567"`, `"1E-06"` → "… no export writes" (item 8's parser [RA-05]); a done part on a 0 % and on a 100 % row → "… but no percent complete
  between 0 and 100"; on a milestone row → "… on a milestone"; a values row of thirteen → "… wider than twelve cells". And
  `test_every_done_part_an_export_writes_restores[1e-06|0.5|0.985348|1.0][pptx|pdf|xlsx]`.

## Red first — `tests/reports/test_deck_fallback_schedule.py` (owned for item 9a only)
- `test_a_deck_that_lost_its_record_names_the_finished_parts_it_lost[timeline|compare]` — a schedule whose in-progress task stores
  `<Stop>` (its own `_task(…)` builder with a `<Stop>…</Stop>` part and `percent=40`): the live layout HAS a `progress_x` on it
  (teeth); the deck with its record cut (`_without_record`) restores with that item's `done_part is None` and no `progress_x`, and the
  sentence names the finished parts. RED at HEAD (the sentence is silent on shading). PLUS a Compare pair whose PRIOR alone is a
  schedule with such a task [RA-09]: the sentence does NOT name finished parts (it equals `SAID_MIXED_THE_OTHER_WAY`'s shape) — this
  half passes at HEAD (a pin; teeth: the clause written unconditionally — this brief's first draft — turns it red).

## Mutants (at most 6 — this brief raises the common cap by three: the four below plus the two teeth named in Red first,
## "a `0.0` part kept" [RA-01] and "decided by points" [RA-07]; each in a scratch COPY, each red BY NAME)
1. THE STOP DATE (A175's L6 rule): `_done_part` returns the DAY share `(stop.date() - start.date()).days / (finish.date() -
   start.date()).days` (`None` at 0) → `test_the_committed_file_s_witnesses[…4593…]` and `test_the_finished_part_is_the_fraction_…`
   red. 2. SUMMARIES NOT EXCLUDED (`_done_part` without `task.summary`) → `test_only_non_summary_tasks_…` red. 3. THE CALENDAR GUESS
   where no Stop is stored (`percent / 100`) → `test_no_stop_no_span` red. 4. `slack_legend` taking the target's name whatever its
   selection → `test_the_slack_legend_names_the_target_only_while_it_is_selected` red (LAW 1).

## MUST HOLD (the planner's guess — the lead's regression set decides; before you return grep `tests/` for EVERY name you changed —
## `OnePagerItem`, `CompareRow`, `compare_json`, `Placed`, `PlacedCompare`, `build_layout`, `build_compare_layout`, `_values_row`,
## `_values_of`, `VALUES_WIDTH`, `VALUES_HEADERS`, `PROGRESS_LEGEND`, `lodestar_schedule`, `session_payload`, `_from_shapes` — and run
## each file, one at a time)
The tripwire `tests/reports/test_record_2_2.py` (`22 passed`; red = STOP); `tests/reports/test_session_payload.py`,
`test_session_payload_schedule.py` (`94 passed` at HEAD), `test_session_payload_uid.py`; `test_onepager_schedule_tables.py` (its
`compare_json` test dumps the SSI pair), `test_onepager_schedule_model.py`, `test_onepager_schedule_shapes.py`, `test_schedule_slack.py`,
`test_schedule_task0.py`, `test_deck_fallback_schedule.py`, `test_onepager_page_space.py` (one run), `test_onepager_compare*.py` and
`test_onepager_risks*.py`, the `test_onepager*.py` the grep names (`test_onepager.py`, `_compare`, `_compare_repeats`, `_date_runs`,
`_fill_and_fit`, `_label_ghost`, `_layout_detect`, `_layout_rules`, `_legend_caption`, `_links`, `_links_console`, `_log_counts`,
`_painters`, `_review_2_2`, `_review_findings`, `_risks_layout`, `_summary_fit`, `_window`), `test_pdf_export.py` (two `pdfdetach`
reds are environment-only), `test_pptx_roundtrip.py`, `test_pptx_libreoffice_interop.py`; `tests/lodestar/test_lodestar_schedule.py`,
`_schedule_actions`, `_schedule_card`, `_schedule_page`, `_schedule_words`, `_restore_api`, `_bounds`, `_server`, `_surface_uid`;
`tests/web/test_monolith_split_contract.py` and the twelve POLARIS² non-browser files of PLAN-R section 3 (`web/onepager.py` is
POLARIS²'s too). Browser files the grep names: the lead's. `tests/lodestar/test_lodestar_pyz.py`'s lockstep tests: EXPECTED red (seven
archive members changed) — name them, do not chase them.

## Gate (after the common gate)
`python -m mypy src/`; `bandit -q -r src`; your two new test files; the moved pins' files (date_runs ≈ 2 min); the must-hold list;
the Python 3.10 std-lib probe (`/root/.local/share/uv/python/cpython-3.10-linux-x86_64-gnu/bin/python3.10`, `PYTHONPATH=<wt>/src`) of
`shade_part`, `shade_shows`, `progress_x`, `extras_text`, `slack_run`, `format_value_days`, `_done_part`, `_values_row` /
`_values_of` with a done part. Archive members changed: `onepager.py`, `onepager_compare.py`, `schedule_slack.py`, `web/onepager.py`,
`web/lodestar_schedule.py`, `session_payload.py`, `web/onepager_actions.py` — "REBUILD NEEDED".

## RETURN (under 300 words), as the common block says, plus: the Z1/Z2/Z3 lines your test computed (layouts AND exports: must equal
HEAD's); the count of 648-population layouts whose JSON gained a non-default `ADDED_2_5` value (must be 0); the six witness lines
(UID, side, `done_part`, `progress_x`, the test's x); the seven committed-fixture witness lines of the 24 h file and Large Test File
2 [RA-01]; the 108 / 161-of-162 / 117 census line [RA-03, RA-06]; the floored-corner count on the SSI pair and the hand corner's
line [RA-07]; `…as_before[prior]`'s line (green, unedited) [RA-09]; which cases the "no `part
>= 1.0` branch" mutant turned red; each refusal sentence as the restore printed it (eight); the four `_from_shapes` sentences as the
restore printed them; every premise of this brief you re-ran and what it printed.
