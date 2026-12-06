# L6-attack — QC-3 attack on brief D2a-r2 / REVISION-D2a-L6 (sub-agent of the lead, session 9 / A175)

Model: NOT the lead's. Every line is TESTIMONY until the lead re-runs it. PLAN ONLY: no product code changed in M.
Trees (all `git -C $M archive 1807d003 src tests tools pyproject.toml lodestar`), under `S=$B/scratch/L6-attack`:
- `t` = H pristine (import proven: `…/scratch/L6-attack/t/src/schedule_forensics/__init__.py`).
- `m` = H + the brief's ITEM / ROW / RECORD parts typed verbatim (items 2 and 8: `OnePagerItem.stop`, `_stop_date`,
  `CompareRow.current_percent/current_stop` by keyword, `compare_json`, `VALUES_WIDTH = 12`, `"Stop"` header, `_values_row`
  12th cell, `_values_of` unpack + the three refusals, `schedule_from_record`) — `probes/apply_design.py`. mypy on the three files: clean.
- `m3` = m + the `progress` LEGEND entry in both `scene()`s through the brief's `done_through` (no Placed fields).
- `m2` = m + mutant "Stop read at every percent"; `w12` = H + ONLY a blank 12th record cell; `m4` = m3 with the 12th cell
  written only when a Stop is set. `v240` = `git archive bb33bd23 src` (2.4.0).
- MSPDI by the vendored MPXJ (`java -cp 'tools/mpxj/classes:tools/mpxj/lib/*' MpxjToMspdi`) of "Large Test File Leveled.mpp",
  "Hard_File_updated.mpp", "Hard_File_updated2.mpp" into `$S/xml/` (exit 0 each); the other four reused from `$B/scratch/L6-plan/xml/`.
Every python ran as `cd <tree> && PYTHONPATH=$PWD/src:$PWD/tests python -u …`; one pytest at a time, `-q -p no:cacheprovider`.
Probe outputs: `$S/probes/*.out`.

## Findings

### L6A-01 — BLOCKING — the Z1/Z2/Z3 export constants move under the brief's OWN item 8, at 0 % with no Stop anywhere
- Command: `cd $S/w12 && … python -u $B/scratch/L6-plan/probes/sched_zero.py` (w12 = H + only a BLANK 12th values cell).
- Printed: `Z1 timeline zero% layout f6ea4889558fa403 pptx 97c5794c3ec956c7 pdf d72a28b34a87f8b4`; `Z2 … layout
  83c54d04b71ef67a pptx 023f6cddd5853bee pdf b3f1e8d2daa0b039`; `Z3 … pptx 2b3177405c5455e5 pdf 4795984808f5e4b9`
  — against H's `pptx 78b4ba81b05128d6 pdf f6631152bf977a24` / `c6a929362ec820ae 982220c41b4022b3` / `71bf5f645bb1024f
  97ebc79a1ec1fb34`. The three LAYOUT digests hold. Same six on `m3` (`probes/sched_zero_m3.out`).
- Why: the pptx's custom XML part and the PDF's attachment embed the record; every values row gains a `""` cell.
- So `test_a_schedule_with_nothing_new_to_draw_is_drawn_as_the_stage_c_head_drew_it` with H's pptx/pdf constants is RED on the
  finished D2a by construction (the slide is the same; the bytes are not).
- Remedy (executed): write the 12th cell ONLY when a Stop is set (`*([] if item.stop is None else [item.stop.isoformat()])`;
  the reader already pads). On `m4`: `Z1 … pptx 78b4ba81b05128d6 pdf f6631152bf977a24`, Z2/Z3 = H's, bit for bit
  (`probes/sched_zero_m4.out`), AND the operator's test build (H) opens every Stop-free export of the new build:
  `t/ reads pptx Restored`, `pdf Restored`, `xlsx Restored` (`probes/cross_nostop_m4.out`) — without it H refuses the
  pptx and pdf of a Stop-free Timeline: `a values row of the record's list schedule is wider than eleven cells`
  (`probes/cross_nostop.out`). Else: pin Z's exports only after item 8, by name, with that reason.

