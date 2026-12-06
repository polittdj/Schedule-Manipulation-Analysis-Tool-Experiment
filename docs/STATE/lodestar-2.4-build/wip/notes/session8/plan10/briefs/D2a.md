# Brief D2a' — SPLIT (REVISED [P10B-09]): build from `D2a1.md` (G4, the Timeline and the shared names) and `D2a2.md` (G5, Compare and the slack run). THIS file is what both read: the planner's D2a' header (superseded by theirs where they differ) and plan9's brief below it.

────────────────────────── the planner's D2a' header (TESTIMONY; D2a1 / D2a2 win) ──────────────────────────
# Brief D2a' — plan9's LAYOUT on the PAGED layout, the finished part ending at `done_through` (PLAN 10; plan9's D2a CHANGED)

Your id: `D2a'` (worktree `$B/wt/D2a2`, notes `$B/notes/D2a2.md`). Group G3 with P3 and P4o (no shared file); after G2 (P2, S) and G1
(P1, W) are carried in. Read `$B/plan10/briefs/_COMMON-10.txt` (part of this brief) WHOLE first, then `$B/plan9/briefs/_COMMON-D2.txt`,
then plan9's brief, copied BELOW the line — where THIS HEADER and plan9 disagree, THIS HEADER WINS. Never end your turn on a run.

## You OWN (PLAN 10)
`src/schedule_forensics/reports/onepager.py`, `src/schedule_forensics/reports/onepager_compare.py`,
`src/schedule_forensics/reports/schedule_slack.py` (ONLY `format_value_days`; W's `PROGRESS_END` / `walk_through` / `done_through` are
NOT yours to change), `src/schedule_forensics/web/onepager.py`; tests `tests/reports/test_onepager_date_runs.py`,
`tests/reports/test_onepager_window.py`, NEW `tests/reports/test_onepager_progress_layout.py`.

