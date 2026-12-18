# Brief D2a-r2 — THE LAYOUT, with the finished part ending at the file's STORED Stop (ruling L6 / O3-A), the restore's range check folded in (L5), the attack L6A folded in (group G1, alone)

Supersedes `$B/plan9/briefs/D2a.md`. Stand-alone: everything you need is here or named here. Your id: `D2a`. Group G1, ALONE. Your
worktree `$B/wt/D2a` is made by the LEAD at the head the lead names (stage C's head, `1807d003` or later — its src/tests are
`ab48e3ec`'s, group 5 included); absent, or not at that head: STOP and say so.
READ FIRST, whole: `$B/plan9/briefs/_COMMON-D2.txt` (part of this brief — its rules bind you; where it says "a schedule at 0 % …
is drawn as `254ea1f9` drew it", read "as stage C's head drew it", item 10 below), `$B/COMMON-S8.md`,
`docs/STATE/lodestar-2.4-build/STAGE-RULES.md`, `$B/plan9/REVISION-D2a-L6.md` (THE DESIGN DELTA, its evidence, what fell; its
§5 is the attack L6A and the lead's sub-agent's rulings on it — every `[L6A-nn]` mark below points there). Then,
by heading only (`grep -n '^#' docs/STATE/lodestar-2.4-build/CONTRACT.md`): "### D6", "### D7", and the bullets G4, G8, G10, G26,
G28, G34, G35, G38, G39, G40, G42, G43, G44, G49. Plan `$B/plan9/D2-PLAN.md` sections (b.1), (b.4)–(b.6), (b.8) — and (b.2) ONLY as
history: its `progress_x(a, b, drawn, percent)` (percent × calendar length) is REPLACED by item 3 below. Plan facts are TESTIMONY.
Every probe the plan names under `$B/scratch/D2-plan/` or `$B/scratch/D2-revise/` is GONE; the live probes are
`$B/scratch/L6-plan/probes/`, `$B/scratch/L6-attack/probes/` and `$B/scratch/L6-fold/probes/` (read them; copy what you need
into your scratch).

## You OWN (edit only these; anything else you must touch: STOP and say so)
src: `src/schedule_forensics/reports/onepager.py`, `src/schedule_forensics/reports/onepager_compare.py`,
`src/schedule_forensics/reports/schedule_slack.py`, `src/schedule_forensics/web/onepager.py`,
`src/schedule_forensics/web/lodestar_schedule.py` (NEW to this brief), `src/schedule_forensics/reports/session_payload.py` (NEW),
`src/schedule_forensics/web/onepager_actions.py` (NEW [L6A-02]: `_from_shapes`'s two schedule sentences ONLY — nothing else of it).
tests: `tests/reports/test_onepager_date_runs.py`, `tests/reports/test_onepager_window.py`,
`tests/reports/test_onepager_schedule_model.py` (NEW: one pin), `tests/reports/test_session_payload_schedule.py` (NEW: one pin and one
docstring), `tests/reports/test_deck_fallback_schedule.py` (NEW [L6A-02]: its four sentence constants `SAID_TIMELINE`,
`SAID_COMPARE`, `SAID_MIXED`, `SAID_MIXED_THE_OTHER_WAY`, and one new test), NEW `tests/reports/test_onepager_progress_layout.py`,
NEW `tests/reports/test_session_payload_stop.py`. (No other D2 brief owns any of these: D2b, D2t, D2c, D2p, D2e "You OWN" blocks
checked; `reports/pptx.py` is D2c's and is NOT touched — its docstrings stay as they are.)
NOT owned (read only): `reports/schedule_read.py` (you IMPORT its private `_parse_datetime`, as `onepager_risks.py` imports
`_lane_key`); of `web/onepager_actions.py` everything but `_from_shapes`'s sentences (`RESTORE_COLUMNS = 13` already holds a
12-cell row; `_facts`, `listed()` and the alt text do NOT change — [L6A-02]); every painter, the oracle, the studio.

## IN — anchors by name (find each in YOUR worktree before any edit; QC-3)
`OnePagerItem` (+ `_repr_since_2_4`, `_ITEM_FIELDS_2_4`), `ADDED_2_4`, `ADDED_2_4_ITEMS`, `Placed`, `PlacedCompare`, `CompareRow`,
`compare_onepager_docs` (`from_current`, the matched row — positional to `cur.extras`), `compare_json`, `build_layout` (`scene`,
`pack`, `draw`, `x_of`), `build_compare_layout` (`scene`, `pack`, `draw`, `shape`, `x_of`), `when_drawn`, `drawn_dates`,
`overlaps`, `plot_window` (with a window `t0 = window[0]`, `t1 = window[1] + 1 day`), `item_done`, `item_label`, `slide_label`,
`legend_zone`, `LEGEND_SIZES`, `LEGEND_X0`, `label_width`, `settle_capacity`, `size_notes`, `SlackInfo`, `format_days`,
`format_signed_days`, `MINUS`, `slack_day_note`, `_status`; `web/onepager.py::_onepager_layout` (calls `build_layout` at its two
`build_layout(` lines); `web/lodestar_schedule.py::document` (the `OnePagerItem(` it builds), `_stored_dates`;
`reports/schedule_read.py::_read_task` (`finish=_parse_datetime(text("Finish"))`, `values` = `(f"std:{name}", stored)`), `value`,
`_parse_datetime`; `reports/session_payload.py::VALUES_WIDTH`, `VALUES_HEADERS`, `_values_row`, `_percent_text`, `_values_of`,
`schedule_from_record`, `_iso`, `PayloadError`; `web/onepager_actions.py::_from_shapes` [L6A-02].
Witnesses to re-run once in your notes (each printed on `1807d003`, REVISION-D2a-L6 §1; and §5's, on the design copies there): `stop_read.py` → UID 4136 Stop
`'2024-05-31T17:00:00'`; `ssi_stop.py` → `items 2125 in progress 269 with a Stop 269`; `bar_end.py` → `distinct x0` seven values and
`x1 == b … 6446`; `restore_range.py` → `percent '150': restored, … 150.0`.

## What you build
1. `ADDED_2_5_ITEMS = ("progress", "progress_x", "slack", "stop")`, `ADDED_2_5 = ADDED_2_5_ITEMS`, beside `ADDED_2_4`, with a comment
   saying what they are and that a digest equal to 2.4.0 strips them beside `ADDED_2_4`. `Placed` and `PlacedCompare` gain, LAST,
   documented: `progress: float | None = None`, `progress_x: float | None = None`, `slack: str = ""`, `stop: str = ""` (the ISO date
   of the item's stored Stop — Compare: CURRENT's — on a bar that carries one, else `""`; painters ignore it; the oracle recomputes
   from it). [Lead decision Q-L6-1: `stop` is a 4th field beyond the plan's three.]
2. THE STORED STOP ON THE ITEM AND THE ROW — NUMBERS — the lead's model checks this.
   - `OnePagerItem` gains, LAST: `stop: dt.date | None = None` (docstring: the task's STORED Stop, reduced to a date by the rule that
     reduces Finish; set only while `0 < percent < 100`; `None` for every Excel list's item). `_ITEM_FIELDS_2_4` unchanged.
   - `web/lodestar_schedule.py`: beside `_stored_dates`, `_stop_date(task) -> dt.date | None` =
     `_parse_datetime(value(task, "std:Stop") or None)`, then `.date()` (or `None`) — the SAME function and the same `.date()` as
     Finish. `document()` passes `stop=_stop_date(task) if 0 < task.percent < 100 else None`. 100 % draws from the percent, NEVER
     from Stop (real summaries at 100 % carry Stop ≠ Finish: 91 of 117 in Large Test File).
   - `CompareRow` gains, LAST: `current_percent: float | None = None`, `current_stop: dt.date | None = None` — the CURRENT item's
     `percent` / `stop`, set in `from_current` AND in the matched row (BY KEYWORD after the positional `cur.extras`) — [L6A-F1]: no test on
     `1807d003` sees the matched row's two keywords (executed: a copy WITHOUT them and WITHOUT `compare_json`'s `current_stop`
     conversion keeps `test_onepager_schedule_tables.py` at `15 passed`; WITH them and without the conversion: `TypeError: Object
     of type date is not JSON serializable`, `1 failed, 14 passed`) — your Compare tests below pin a MATCHED row. Nothing else of
     `CompareRow` changes; its status is never judged on slack or Stop. `compare_json` converts `current_stop` to ISO beside the four
     dates it converts (else `json.dumps` raises over the SSI pair's 269 Stops).
3. ONE COMPUTATION, IN DATES — NUMBERS — the lead's model checks this. (REVISED: `x0` is the gutter's, chosen by the frame solver
   AFTER `scene()` — 7 values over the population — so no absolute x exists in `scene()`.) In `reports/onepager.py`, exactly:
   ```
   def done_through(start, finish, milestone, percent, stop, window) -> dt.date | None:
       if milestone or percent is None or percent <= 0: return None
       if window is not None and not overlaps(start, finish, window): return None
       if percent >= 100: return finish
       if stop is None: return None                       # LAW 2: no Stop stored -> no span, never a guess
       end = min(max(stop, start), finish)                # clamped to the bar's uncut dates
       if end == finish: return finish
       left = start if window is None else max(start, window[0])
       return end if end > left else None                 # at or before the drawn left end: nothing
   def progress_x(through, finish, x_through, drawn) -> float | None:
       if through is None: return None
       if through == finish: return drawn[1]              # Stop == Finish, 100 %: the bar's drawn right end EXACTLY
       return min(x_through, drawn[1])
   ```
   (typed with full annotations, docstrings, no `assert`.) Timeline: `scene()` adds the legend entry from
   `any(done_through(it.start, it.finish, it.milestone, it.percent, it.stop, window) is not None for it in shown)`; `draw()` calls
   `done_through` on the SAME item and window, then `progress_x(through, it.finish, x_of(through, x0), (p.x0, p.x1))` for every
   non-risk item (a milestone gives `None` inside the function). Compare: ONE helper `current_through(r, window)` (`None` when a
   current date is missing, else `done_through(r.current_start, r.current_finish, bool(r.current_milestone), r.current_percent,
   r.current_stop, window)`), used by `scene()` over `seq` and by `draw()` with `drawn = pk.cur`. `progress = min(100.0, percent)`
   (CLAMPED, L4) iff `progress_x is not None`, else `None`; `stop` = the item's Stop ISO on a non-milestone, non-risk item (Compare:
   a row whose `pk.cur` is a bar) that carries one, else `""`.
4. `extras_text(extras, fields)` as plan (b.4) — LAW 1 — the lead's model checks this. `build_layout(…, extra_fields=())` (new
   keyword, last); `_onepager_layout` passes `doc.extra_fields` in BOTH its calls. Appended AFTER the whole label in `pack` (the 2.2
   label of a milestone / a bar with no date place, and the `runs=True` name a bar takes with its dates), so `place_label` /
   `place_runs` measure it. Compare: `extras_text(r.current_extras, doc.extra_fields)` for a row with a current side
   (`r.current_finish is not None`), `""` otherwise; never on a risk. (O2-A: nothing yields; `settle_capacity` unchanged.)
5. `schedule_slack.format_value_days(v)` = `format_days(v).replace("-", MINUS)` — NUMBERS — the lead's model checks this.
   `format_days` NOT changed (its ASCII pin stands).
6. `slack_run(r, doc)` exactly as plan (b.6) — NUMBERS and LAW 1 — the lead's model checks this. In `build_compare_layout.pack`:
   `run = " ".join(x for x in (delta, "" if risk else slack_run(r, doc)) if x)`; `extra_w = text_w(f" {run}", label_pt,
   MONO_CHAR_W) if run else 0.0` (the risk fold rule kept); `PlacedCompare.slack = slack_run(r, doc)` (risk `""`); `delta` stays
   the delta alone.
7. Legend entries, plan (b.5), in BOTH `scene()`s, after `done`: `("progress", PROGRESS_LEGEND, -1)` with `PROGRESS_LEGEND =
   "Shaded: % complete"` exactly when item 3's `done_through` gives a date for some KEPT item/row; Compare also `("slack",
   slack_legend(doc, x_right), -1)` when any kept row's `slack_run` is non-empty. `slack_legend`: `f"DS: driving slack to {name}
   (working days)"`, `name = current.target_name` while `22 + label_width(entry, 1.0) * LEGEND_SIZES[-1] <= x_right - LEGEND_X0`,
   else `f"Unique ID {current.target}"` (L3); no target → `""` and no entry; NO `assert`. LAW 1 — the lead's model checks this.
8. THE RECORD CARRIES THE STOP; THE RESTORE CHECKS THE PERCENT (L5) — LAW 1 and NUMBERS — the lead's model checks this.
   `session_payload.py`: `VALUES_WIDTH = 12`; `VALUES_HEADERS` gains `"Stop"` LAST; every "eleven" in its comments/docstrings says
   "at most twelve" (eleven, and a twelfth — the Stop — only on a row that carries one [L6A-01]); the module docstring's list of a row's values names the Stop (in progress only). `_values_row`: a 12th cell ONLY on a row that
   carries a Stop — `*([] if item.stop is None else [item.stop.isoformat()])` LAST [L6A-01]; a row with no Stop is written
   ELEVEN cells, byte for byte as `1807d003` wrote it (the reader pads). Why (executed, `$B/scratch/L6-fold/probes/`): a blank 12th
   cell on every row moves the pptx and pdf digests of a schedule at 0 % with NO Stop anywhere (Z1 pptx `97c5794c3ec956c7` vs
   `78b4ba81b05128d6` — the record rides inside both), and the operator's test build then refuses every new pptx/pdf
   (`… wider than eleven cells`); written only when set, all six Z export digests are `1807d003`'s bit for bit and the test
   build restores every Stop-free pptx, pdf and xlsx of the new build. `_values_of`: unpack `row_text, uid, percent_text, shape, days_text, *shown,
   stop_text` — TRAP: bumping the width alone puts the Stop into `shown` and `any(shown[len(extras):])` refuses every in-progress
   row. Refuse, by name, worded as the others (`said = f"the values of row {row} of {where}"`):
   `f"{said} carry a percent complete outside 0 to 100"` (after the isfinite check; `not 0 <= percent <= 100`);
   `f"{said} carry a percent complete no export writes"` (right after it; `_percent_text(percent) != percent_text` — [L6A-08]:
   `"-0"` would otherwise restore as `-0.0`, and `"0.0"`, `"100.0"`, `"050"`, `"1e2"`, `"5e-1"` pass; G29's rule, a cell no
   export writes is refused by name; executed: every live form `37.5`, `33.333333333333336`, `0.30000000000000004`, `1e-07`,
   `99.99999999999999` still restores on pptx/pdf/xlsx, and the tripwire stays `22 passed`);
   `f"{said} carry a Stop that is not yyyy-mm-dd"` (`stop_text` set and `_iso(stop_text) is None`);
   `f"{said} carry a Stop, but no percent complete between 0 and 100"` (set and not `0 < percent < 100`).
   NO check of the Stop against the row's dates (the layout clamps). `schedule_from_record`: the tuple gains `stop`;
   `replace(it, percent=…, shape=…, extras=…, slack_days=…, stop=…)`. An eleven-cell row (the test build's, or this build's
   with no Stop) pads to twelve: no Stop, no span, no refusal.
   LAW 1 [L6A-09] — the lead's model checks this: the record carries the Stop of EVERY in-progress task of each document's
   list — drawn or not: the PRIOR side's (no Compare slide draws it) and the rows the slide left off at capacity (executed:
   120 items, 115 placed, the 5 unplaced rows carry their Stop) — the very rows whose percent and shape it carries today (G26);
   nothing of a task outside the list (executed: a left-out task's Stop is found in no layer of pptx/pdf/xlsx). Write it so;
   never "a date the slide already shows".
9. TWO DAY LENGTHS, SAID [D2T-05, in part]: in `build_compare_layout`, when any kept row carries a non-empty `slack` and
   `slack_day_note(doc)` is non-empty, append that sentence to the layout's `notes`. NUMBERS — the lead's model checks this.
9a. THE DECK THAT LOST ITS RECORD NAMES THE STOPS [L6A-02] (CONTRACT G27: what the deck lost is NAMED). The alt text does
   NOT gain the Stop (that is a LAW-1 widening the lead has not ruled — §5 D-1). In `web/onepager_actions.py::_from_shapes`, the
   two sentences for a schedule slot (`marked`) name the Stop dates beside the extra fields — default words (the lead's to
   change): Timeline `"… Any extra fields and each task's Stop date (where its shading ends) were in the record this deck has
   lost, with the schedule's swimlane field, include flag and left-out tasks."`; Compare `"… Any extra fields, each task's Stop
   date (where its shading ends) and the driving slack were in the record this deck has lost, with {whose} swimlane field,
   include flag and left-out tasks."`. An Excel list's sentence (no `marked`) does NOT change (ADR-0544/0545 pins). Prototyped
   (`$B/scratch/L6-fold/m6`): exactly four tests go red, by name — `test_deck_fallback_schedule.py::test_a_deck_that_lost_its_
   record_keeps_shape_and_percent_and_says_what_it_lost[timeline]`, `[compare]`, `::test_a_mixed_pairs_deck_rebuilds_its_
   schedule_by_position_and_its_list_as_before[current]`, `[prior]` — their four `SAID_*` constants move with the words.
10. THE PINS MOVE BY NAME, each SEEN red on your change before its edit, green after:
    `test_onepager_date_runs.py::test_added_2_4_is_exactly_what_both_placed_items_gained_after_their_last_field` (the two
    `added_fields(...) == set(op.ADDED_2_4_ITEMS)` allow `| set(op.ADDED_2_5_ITEMS)`), `::test_the_layout_json_carries_the_new_keys_
    on_every_item` (the length adds `len(op.ADDED_2_5_ITEMS)`), `::test_switch_off_is_the_pinned_2_2_population` (strip only: both
    `drop = …ADDED_2_4…` sets add `ADDED_2_5`, the worker's by `getattr(op, "ADDED_2_5", ())`); `test_onepager_window.py::
    test_without_a_window_the_slides_are_the_pristine_slides`, `::test_with_the_dates_at_the_bar_the_slides_move_only_where_the_
    ruling_moves_them` (`_ADDED_ITEM_FIELDS` gains `*op.ADDED_2_5_ITEMS`); `test_onepager_schedule_model.py::test_an_excel_lists_
    document_and_items_are_what_they_were` (`NEW_ITEM` gains `"stop": None`, last); `test_session_payload_schedule.py::test_a_row_is_
    padded_to_its_width_and_a_longer_one_refused` ("wider than eleven cells" → "wider than twelve cells"; its docstring's "a values
    row of twelve" → "of thirteen"; AND [L6A-01] its `values[0].append("")` → `row.extend([""] * (sp.VALUES_WIDTH + 1 -
    len(row)))`: under item 8 that Stop-free row is written ELEVEN wide, so one appended cell makes a LEGAL twelve and the test
    reads `Restored(…)`; executed: with the extend, `94 passed` on the design copy, `1 failed, 93 passed` on `1807d003`);
    `test_deck_fallback_schedule.py`'s four `SAID_*` constants (item 9a). Docstring only, no pin: `::test_a_values_row_is_eleven_cells_where_its_last_extra_is_blank`'s
    "padded to eleven" → "padded to twelve" (its `[10, 11]` stands — TP1 stores no Stop; do NOT rename it).
    The Z1/Z2/Z3 constants of `1807d003` (below) hold for the WHOLE of D2a, exports included, because of item 8's [L6A-01] rule.
    The 648-layout digest `SWITCH_OFF_POPULATION_SHA256 = "e20e78d622b7104c267a5158a81ad0d40f66dfa8b60ce5e0ecc6115910a01681"` must
    NOT change (if it does: STOP). On `1807d003` the two files read `92 passed, 1 skipped` and `15 passed`.

## OUT
Every painter, token, CSS, the oracle, the studio page, `schedule_read.py`, `onepager_actions.py` but `_from_shapes`'s sentences
(item 9a), `reports/pptx.py` (D2c's; the alt text gains NOTHING), the archive (do not rebuild), the CONTRACT (G10/G26/G27/G44
say "eleven" and "shape and percent": the lead amends them — [L6A-09], [L6A-02]).
No new number but the two marked derivations (item 3's date and x; item 6's text).

## Red first — NEW `tests/reports/test_onepager_progress_layout.py` (RED on your worktree before your edit: missing names)
Fixtures: `test_onepager_schedule_tables`' builders (`_task`, `_mspdi`, `_doc`, `_pair`, `_chain`, `_at`, `APART`, `STAGE`,
`PHASE`, `_ssi`), read-only; a Stop is added by `xml.replace("</Finish>", f"</Finish><Stop>{_at(day, time)}</Stop>", 1)` (as
`$B/scratch/L6-plan/probes/hand_stop.py`). Expected x values computed IN THE TEST from the layout's `t0`, `t1`, `x0`, `x1`
(`x0 + (d - t0).days / (t1 - t0).days * (x1 - x0)`), within 1e-9 — never by calling the code under test.
- `test_added_2_5_is_the_four_new_fields_of_both_placed_items_after_2_4s` — exact tuple, order, last.
- `test_a_schedule_with_nothing_new_to_draw_is_drawn_as_the_stage_c_head_drew_it` — RENAMED from the plan's `…_as_254ea1f9_drew_it`.
  Copy the fixture and digest code of `$B/scratch/L6-plan/probes/sched_zero.py` into the test; constants WITH the command that made
  them on `1807d003` (`cd <archive of 1807d003> && PYTHONPATH=$PWD/src:$PWD/tests python -u sched_zero.py`): `Z1 timeline zero%
  layout f6ea4889558fa403 pptx 78b4ba81b05128d6 pdf f6631152bf977a24`; `Z2 compare no-target layout 83c54d04b71ef67a pptx
  c6a929362ec820ae pdf 982220c41b4022b3`; `Z3 compare target-4 show-off layout 83c54d04b71ef67a pptx 71bf5f645bb1024f pdf
  97ebc79a1ec1fb34`. Red twin: a scratch copy whose `progress` entry is unconditional → Z1 moves (name the line); and a second red twin [L6A-01]: a
  copy that writes a blank 12th cell on every row → Z1 pptx `97c5794c3ec956c7` pdf `d72a28b34a87f8b4`, Z2 pptx `023f6cddd5853bee`
  pdf `b3f1e8d2daa0b039`, Z3 pptx `2b3177405c5455e5` pdf `4795984808f5e4b9` (layouts unmoved).
- `test_progress_x_ends_at_the_stored_stop[…]` — 40 % 3/2–3/13 with Stop 3/4 17:00 → `progress_x == x(3/4)`, `progress == 40.0`,
  `stop == "2026-03-04"`; the REAL witness [L6A-03]: in the `_ssi()` pair UID 4136 is 80 % in PRIOR (finish 2026-05-11) and 83 % in CURRENT
  (finish 2026-05-06), both with `stop == date(2024, 5, 31)` (not its Start 2023-09-05); it is NOT placed on a Timeline of the
  whole CURRENT document (row 1515 of 2125; 40 placed), so lay it out ALONE: `op.build_layout([it], dt.date(2024, 6, 1), "t")`
  → `progress_x == x(2024-05-31)` (printed on the design copy: `x(stop) 338.23107569721117`, bar `115.31…–922.45…`; the 83 %
  calendar point would be `784.8924302788844` — 446 pt away: the mutants 1 and 2 cannot pass).
- `test_no_stop_no_span[…]` — 50 % with no `<Stop>` → item `stop is None`, `progress_x is None`, `progress is None`, no `progress`
  legend entry; 0 %; `percent None` (an Excel list).
- `test_stop_equal_to_finish_is_the_whole_bar_exactly[…]` — 60 % with Stop on its Finish day (08:00 and 17:00) → `progress_x ==
  p.x1` by `==`; 100 % with no Stop → `== p.x1` and the check drawn; a one-day (3-pt) bar at 50 % with Stop that day → `== p.x1`;
  no Stop cell read at 100 % (a summary at 100 % whose Stop ≠ Finish still `== p.x1`). TEETH [L6A-10], say them in the
  docstring: on an uncut bar wider than 3 pt `x_of(finish) == p.x1` bit for bit (`bar_end.py`: 6446/6446), so a build WITHOUT
  `through == finish → drawn[1]` passes those cases; ONLY the one-day 3-pt bar catches it (executed, `proto_nobranch.py`: without
  the branch that bar's `progress_x` is `165.677…` = its LEFT end, not `168.677…`). "No Stop read at 100 %" cannot fail through
  the layout (`done_through` returns at `percent >= 100` first): assert it on the ITEM — a 100 % task whose file stores a Stop
  ≠ Finish has `item.stop is None`; the builder's guard is ALSO red by name under the mutant "Stop read at every percent" in
  `test_session_payload_schedule.py::test_a_numbered_settings_series_of_ten_or_more_is_read_in_number_order[Hard_File_updated,
  138]` (`… carry a Stop, but no percent complete between 0 and 100`; executed: `2 failed, 92 passed` with the width pin).
- `test_stop_at_or_before_the_drawn_left_end_is_none[…]` — Stop == Start → `None`; a 30 % bar 3/2–3/27 with Stop 3/10 under the
  window 3/16–4/30 → `None` and NO `progress` entry; Stop 3/20 under that window → `x(3/20)`; Stop after the window's right end →
  `== p.x1`; the SAME three on the Compare slide (a current bar under a window).
- `test_a_stop_outside_the_tasks_dates_is_clamped` — Stop before Start → `None`; Stop after Finish → `== p.x1`.
- `test_the_legend_and_the_span_are_one_computation` — over every case above and the Compare slide: `any(p.progress_x is not None
  for p in lay.items) == any(e.kind == "progress" for e in lay.legend)`; it MUST include a slide whose only in-progress item is
  `0 < percent < 100` with NO Stop [L6A-10] (else the mutant "the legend when any item carries a percent" passes it) — name it.
- `test_the_compare_slide_shades_the_current_bar_only[…]` — ADDED shaded (its Stop), a MATCHED row (one changed, one
  unchanged) shaded at CURRENT's Stop [L6A-F1], REMOVED none, a ghost none, a current milestone none; `CompareRow.current_stop` /
  `current_percent` are CURRENT's on the matched rows too (PRIOR's Stop differs in the fixture, so a row built from PRIOR fails).
- `test_the_comparison_as_plain_data_carries_the_current_stop_as_iso` — `json.dumps(oc.compare_json(…))` of a pair whose MATCHED
  row AND an ADDED row carry a Stop [L6A-F1]; the matched row's `current_stop` reads as the ISO text.
- `test_the_extras_follow_the_whole_label_in_selection_order_and_skip_empty_values`, `test_a_field_not_selected_never_reaches_a_
  label` (LAW 1), `test_the_slack_run_reads_as_the_plan_says[…]`, `test_the_slack_legend_names_the_target_only_while_it_is_
  selected` (LAW 1), `test_two_day_lengths_put_the_day_sentence_beside_the_slide`, `test_a_long_target_name_stays_on_the_slide[200|
  255|1000]`, `test_a_change_of_slack_alone_changes_no_status` (a pin: passes on the unchanged tree; teeth = mutant 4),
  `test_the_layout_json_carries_progress_slack_and_stop` — each exactly as `$B/plan9/briefs/D2a.md` words it (its "Red first"
  list), the slack cases as listed there.
## Red first — NEW `tests/reports/test_session_payload_stop.py` (helpers: `test_session_payload_schedule`'s `_export`, `_restore`,
## `_json`, `_json_restore`, `_as_restored`, `Session`, read-only)
- `test_a_record_carries_each_items_stop_and_a_restored_pair_lays_out_the_same_slide[pptx|pdf|xlsx]` — a pair whose CURRENT has an
  in-progress task with a Stop: the live compare layout HAS a `progress_x` (assert it — the test's teeth), the record's row carries
  `"2026-03-04"` in cell 12 and every Stop-free row is ELEVEN cells [L6A-01], and the restored session's `compare_layout_json`
  equals the live one; the Timeline likewise.
- `test_an_older_record_without_the_cell_restores_with_no_span` — the same record with every values row cut to eleven cells:
  restored, no refusal, every item `stop is None`, no `progress_x` on the in-progress bar.
- `test_a_record_whose_percent_lies_outside_0_to_100_is_refused_by_name[150|-5|1e3|100.0001]` — `"the values of row N of the
  record's list schedule carry a percent complete outside 0 to 100"` (RED today: `percent '150': restored, … 150.0`). TAMPER A
  ROW WITH NO STOP [L6A-08]: on a Stop-bearing row `-0`, `0.0`, `100.0` are refused by the STOP rule instead, and the test proves
  nothing of the range rule.
- `test_a_percent_no_export_writes_is_refused_by_name[-0|-0.0|0.0|100.0|050|1e2|5e-1]` [L6A-08] — on a row with no Stop: "… carry a
  percent complete no export writes" (RED today and on a copy without the check: `percent '-0' … -0.0` restored); and
  `test_every_percent_an_export_writes_restores[37.5|33.333333333333336|0.30000000000000004|1e-07|99.99999999999999][pptx|pdf|xlsx]`
  (the check refuses nothing an export writes; executed on the design copy: all fifteen restore).
- `test_a_stop_no_export_writes_is_refused_by_name[…]` — `"2026-3-4"` → "… carry a Stop that is not yyyy-mm-dd"; a Stop on a 0 % /
  100 % row → "… carry a Stop, but no percent complete between 0 and 100"; and a values row of thirteen → "… wider than twelve cells".

## Red first — `tests/reports/test_deck_fallback_schedule.py` (owned for item 9a only) [L6A-02]
- `test_a_deck_that_lost_its_record_names_the_stop_dates_it_lost[timeline|compare]` — a schedule whose in-progress task stores
  `<Stop>` (its own builders `_task(…, "<Stop>2026-03-04T17:00:00</Stop>", percent=40)`): the live layout HAS a `progress_x` on it
  (teeth); the deck with its record cut (`_without_record`) restores with that item's `stop is None` and no `progress_x`, and the
  sentence names the Stop dates. RED today (executed on the design copy: `pptx WITHOUT record: [('1', 40.0, None), …]`, the
  sentence silent on shading).

## Mutants (at most 4; each in a scratch COPY, each red BY NAME)
1. THE CALENDAR GUESS WHERE NO STOP IS STORED (`done_through` returns `start + (finish − start) · percent/100` when `stop is None`)
   → `test_no_stop_no_span` red. 2. STOP READ AS THE DATE OF START (`_stop_date` returns `task.start.date()`) →
   `test_progress_x_ends_at_the_stored_stop` red (the UID 4136 witness). 3. `slack_legend` taking the target's name whatever its
   selection → `test_the_slack_legend_names_the_target_only_while_it_is_selected` red (LAW 1). 4. `_status` also returning SLIPPED
   when a row's slack changed → `test_a_change_of_slack_alone_changes_no_status` red.

## MUST HOLD (the planner's guess — the lead's regression set decides; before you return grep the tests for EVERY name you changed —
## `OnePagerItem`, `CompareRow`, `compare_json`, `Placed`, `PlacedCompare`, `build_layout`, `build_compare_layout`, `_values_row`,
## `_values_of`, `VALUES_WIDTH`, `VALUES_HEADERS`, `lodestar_schedule`, `session_payload` — and run each file, one at a time)
The tripwire `tests/reports/test_record_2_2.py` (`22 passed` on `1807d003`; red = STOP); `tests/reports/test_session_payload.py`,
`test_session_payload_schedule.py` (`94 passed`), `test_session_payload_uid.py`; `test_onepager_schedule_tables.py` (its
`compare_json` test dumps the SSI pair: 269 Stops), `test_onepager_schedule_model.py`, `test_onepager_schedule_shapes.py`,
`test_schedule_slack.py`, `test_schedule_task0.py`, `test_deck_fallback_schedule.py` (now owned: only its four sentence pins move), `test_onepager_page_space.py` (one run),
`test_onepager_compare*.py` and `test_onepager_risks*.py` (all: `_compare_uid`, `_risks` too), `test_onepager*.py` that the grep
names (on `1807d003`: `test_onepager.py`, `_compare`, `_compare_repeats`, `_date_runs`,
`_fill_and_fit`, `_label_ghost`, `_layout_detect`, `_layout_rules`, `_legend_caption`, `_links`, `_links_console`, `_log_counts`,
`_painters`, `_review_2_2`, `_review_findings`, `_risks_layout`, `_summary_fit`, `_window`), `test_pdf_export.py` (two `pdfdetach`
reds are environment-only), `test_pptx_roundtrip.py`, `test_pptx_libreoffice_interop.py`; `tests/lodestar/test_lodestar_schedule.py`,
`_schedule_actions`, `_schedule_card`, `_schedule_page`, `_schedule_words`, `_restore_api`, `_bounds`, `_server`, `_surface_uid`;
`tests/web/test_monolith_split_contract.py`, `tests/web/test_onepager_change_log_complete.py`. Browser files the grep names
(`test_lodestar_schedule_page_browser.py`, `…_card_browser.py`, `test_lodestar_studio_schedule_controls.py`,
`test_onepager_links_resume.py`, `tests/web/test_onepager_caption_browser.py`): the lead's. `tests/lodestar/test_lodestar_pyz.py`'s
lockstep tests: EXPECTED red (six archive members changed) — name them, do not chase them.

## Gate (after the common gate)
`python -m mypy src/`; `bandit -q -r src`; your two test files; the moved pins' four files (date_runs ≈ 2 min); the must-hold list;
the Python 3.10 std-lib probe (`/root/.local/share/uv/python/cpython-3.10-linux-x86_64-gnu/bin/python3.10`, `PYTHONPATH=<wt>/src`)
of `done_through`, `progress_x`, `extras_text`, `slack_run`, `format_value_days`, `_stop_date`, `_values_row` / `_values_of` with a
Stop. Archive members changed: `onepager.py`, `onepager_compare.py`, `schedule_slack.py`, `web/onepager.py`,
`web/lodestar_schedule.py`, `session_payload.py`, `web/onepager_actions.py` [L6A-02] — "REBUILD NEEDED".

## RETURN (under 300 words), as the common block says, plus: the Z1/Z2/Z3 lines your test computed; the count of 648-population
layouts whose JSON gained a non-default `ADDED_2_5` value (must be 0); the UID 4136 line (`stop`, `progress_x`, `x(2024-05-31)`);
each refusal sentence as the restore printed it (five: range, no export writes, Stop not yyyy-mm-dd, Stop without 0–100,
wider than twelve); the four `_from_shapes` sentences as the restore printed them; the Z1/Z2/Z3 EXPORT digests (must equal
`1807d003`'s); every premise of REVISION-D2a-L6 §1 you re-ran and what it printed.
