# D2 map — PART `data` (id D2-map-data) — what the painters would READ

Tree: main tree `254ea1f9` (READ-ONLY; nothing written there). Python resolves `schedule_forensics` to
`/home/user/Schedule-Manipulation-Analysis-Tool-Experiment/src/schedule_forensics/__init__.py` (p1.py's first line).
Probes: `$B/scratch/D2-map-data/p1.py … p4.py` (B=/tmp/claude-0/s/422178489013/scratchpad/build). Each is run as
`cd /home/user/Schedule-Manipulation-Analysis-Tool-Experiment && timeout 90 python -u $B/scratch/D2-map-data/pN.py`.
p2-p4 import the hand-built MSPDI builders of `tests/reports/test_onepager_schedule_tables.py` (`_task`, `_mspdi`,
`_doc`, `_pair`, `_chain`, `_excel`) — read-only use. Every quoted output line below is what the probe printed.

## 1. Percent complete

- **Reader**: `reports/schedule_read.py::_read_task` reads `<PercentComplete>` through `_decimal`; not a number ->
  `ScheduleError` "...carries a percent complete that is not a number."; finite -> clamped `min(100.0, max(0.0, …))`;
  ABSENT -> `0.0`. Held as `SchedTask.percent: float` (never None).
  p3.py: `E4 percents [('1', 33.3), ('2', 100.0), ('3', 0.0)] record ['33.3', '100', '0']` (stored 33.3, 150, -5).
  p2.py (chain: 1=100, 2=50, 3=0, 4 stores NO PercentComplete):
  `uid 4 percent 0.0 shape task done False` — a task silent on percent reads 0.0, indistinguishable from "0 %".
- **Document**: `web/lodestar_schedule.py::document` sets `OnePagerItem.percent=task.percent` (every task kept by
  `select()` — summaries and milestones alike: the reader reads it uniformly; p3 E2: a summary item `('7','task',0.0,None)`).
  `OnePagerItem.percent: float | None = None` (`reports/onepager.py`): `None` = "the list says nothing" = every Excel item.
- **Excel list**: NO percent. `web/onepager.py::TEMPLATE_HEADER` =
  `('Swimlane Name', 'Unique ID', 'Task', 'Start', 'Finish', 'Complete')`; column F is a STATUS read by
  `reports/onepager.py::read_completion` -> `complete: bool`, the number discarded. p1.py:
  `read_completion '45%' (False, True)`, `'100%' (True, True)`, `'50' (False, False)`;
  `percent set on any excel item: False complete values: [False, True]`.
- **What reads percent today** (grep `\.percent\b` in src, outside the product's own pages): only
  `reports/onepager.py::item_done` (`it.percent >= 100 if it.percent is not None else it.complete` — the check, G8),
  `reports/session_payload.py::_values_row`/`_percent_text` (the record) and `web/onepager_actions.py` (a uid->percent
  text map). No table shows the NUMBER: drawers' complete column says yes/no (`lodestar_studio.py::_yes`),
  `onepager_tableset` has no complete column, Compare's is `current_complete` bool.
- **What reaches Layout today**: `build_layout(items, …)` receives the `OnePagerItem`s (percent inside them) — its only
  caller is `web/onepager.py::_onepager_layout` (twice: `doc.items`). `Placed` carries NO percent/progress field (p4:
  `F3 Placed fields extras/slack/percent: []`), only `done`, `done_x`, `done_r`. **Compare**: `build_compare_layout(doc:
  CompareDoc, …)` (only caller `web/onepager_compare.py::_onepager_compare_layout`) reads `CompareRow`s, which carry NO
  percent at all (p4: `F2 CompareRow fields with 'percent': []`) — only `current_complete`/`prior_complete` bools built
  from `item_done` in `compare_onepager_docs`. D2 must add a current-side percent to `CompareRow` (or a lookup) to shade
  the Compare slide.
- Legend precedent: `build_layout` adds `("done", complete_legend(...))` when `any(item_done(i) is not None …)`; for a
  schedule every item has a percent, so it shows on EVERY schedule slide (p4 F6: `('done', 'Complete')`; F5 Compare same).

## 2. The extra fields

- Selection: `FieldMapping.extras: tuple[str, ...]` (keys), at most `schedule_read.MAX_EXTRAS = 6` (a 7th refused in
  `FieldMapping` construction). `web/lodestar_schedule.py::_check` refuses an unknown key, a key chosen twice, and the
  four `TABLE_FIELDS` (`std:Unique ID`, `std:Name`, `std:Start`, `std:Finish`).
- Held: `OnePagerDoc.extra_fields: tuple[(key, label)]` in SELECTION order (labels once per document);
  `OnePagerItem.extras: tuple[(key, shown value)]` — every selected key, `""` where the task stores none. Values are
  `schedule_read.display()`: date `m/d/yy`, duration `1.88 d` (2 dp, ruling 14), elapsed `ed`, percent `45%`, cost
  `1,234.00`, flag `Yes`/`No`, text AS STORED — no truncation, no escaping.
  p2.py: `extra_fields (('ext:188743737', 'Stage (Text3)'), ('ext:188743734', 'Phase (Text2)'))` (selection order kept,
  not field order); `uid 1 extras [('ext:188743737', 'S1<b>&"\''), …]` (markup characters raw); `uid 2 extras
  [('ext:188743737', ''), ('ext:188743734', '')]` (empty); uid 3 value 122 chars kept whole.
- Labels a painter would need: `build_layout` gets items only — NO `extra_fields` parameter: the Timeline layout cannot
  write `<label>` today without a new argument. `CompareDoc.extra_fields` (the CURRENT document's selection) IS on the
  object `build_compare_layout` receives. Neither `Placed` nor `PlacedCompare` has an extras field (p4 F3/F3b `[]`).
- Tables today: `onepager_tableset` one `<label>` column per field, `None` (empty cell) where none;
  `compare_tableset`/`extras_headers` a "Prior <label>"/"Current <label>" pair per CURRENT field, prior's value only where
  the prior selects the same KEY (test `test_each_selected_field_is_a_prior_and_current_pair_matched_by_key`); drawers
  `lodestar_studio.py::_extras` and `_compare_rows.tail` write an em dash; drawer cells go through `_td` -> `_e` (escaped).
  CompareRow carries `prior_extras`/`current_extras` (each side's own pairs).

## 3. Driving slack

- Computed: `reports/schedule_slack.py::driving_slack(schedule, target_uid) -> SlackTable` (working MINUTES;
  `SlackTable.days(uid)` -> `Decimal` 2 dp ROUND_HALF_UP over `per_day` = `schedule.calendar.minutes_per_day`; target at 0).
  Refusals `SlackUnavailable.kind` in `unknown/summary/inactive/date/undated/lag/cycle/unsolved`.
- Held: `web/lodestar_schedule.py::_with_state` writes `SlackInfo(target, show_slack, show_change, target_name, per_day,
  refusal, notes)` on the doc and `OnePagerItem.slack_days` (Decimal, `_shown` maps -0.00 to `0.00`; `None` off the trace).
  Compare documents only (`document(pair=None)` for a Timeline: no state). Switches are INDEPENDENT (`switch()`):
  `show_change` may be True with `show_slack` False, and both may be on with no target.
- Unit: working days of the side's OWN project calendar, 2 dp. p2.py C: `cur uid 1 slack_days Decimal('2.00')`, `cur uid 4
  slack_days Decimal('0.00')` (target 4).
- Change: `reports/onepager_compare.py::_slack_change` = `delta_days(cur.slack_days, pri.slack_days)` (the SHOWN values),
  `None` unless `same_slack_day(prior, current)` (equal `per_day`); held as `CompareRow.slack_change_days`. ALREADY
  COMPUTED AND HELD. p2.py: `row uid 1 unchanged prior 1.00 cur 2.00 chg 1.00`; `row uid 4 slipped prior 0.00 cur 0.00
  chg 0.00`.
- Formatters (`reports/schedule_slack.py`): `format_days` (VALUE: 2 dp, ASCII minus, `0.00 d` never `-0.00 d`, pinned
  by `tests/reports/test_schedule_slack.py::test_days_are_the_products_minutes_to_days_and_format_days_writes_them_one_way`
  — "Seen red: … a Unicode minus"); `format_signed_days` (CHANGE: always `+`/U+2212, `+0.00 d`); `MINUS = "−"`.
  p2.py: `format_days(12) 12.00 d neg -3.50 d signed(-3) −3.00 d signed(0) +0.00 d signed(-0.001) +0.00 d`.
  The drawer's `web/lodestar_studio.py::_days` = `format_days(v).removesuffix(" d").replace("-", MINUS)` (U+2212 for a
  negative VALUE) and `_signed_days` = `format_signed_days(v).removesuffix(" d")`; both web-layer, em dash for None — a
  layout cannot import them. A painter/layout CAN call `format_days`/`format_signed_days` directly:
  `onepager_compare.py` already imports `schedule_slack` at run time (`from …schedule_slack import delta_days`);
  `onepager.py` imports `schedule_read` only under `TYPE_CHECKING` (reason UNVERIFIED). The JS painter cannot call
  Python: the run's TEXT must come from the layout. Negative slack values exist (SSI hard-file goldens "negatives
  included", `test_ssi_hard_file_8_hour_and_24_hour_every_row_within_a_hundredth`).
- Target row: its own `slack_days` is `0.00` (p2 C uid 4). Who is the target: `SlackInfo.target` (int) vs `it.uid` (str).
- Two day lengths: change `None` on every row, `slack_day_note` names both (test
  `test_across_two_day_lengths_the_change_is_missing_and_the_note_names_both`); each side's value in its OWN days.
- Target a SUMMARY: p3.py `E2 … target_name='Activity 7', per_day=480, refusal='summary'`, every item `slack_days None`
  (incl. the target's own row: no `0.00`).
- Target NOT DRAWN (unflagged): p3.py `E1 … target_name='', … refusal=''`, drawn rows valued
  `[('1', Decimal('0.00')), ('2', Decimal('0.00'))]`; page-only `ls.target_name(c)` -> `'SENTINEL-UNDRAWN-TARGET'`.
- Target NOT IN PRIOR: p2.py D: prior `refusal='unknown'`, `target_name=''`; rows `row 1 unchanged None 0.00 None` —
  matched rows with a current value and NO prior value, change `None`.
- REMOVED / ADDED: test `test_a_removed_row_shows_its_prior_slack_and_an_added_row_no_was` (REMOVED prior only; ADDED no was).
- Restore: slack is IN THE RECORD, not re-derived. `_slack_record` -> `{'target': 4, 'show': True, 'change': True, 'name':
  'Activity 4', 'day': 480, 'refusal': '', 'notes': []}`; `_values_row` cell 5 = `'2.00'` etc. p3.py E3:
  `restored: schedule None digest ''`, `equal items to live? True`, restored pair change `[('1', Decimal('1.00')), …]`
  (recomputed from shown values by `compare_onepager_docs`); `retarget` on a restored doc -> `Refused: The prior schedule
  is not held: …`.
- Layout cache: the key holds the docs (`web/onepager_compare.py::onepager_compare_layout`); p4.py `F1 docs equal after
  show flip? False | items equal? True` — a switch flip re-lays out.
- "Both lists schedules": `CompareDoc.said.schedule` (`words(...)`); p4.py `F4 said.schedule True mixed False has_slack
  True same_day True`; mixed pair `F9 mixed: said.mixed True has_slack True prior_slack None cur target 4` — tables keep
  slack columns (`has_slack`), the slide must draw none (D6).

## 4. G49 and Law 1

- "Drawn" is decided in `web/lodestar_schedule.py::_with_state`: `str(target) in {it.uid for it in doc.items}` — i.e.
  SELECTED by `select()`, NOT "placed on the slide": a target outside the date window or left OFF by capacity still has
  `target_name` set. Page-only name: `lodestar_schedule.py::target_name` (never for uid 0). Each side derives its OWN
  `target_name` (prior and current may differ: renamed, drawn on one side only).
- May leave on the slide: the selected fields' labels and values (G7; already leave in the record `rec["extras"]` and
  Excel headers); `SlackInfo.target_name`. Page-only (R-L1 (2)): left-out names, an undrawn target's name, the labels of
  the schedule's (unselected) fields.

## 5. Ruling 16 (delta basis) — NOT built, OUT of D2

- grep `delta basis|delta_basis|finish variance|ruling 16` in src/tests: no LODESTAR hit (only the product's own EVM pages).
- D6's sentences need NONE of it: D6's "change" is PRIOR->CURRENT slack, already computed (`_slack_change`,
  `CompareRow.slack_change_days`, p2 output above). Ruling 16's delta (Finish − a chosen date field, working days) is
  "in the tables and every export" (CONTRACT D5's last-but-one bullet); D6 is silent on whether it is drawn on the slide.

## 6. Record (format 4) and /api/state

- Record per schedule list (`session_payload.py::_list_record`): `derived, lane, include, extras [[key,label]], values
  [[row, uid, percent, shape, slack, v1..v6]] (VALUES_WIDTH 11, all strings), left_out`; Compare adds `slack`
  (`_slack_record`). p2.py: `record values [['2', '1', '100', 'task', '2.00', '', …], …]`.
- `/api/state` (`lodestar/server.py` -> `web/lodestar_studio.py::studio_state`) keys: page, path, kind, title, takeaway,
  sub, prov, banner, notices, hud, layout, linkable, links, history, canUndo, canRedo, undoLabel, redoLabel, marking,
  dataDate, dataDateChosen, window, scrub, loaded, reveal (+ regions). The painter's model is `layout` =
  `layout_json(Layout)` / `compare_layout_json(CompareLayout)` (`asdict`) — today with NO percent, extras or slack
  (p4 F3c `[] []`); the runs must be layout fields (`ADDED_2_5`, which does not exist yet: p4 `has ADDED_2_5 False`).

## UNVERIFIED
- Why `onepager.py` keeps `schedule_read` under TYPE_CHECKING (import-weight vs cycle vs a pin) — not looked up.
- Real-.mpp percent on summaries (rollup) — only hand-built MSPDI run.
- No probe of the PowerPoint/PDF/Excel exports' bytes; no browser.