## WHAT CHANGED FROM PLAN9 (PLAN-10 b.2, b.3, b.4)
- ITEM 3 IS REPLACED — NUMBERS — the lead's model checks this: `progress_x(a, b, drawn, done_through, finish)`: `None` when
  `done_through is None`; `b` when `done_through >= finish` (the finish as the bar's end is placed, the 3-pt floor included); else
  `x_of(done_through)`; `None` when `<= drawn[0]`; clamped to `drawn[1]`. The Timeline reads `it.done_through` (S built it; an Excel
  list's is None → nothing drawn, bytes unchanged); Compare reads `r.current_done_through` — ADD `CompareRow.current_done_through:
  dt.date | None = None` (LAST, after plan9's `current_percent`), set from the CURRENT item exactly where `current_percent` is.
  `Placed.progress` = `min(100.0, percent)` exactly when `progress_x` is set (plan9 L4). PERCENT × LENGTH IS NOT THE RULE (ruling 24):
  a test proves it — a 50 % task whose `done_through` is 2 working days in draws its `progress_x` at that date, not at the midpoint.
  The ONE COMPUTATION rule (plan9 item 3) stands: `scene()` computes, the legend decides from it, `draw()` writes the same values.
- PAGES (P1/P2 built them): every new field, run and legend entry is decided PER SLIDE inside the slide's `scene()` / `draw()` — the
  legend entry `progress` / `slack` appears on a slide exactly when THAT slide has a `progress_x` / a run. Extras and the slack run
  lengthen labels; `build_slides` then makes MORE SLIDES — never a field dropped, never a row left off (rulings 23, 25, 26). PLAN9
  ITEM 8's / b.8's "past the floors the last rows are left off by name" is FALLEN for the paged path; `paged=False` (POLARIS²) keeps
  today's capacity. `build_slides` / `build_compare_slides` / `onepager_slides` pass `extra_fields` through (P1's code: add the
  keyword where `build_layout` gains it).
- `ADDED_2_5_ITEMS` is the per-item tuple as plan9 says; P1 added NO slide field (pages need none), so `ADDED_2_5 = ADDED_2_5_ITEMS`.
- NEW red tests beside plan9's: (i) the date rule above on a hand-built schedule (Stop on a Wednesday of a Mon-Fri bar → `progress_x
  == x_of(Wednesday)`); (ii) a 100 % task → `progress_x == x1`; a summary, a milestone, 0 %, no Stop → `None` and no legend entry;
  (iii) a schedule whose extras need a second slide → 2 slides, every label whole (its extras text present), no `left_off`; (iv) Compare
  takes CURRENT's date; (v) MUTANT (scratch copy): `progress_x` from percent × length → (i) red by name.
- Tripwire `tests/reports/test_record_2_2.py`; the "nothing new to draw" digests of plan9 (Z1/Z2/Z3) are RE-MEASURED on `2ba98ec3`'s
  successor head you are given (plan9 measured them on `254ea1f9`: re-derive with plan9's `$B/scratch/D2-plan/probes/sched_same.py` on a
  scratch copy of YOUR base head and pin THOSE).

────────────────────────── plan9's brief D2a, as attacked and revised (TESTIMONY under the header above) ──────────────────────────
# Brief D2a — THE LAYOUT: `ADDED_2_5`, the completed span's x, the extras folded into the label, the slack run, the two legend entries (group G1, alone)

Your id: `D2a`. Group G1, ALONE, and only AFTER builder F is carried in (F edits `reports/onepager.py::size_notes` and
`web/lodestar_studio.py`; the lead names the head). Read `$B/plan9/briefs/_COMMON-D2.txt` (part of this brief). CONTRACT parts:
D6, G4, G8, G28, G34, G35, G38, G39, G40, G42, G43, G49, ruling 6, 11, 17. Plan sections (b.1)-(b.6), (b.8), (e), (f).
A prototype of exactly this change exists to READ (not to copy blind): `$B/scratch/D2-plan/probes/make_proto.py`, `make_proto2.py`;
the probes `sched_same.py`, `oracle_extras.py` beside them.

## You OWN
`src/schedule_forensics/reports/onepager.py`, `src/schedule_forensics/reports/onepager_compare.py`,
`src/schedule_forensics/reports/schedule_slack.py`, `src/schedule_forensics/web/onepager.py`; tests
`tests/reports/test_onepager_date_runs.py`, `tests/reports/test_onepager_window.py`, NEW `tests/reports/test_onepager_progress_layout.py`.

## IN (anchors by name: `ADDED_2_4`, `Placed`, `PlacedCompare`, `CompareRow`, `compare_onepager_docs` (`from_current`, the matched
## row), `build_layout` (`scene`, `pack`, `draw`), `build_compare_layout` (`scene`, `pack`, `draw`), `_label_for`, `when_drawn`,
## `item_done`, `SlackInfo`, `format_days`, `format_signed_days`, `MINUS`, `web/onepager.py::_onepager_layout`; REVISED: `legend_zone`,
## `LEGEND_SIZES`, `LEGEND_X0`, `label_width`, `slack_day_note`, `settle_capacity`)
1. `ADDED_2_5_ITEMS = ("progress", "progress_x", "slack")`, `ADDED_2_5 = ADDED_2_5_ITEMS`, beside `ADDED_2_4`, with a comment that says
   what they are and that a digest equal to 2.4.0 strips them beside `ADDED_2_4`. `Placed` and `PlacedCompare` gain, LAST:
   `progress: float | None = None`, `progress_x: float | None = None`, `slack: str = ""` (documented field comments).
2. `CompareRow.current_percent: float | None = None` (LAST), set from the CURRENT item's `percent` in `from_current` and in the
   matched row. Nothing else of `CompareRow` changes; its status is never judged on slack.
3. `progress_x(a, b, drawn, percent)` exactly as plan (b.2) — NUMBERS — the lead's model checks this. Called in `build_layout.draw`
   for every non-milestone, non-risk item with `a = x_of(s, x0)`, `b = max(x_of(f, x0), a + 3)`, `(s, f) = drawn_dates(it)`,
   `drawn = (p.x0, p.x1)`; in `build_compare_layout.draw` for a row whose `pk.cur` is a bar (`cur[0] != cur[1]`) and whose current side
   is not a milestone, from `when_drawn(r.current_start, r.current_finish, False)`, `drawn = pk.cur`, `percent = r.current_percent`.
   `progress = min(100.0, percent)` — the CLAMPED value — iff `progress_x is not None` (REVISED [D2T-03]: a restored record's "150" is
   accepted by the restore — `p_restore.py` → `tampered items [('1', 150.0, True), …]` — and the oracle faults a `progress` above 100).
   ONE COMPUTATION (REVISED [D2T-01]): compute every kept bar's `progress_x` ONCE in `scene()` (x depends only on dates and the
   slide's `t0`/`t1`/`x0`/`x1`; the drawn ends are the dates as the window cuts them — the same `x0`/`x1` `draw()` gives the bar),
   keep them by uid, decide the legend entry from them (item 7), and let `draw()` write those same values. A second predicate (the
   prototype's `percent > 0`) drew "Shaded" over a bar whose done part lay before the window's left edge:
   `$B/scratch/D2-revise/probes/p_timeline.py` on the prototype → `P1 … progress None progress_x None` / `P1 legend kinds [… 'progress' …]`.
4. `extras_text(extras, fields)` as plan (b.4) — LAW 1 — the lead's model checks this. `build_layout(…, extra_fields=())` (new
   keyword, last); `_onepager_layout` passes `doc.extra_fields` in BOTH its calls. The text is appended to the label AFTER the whole
   label in `pack` (the 2.2 label of a milestone / a bar with no date place, and the `runs=True` name a bar takes with its dates), so
   `place_label` / `place_runs` measure it. Compare: `extras_text(r.current_extras, doc.extra_fields)` for a row with a current side
   (`r.current_finish is not None`), `""` otherwise; never on a risk.
5. `schedule_slack.format_value_days(v)` = `format_days(v).replace("-", MINUS)` — NUMBERS — the lead's model checks this. `format_days`
   is NOT changed (its ASCII pin stands).
6. `slack_run(r, doc)` exactly as plan (b.6) — NUMBERS and LAW 1 — the lead's model checks this. In `build_compare_layout.pack` the run
   joins the delta: `run = " ".join(x for x in (delta, "" if risk else slack_run(r, doc)) if x)`; `extra_w = text_w(f" {run}",
   label_pt, MONO_CHAR_W) if run else 0.0` (the risk fold rule kept for risks). `PlacedCompare.slack = slack_run(r, doc)` (risk: `""`);
   `delta` stays the delta alone.
7. Legend entries, plan (b.5), in BOTH `scene()`s, after `done`: `("progress", PROGRESS_LEGEND, -1)` exactly when some KEPT item
   (`seq`, as `done` is decided) has a `progress_x` (item 3's one computation) — REVISED [D2T-01]; Compare also `("slack",
   slack_legend(doc, x_right), -1)` when any kept row's `slack_run` is non-empty. `slack_legend(doc, x_right)`:
   `f"DS: driving slack to {name} (working days)"` with `name = current.target_name` while the entry with that name fits ONE legend
   row at the smallest normal size — `22 + label_width(entry, 1.0) * LEGEND_SIZES[-1] <= x_right - LEGEND_X0` (`legend_zone`'s own
   width test) — else `name = f"Unique ID {current.target}"` (REVISED [D2T-04, D2B-05]; lead decision L3: a 1000-character name ran
   off the slide, `legend slack … right 1178.5`, oracle `off_slide` at `legend_pt 2.0`). Nothing is cut. NO `assert` (REVISED
   [D2B-08]: the prototype's `assert` made `bandit -q -r` exit 1): with no target the function returns `""` and no entry is added.
   LAW 1 — the lead's model checks this.
8. The pins that strip 2.4.0's keys strip `ADDED_2_5` too (plan (f), row 4 of (e)): in `test_onepager_date_runs.py` the two
   `added_fields(...) == set(op.ADDED_2_4_ITEMS)` asserts allow `| set(op.ADDED_2_5_ITEMS)`, the JSON length adds
   `len(op.ADDED_2_5_ITEMS)`, both `drop = …ADDED_2_4…` sets add `ADDED_2_5` (the worker's by `getattr(op, "ADDED_2_5", ())`); in
   `test_onepager_window.py` `_ADDED_ITEM_FIELDS` gains `*op.ADDED_2_5_ITEMS`. Each moves BY NAME; the 648-layout digest value itself
   must NOT change (it is 2.4.0's: if it does, STOP).
9. TWO DAY LENGTHS, SAID (REVISED [D2T-05], in part): in `build_compare_layout`, when any kept row carries a non-empty `slack` and
   `slack_day_note(doc)` is non-empty, append that sentence to the layout's `notes` (the page shows them under "Read with an
   assumption"; the slide face is unchanged). NUMBERS — the lead's model checks this (the sentence names both day lengths).

## OUT
Every painter, token, CSS, the oracle, the studio page, the archive. No new number: the slack values and the change are HELD.

## Red first — `tests/reports/test_onepager_progress_layout.py` (RED on the worktree before your edit: every name below is missing)
- `test_added_2_5_is_the_three_new_fields_of_both_placed_items_after_2_4s` — exact sets, in order, last.
- `test_a_schedule_with_nothing_new_to_draw_is_drawn_as_254ea1f9_drew_it` — the three digests of `$B/scratch/D2-plan/probes/
  sched_same.py` (Z1, Z2, Z3: layout less `ADDED_2_5`, pptx, pdf), copied as constants WITH the command that made them on the pristine
  copy. Red twin: a scratch copy where the progress entry is unconditional (as `proto_m1`: Z1 moves).
- `test_progress_x_is_the_percent_of_the_uncut_bar_clamped_to_what_is_drawn[…]` — 0, None, 1, 50, 99, 100, 150 (clamped: x AND
  `progress == 100.0`), a 3-pt bar,
  a milestone (None), a summary bar (its own percent), a window cutting the left (done part before the edge → None; partly → from the
  edge), the right, both. Expected values computed IN THE TEST from the slide's `t0`, `t1`, `x0`, `x1` (independent arithmetic).
- `test_the_compare_slide_shades_the_current_bar_only[…]` — ADDED shaded, REMOVED none, a ghost none, a current milestone none.
- `test_the_extras_follow_the_whole_label_in_selection_order_and_skip_empty_values` — bar with dates, milestone, a bar whose dates
  have no place; values with `S1<b>&"'` kept raw; a 122-character value wraps (lines) and nothing is cut.
- `test_a_field_not_selected_never_reaches_a_label` — a task carrying a value in an UNSELECTED field: no label holds it. LAW 1.
- `test_the_slack_run_reads_as_the_plan_says[…]` — target row `DS 0.00 d (target)`; change on `DS 2.00 d (was 1.00 d, +1.00 d)`;
  a zero change `+0.00 d`; a negative value with U+2212 and no ASCII hyphen anywhere; ADDED `DS v`; REMOVED ``; prior refusal `DS v`;
  two day lengths `DS v`; show off ``; change on, show off ``; a mixed pair ``; a summary target (no values) ``.
- `test_the_slack_legend_names_the_target_only_while_it_is_selected` — selected → its name; unflagged target → `Unique ID N`, and the
  unflagged task's sentinel name is in NO layout field (json dump grep). LAW 1.
- `test_the_legend_entries_show_only_with_something_to_explain[…]` — 0 % → no `progress`; any bar with a `progress_x` → one; a 30 %
  bar 3/2–3/27 under the window 3/16–4/30 (its done part wholly before the edge) → NO `progress` entry (RED on the prototype's
  predicate); the same on the Compare slide (a current bar under a window); no run → no `slack`. [D2T-01]
- `test_two_day_lengths_put_the_day_sentence_beside_the_slide` — the pair of `p_slack_cases.py`'s TWODAYS (current on `T.TEN`), show
  on: the layout's `notes` hold `slack_day_note(doc)`; show off: they do not. RED today (`TWODAYS slide notes []`). [D2T-05]
- `test_a_long_target_name_stays_on_the_slide[200|255|1000]` — a drawn target with a name of that length (the fixture of
  `$B/scratch/D2-revise/probes/p_longname.py`): `page_space_oracle.faults(layout)` holds no `off_slide`, the slack entry lies inside
  `0..W`, the 200/255 entries carry the name, the 1000 entry reads `Unique ID 4`; `legend_pt >= LEGEND_SIZES[-1]` in all three.
  RED on the prototype at 1000 (`off_slide`, `legend_pt 2.0`). [D2T-04, D2B-05]
- `test_a_change_of_slack_alone_changes_no_status` — REVISED [D2B-02]: the pair `_chain(3)` vs `_chain(3, target_day=9)`, target 4:
  rows 1–3 (dates EQUAL on both sides, slack moved `1.00 -> 2.00` …) are `unchanged` and raise no change flag; row 4 (its finish moved
  `2026-03-06 -> 2026-03-09`) is NOT asserted (`slack_alone.py` on 254ea1f9 → `row 4 slipped …`). This test passes on the unchanged
  tree (a pin, not a new behaviour): its teeth are the mutant below where `_status` reads slack.
- `test_a_restored_pair_lays_out_the_same_slide` — live vs `list_from_record` of the record: equal `compare_layout_json`.
- `test_the_layout_json_carries_progress_and_slack` — `layout_json` / `compare_layout_json` round trip.
Pins: MOVE BY NAME (item 8): `test_onepager_date_runs.py::test_added_2_4_is_exactly_what_both_placed_items_gained_after_their_last_
field`, `::test_the_layout_json_carries_the_new_keys_on_every_item`, `::test_switch_off_is_the_pinned_2_2_population` (strip only);
`test_onepager_window.py::test_without_a_window_the_slides_are_the_pristine_slides`, `::test_with_the_dates_at_the_bar_the_slides_move_
only_where_the_ruling_moves_them` (strip only). Each SEEN red on your change before the strip, green after (the planner's lines:
`3 failed, 89 passed, 1 skipped` / `2 failed, 13 passed` → `3 passed`, `15 passed`).
MUST HOLD: `tests/reports/test_record_2_2.py` (the tripwire), `tests/reports/test_onepager_schedule_tables.py`,
`tests/reports/test_schedule_slack.py`, `tests/reports/test_onepager_page_space.py` (whole population: one run),
`tests/reports/test_onepager_compare*.py`, `tests/reports/test_onepager_risks*.py`, `tests/reports/test_session_payload*.py`,
`tests/lodestar/test_lodestar_schedule_actions.py`, and every file `grep -rln "Placed\|CompareRow\|build_layout\|build_compare_
layout" tests` names that runs without a browser (list them in your notes; one at a time).

## Mutants (at most 4 — this brief raises the common cap by one, for [D2B-02])
`progress_x` over the DRAWN bar instead of the uncut one (the window cases red); the slack run with the ASCII `format_days` (the
negative-value case red); `slack_legend` taking the target's name whatever its selection (the LAW 1 case red); `_status` also
returning SLIPPED when a row's slack changed (`test_a_change_of_slack_alone_changes_no_status` red by name).

## Gate (after the common gate)
`python -m mypy src/`; your test file; the moved pins' two files (date_runs ≈ 2 min); the must-hold list; the 3.10 probe of
`progress_x`, `extras_text`, `slack_run`, `format_value_days`. Archive members changed: all four files — "REBUILD NEEDED".
Return as the common block says, plus: the Z1/Z2/Z3 lines as your test computed them, and the count of 648-population layouts whose
JSON gained a non-default `ADDED_2_5` value (must be 0: the population has no schedule data).