### L6A-02 — GAP — a deck that lost its record loses every span SILENTLY (G27: what the deck lost is NAMED)
- Command: `cd $S/m && … python -u $S/probes/record_probe.py $S/rec_m $S/rec_H/record.json`.
- Printed: `pptx with record: Restored [('1', datetime.date(2026, 3, 4)), …]` but `pptx WITHOUT record: [('1', 40.0,
  None), …]` and its sentence `… what no shape carries is not restored: tasks the slide left off (…) and the risk register.
  Any extra fields were in the record this deck has lost, with the schedule's swimlane field, include flag and left-out
  tasks.` — no word of the shading. Under O3-B (percent × calendar) the fallback kept the spans; L6 makes them depend on a
  datum the alt text does not carry (`onepager_actions._facts`: `{"shape", "percent"}` only; `listed()` pads the 12th cell blank).
- `tests/reports/test_deck_fallback_schedule.py` stays `25 passed` on m and m3: no fixture of it stores a Stop, so nothing sees it.
- Remedy (needs files D2a does NOT own): either the alt-text facts gain `stop` (`web/onepager_actions.py::_facts`,
  `_compare_facts`, `listed`; `reports/pptx.py`'s item description — D2c), or the fallback sentence names the lost shading
  (`onepager_actions.py`; its words are pinned in `tests/reports/test_deck_fallback_schedule.py:381-407`, unowned).
  Plus a deck-fallback test with a `<Stop>` (red today by the silence).

### L6A-03 — GAP — the UID 4136 witness is not on "a Timeline of" the `_ssi()` CURRENT document
- Command: `cd $S/m && … python -u $S/probes/uid4136.py`.
- Printed: `CURRENT 4136 83.0 2023-09-05 2026-05-06 stop 2024-05-31 row 1515 of 2125`; `Timeline of the whole CURRENT doc:
  placed 40 4136 placed: False`; alone: `bar 115.31474103585657 922.4541832669323 x(stop) 338.23107569721117 x(start + 83%
  of days) 784.8924302788844`.
- Remedy: the test lays 4136 out ALONE (or in a window that holds it); and CURRENT (`_ssi()`'s second, the Leveled file) is
  83 %, finish 2026-05-06 — the brief's "not 80 % of its days" is the PRIOR's figure. The witness has teeth (446 pt apart).

### L6A-04 — NOTE (survived) — Stop IS reduced by the Finish rule
- Read: `_read_task` stores `text(standard.element)` for `_Standard("Stop", "Stop", "date")` (same `first`-child `text()` as
  `finish=_parse_datetime(text("Finish"))`); `_stored_dates` = `.date()`; `_parse_datetime` drops years < 1985 for both.
- Executed (`probes/uid24.out`, design copy): `389 task 67.0 … 2026-11-13 01:00:00 Stop '2026-11-12T17:00:00' -> 2026-11-12`;
  `267 task 99.0 2026-10-27 13:00:00 2026-10-29 11:12:00 Stop '2026-10-27T13:00:00' -> 2026-10-27` (Stop == Start: no span);
  `302 … 99.0 … Stop '2026-10-15T13:00:00'` = its Finish to the minute, likewise `385` (whole bar, no mark, no check — Q-L6-3).

### L6A-05 — NOTE (survived) — no real Stop lies outside [Start, Finish]; the design's x stays on the drawn bar
- Command: `python -I $S/probes/stop_census.py <7 MSPDI>` (ElementTree only — independent of the product reader).
- Printed: `ODD total 0` in all seven (datetime AND date level). In-progress TASKS with a Stop: 108 / 92 / 4 / 0 / 108
  (Leveled) / 1 (Hard_File_updated) / 0 (Hard_File_updated2); with Stop date == Start: 1/1/1/0/1/0/0; summaries in progress
  with Stop == Start: 25/32/8/5/25/3/3. No Stop at 00:00 in any file. => the clamp is never exercised by real data: its tests
  must synthesize (the brief's `test_a_stop_outside_the_tasks_dates_is_clamped` does).
- Command: `cd $S/m && … python -u $S/probes/real_through.py <24 h> <Large_Test_File>` (the brief's two functions typed
  verbatim; x from the layout's t0/t1/x0/x1; no window + two windows cutting both edges).
- Printed: `BAD 0 []` both files; LTF no window `('task','mid','floor bar, partial span') 3`; windowed `('task','mid','== x1') 90`;
  `('summary','mid','span < 0.5 pt') 5` (slivers: the painters' concern, D2b/D2c).

### L6A-06 — NOTE (survived) — a new LAST field breaks no positional construction
- Command: `python -I … probes/positional.py` (AST census of src + tests).
- Printed: `fields on H {'OnePagerItem': 12, 'CompareRow': 24, 'Placed': 35, 'PlacedCompare': 53}`; positional maxima
  OnePagerItem 10, CompareRow 24 (`onepager_compare.py:868`, the matched row — the brief puts the new fields BY KEYWORD there),
  Placed 18, PlacedCompare 33; star calls 4 (`fields()`-copy idioms, e.g. `test_pdf_export.py:239/588`, which carry new fields along).

### L6A-07 — NOTE (survived) — older records, Excel lists, 2.4.0
- An H-made record restores in the new build on every carrier, no refusal, no Stop: `pptx/pdf/xlsx Restored [('1', 40.0,
  None) …]` (`probes/cross_carrier.py`); JSON rows cut to eleven: `[('1', 40.0, None) …]`.
- Excel-list tripwire `tests/reports/test_record_2_2.py`: `22 passed` on m and on m3.
- 2.4.0 (`bb33bd23`): `2.4.0 REFUSED: PayloadError the record is format 4; this program reads formats 1 and 2`
  (`probes/v240.out`). The design adds a CELL, not a key: no unknown-key path arises.
- The test build (H) refuses every new export carrying a Stop on all three carriers (`… wider than eleven cells`) — Q-L6-4
  stands; and, without L6A-01's remedy, every new pptx/pdf export even with no Stop.

### L6A-08 — NOTE — L5's range check leaves forms no export writes
- Command: `cd $S/m && … python -u $S/probes/percent_nostop.py $S/rec_m/record.json` (a row with NO Stop).
- Printed: `'150'`, `'-5'`, `'1e3'`, `'100.0001'`, `'100.0000001'` → `REFUSED: … carry a percent complete outside 0 to 100`;
  but `'-0'` → `('3', -0.0)` restored, and `'-0.0'`, `'0.0'`, `'100.0'`, `'050'`, `'1e2'` restored. `_percent_text` writes
  only `"0"`, `"100"`, `"50"` for those. Precedent: slack `"-0.00"` is refused by name.
- (The first run of `record_probe.py` tampered the Stop-bearing row: `-0`, `0.0`, `100.0` were then refused by the STOP rule —
  a test that tampers that row proves nothing about the range rule.)
- Remedy: refuse a percent whose text is not `_percent_text(float(text))` ("… carry a percent complete no export writes"),
  or at least add `-0` to the parametrize; tamper a row WITHOUT a Stop.

### L6A-09 — NOTE — LAW 1 scope (the lead's model checks this)
- Command: `cd $S/m && … python -u $S/probes/prior_stop.py` → `prior values [['2', '1', '40', …, '2026-03-04'] …]`,
  `CompareRow fields with 'stop': ['current_stop']`. The record carries PRIOR's Stop, which no Compare slide draws, and the
  Stop of rows left off at capacity (they are `doc.items`). The revision's "a date … which the slide's span already shows"
  is false for both. Stop is a stored field the analyst never selected (unlike extras).
- Command: `… probes/leftout_stop.py` → a LEFT-OUT (unflagged) task's Stop `2026-03-19` found in `set()` of every layer of
  pptx/pdf/xlsx; positive control, the drawn task's `2026-03-04` found in `{'zip:customXml/item1.xml'}`, `{'pdf-inflated'}`,
  `{'zip:xl/worksheets/sheet6.xml'}`. Nothing of a left-out task leaks.
- Remedy: reword the Law-1 line to what is true; G10 ("the drawn rows, the selected fields' values and the slack values")
  gains a datum — the operator's to rule, as G26 was for percent/shape.

### L6A-10 — GAP — red-first teeth (QC-1: a check that cannot fail proves nothing)
- On H every new test fails by ImportError/AttributeError, never by its claim: each needs a named state where its claim is false.
- `test_stop_equal_to_finish_is_the_whole_bar_exactly`: on an uncut, unfloored bar `x_of(finish) == p.x1` bit for bit
  (REVISION A6: 6446/6446), so a build WITHOUT `through == finish → drawn[1]` passes those cases; only the one-day 3-pt bar
  and the window-cut bar carry teeth — say so in the test.
- Its "no Stop cell read at 100 %" cannot fail through the layout (`done_through` returns at `percent >= 100` before reading
  `stop`): assert `item.stop is None` on the item. The builder guard IS already pinned: mutant m2 (Stop read at every percent)
  → `FAILED …test_a_numbered_settings_series_of_ten_or_more_is_read_in_number_order[Hard_File_updated, 138]` with
  `… carry a Stop, but no percent complete between 0 and 100` (`2 failed, 92 passed`).
- `test_the_legend_and_the_span_are_one_computation` is vacuous unless a case has `0 < percent < 100` and NO Stop (the
  "legend when any item carries a percent" mutant): name that case.

### L6A-11 — NOTE — what the item/record/legend parts move (executed), and unowned places
- m (item/row/record): red only the two named pins — `test_session_payload_schedule.py::test_a_row_is_padded_to_its_width_
  and_a_longer_one_refused` (`1 failed, 93 passed`) and `test_onepager_schedule_model.py::test_an_excel_lists_document_and_
  items_are_what_they_were` (`1 failed, 5 passed`); green: record_2_2 22, session_payload 18, _uid 41, schedule_tables 15,
  deck_fallback_schedule 25, lodestar schedule 28 / _actions 44 / restore_api 15 / _card 24 / _page 539 / _words 110 /
  surface_uid 26 / bounds 12, onepager_compare 39 / _uid 44, web change_log_complete 12 (`probes/m_run*.out`).
- m3 (+ legend): schedule_shapes 8, legend_caption 31, pdf_export `2 failed, 40 passed` (the two `pdfdetach`, environment),
  pptx_roundtrip 73, window 15, page_space `111 passed in 63.10s`, date_runs `92 passed, 1 skipped in 125.19s` (the 648
  digest unmoved), lodestar schedule_page 539 / _words 110 / _actions 44 / _card 24 / restore_api 15 / surface_uid 26,
  session_payload_schedule `1 failed, 93 passed` (the named pin) (`probes/m3_run.out`).
- `compare_json` without `current_stop` (copy m5): `TypeError: Object of type date is not JSON serializable`, `FAILED
  …test_the_comparison_as_plain_data_dumps_whole_with_each_slack_a_float`, `1 failed, 14 passed` — REVISION A13 survives.
- Unowned: `web/onepager_actions.py` (imports `VALUES_WIDTH`, pads `VALUES_WIDTH - 4`: follows by itself; L6A-02 needs it),
  `reports/pptx.py` (L6A-02), `tests/reports/test_deck_fallback_schedule.py` (L6A-02's sentence), CONTRACT G10/G26/G44
  ("eleven"), `lodestar/LODESTAR.pyz` lockstep (expected red).

### L6A-12 — NOTE — D2b can recompute without a window field
`Layout` carries no window, but `left = max(start, t0)` is the brief's `left` in both cases (no window: `t0` = first of a
month ≤ every start; with one: `t0 = window[0]`, `plot_window`). With `Placed.stop` (Q-L6-1) the oracle has every input.

## UNVERIFIED
The painters/oracle under Stop; Compare with risks under a window; Python 3.10 runs (nothing built); the whole regression set
(only the files above); MS Project's own meaning of a Stop at the start of a day (none found at 00:00; 24 h file Stops at
13:00 etc.).
