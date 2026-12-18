# REVISION-D2a-L6 — brief D2a under the lead's ruling L6 / O3-A (the finished part ends at the file's STORED Stop), L5 folded in

Reviser `L6-plan` (sub-agent of the lead, session 9 / A175), 2026-12-05 23:49Z – 2026-12-06 00:1xZ (`date -u`). Model: NOT the
lead's — every line below carries the command and the line it printed; the lead re-runs before use. PLAN ONLY: no product code.
Tree judged: H = `1807d003` (its src/tests/tools/lodestar = `ab48e3ec`'s: `git diff --stat ab48e3ec 1807d003 -- src tests tools
lodestar pyproject.toml` → empty), as `S=$B/scratch/L6-plan/t` (`git -C $M archive 1807d003 src tests tools pyproject.toml lodestar`;
import proven: `PYTHONPATH=$PWD/src:$PWD/tests python -c "import schedule_forensics as s; print(s.__file__)"` →
`…/scratch/L6-plan/t/src/schedule_forensics/__init__.py`). Probes (all NEW — the plan's `$B/scratch/D2-plan/…` and
`$B/scratch/D2-revise/…` are GONE): `$B/scratch/L6-plan/probes/*.py`, each run as `cd $S && PYTHONPATH=$PWD/src:$PWD/tests python
-u $B/scratch/L6-plan/probes/<probe>.py [args]`, outputs beside them (`*.out`). MSPDI made by the vendored MPXJ into
`$B/scratch/L6-plan/xml/`. Notes: `$B/notes/L6-plan.md`. The revised brief: `$B/plan9/briefs/D2a-r2.md` (stand-alone).

Builds for O1 = A, O2 = A, O3 = A (the lead's rulings; the operator has not answered) — the last section lists what changes otherwise.

**Amended 2026-12-06 ~00:20–00:45Z by `L6-fold`** (sub-agent of the lead, NOT the lead's model): the attack `L6-attack`
(`$B/notes/L6-attack.md`) was ruled finding by finding, each evidence line RE-RUN on `$B/scratch/L6-fold/` (own archive of
`1807d003`; import proven `…/scratch/L6-fold/t/src/schedule_forensics/__init__.py`); the accepted ones are folded below and in
the brief, each change marked `[L6A-nn]`; §5 holds the rulings table and what the lead must decide. Notes: `$B/notes/L6-fold.md`.

## 1. QC-3 — the anchors, found by name, and the premises attacked (executed on the unchanged copy)

| # | premise / anchor | check | printed | verdict |
|---|---|---|---|---|
| A1 | A schedule task's stored Stop reaches the product: `SchedTask.values` holds `("std:Stop", text as stored)` (catalogue `_Standard("Stop", "Stop", "date")`, key `f"std:{name}"`) | `stop_read.py $B/scratch/L6-plan/xml/*.xml` (product reader `read_mspdi`, `value(t, "std:Stop")`) | `UID (4136, 'task', 80.0, datetime(2023, 9, 5, 8, 0), datetime(2026, 5, 11, 17, 0), '2024-05-31T17:00:00', …, date(2024, 5, 31), date(2026, 5, 11))` | SURVIVED |
| A2 | "the SAME rule that reduces Finish": Finish = `_parse_datetime(text("Finish"))` (`schedule_read._read_task`) then `.date()` (`web/lodestar_schedule._stored_dates`); `values` stores `text(element)` (stripped, non-empty), so `_parse_datetime(value(task, "std:Stop") or None).date()` IS that rule | READ `_read_task` (`stored = text(standard.element)`; `finish=_parse_datetime(text("Finish"))`), `_stored_dates` (`return start.date(), finish.date()`); `hand_stop.py` | `uid 1 percent 40.0 Stop text '2026-03-04T17:00:00' -> date 2026-03-04 \| Finish rule 2026-03-13` | SURVIVED. `_parse_datetime` is PRIVATE to `schedule_read`; precedent for importing a private name across modules: `onepager_risks.py:53 … import _lane_key`, `lodestar_launch.py:25 … import _e` → no new owned file (schedule_read.py stays untouched) |
| A3 | Every in-progress task of a real file stores a Stop; 100 % tasks have Stop = Finish; Stop never lies outside the task's dates | `stop_read.py` (4 files) | LTF `('task', 'mid', 'stop') 108` = `inside 107` + `stop==start 1`; LTF2 `92` = `91 + 1`; 24 h `4` = `inside 1, stop==finish 2, stop==start 1`; Hard_File_updated3: no task in progress; NO `stop<start` / `stop>finish` line in any file; task 100 %: `stopdate==finishdate` 609/609, 634/634, 70/70, 32/32 | SURVIVED for tasks. FELL for SUMMARIES at 100 %: `('summary', '100', 'stopdate!=finishdate') 91` (of 117; LTF2 90/116; 24 h 19/20; HF3 7/7) → **100 % draws the whole bar from the PERCENT, never from Stop** (Stop is read only for 0 < % < 100) |
| A4 | The committed fixtures carry the case (no Java in the suite) | `ssi_stop.py` (the tables tests' `_ssi()` pair, `tests/fixtures/golden/ssi_uid152*/…mspdi.xml.gz`) | `items 2125 in progress 269 with a Stop 269`; `4136 80.0 2023-09-05 2026-05-11 Stop 2024-05-31T17:00:00 -> 2024-05-31` (leveled: `83.0 … 2026-05-06`, same Stop) | SURVIVED — the in-suite real-data witness |
| A5 | The hand-built fixtures (`test_onepager_schedule_tables._task`, and `TP1_Library_Progressed.xml`) carry NO Stop | READ `_task` (no `stop` parameter); `stop_read.py tests/fixtures/test_projects/TP1_Library_Progressed.xml` | `('task', 'mid', 'nostop') 3` | TRUE → under O3-A a 1–99 % task of such a file draws NO span. Tests add `<Stop>` by string insertion (`xml.replace("</Finish>", "</Finish><Stop>…</Stop>", 1)` — `hand_stop.py` reads it back); the builder file stays read-only |
| A6 | A bar's right end for finish `f` is `b = max(x_of(f), x_of(s) + 3)` (both packs: `xe = max(xe, xs + 3)`), cut by a window to `min(b, x1)` | `bar_end.py` (the seeded population, Timeline) | `uncut bars 6446` / `x1 == b and x0 == a (bitwise) 6446` / `mismatches 0 []`; `cut bars 1` | SURVIVED bit for bit → "Stop == Finish ⇒ progress_x == the bar's right end EXACTLY" is made true by RETURNING `drawn[1]` for that case, never by re-deriving it |
| A7 | D2a.md item 3: "compute every kept bar's `progress_x` ONCE in `scene()` — x depends only on dates and `t0`/`t1`/`x0`/`x1`, all known before packing" | `bar_end.py`; READ `onepager.py` `for gutter in GUTTERS:` (frame solver, after `scene()`), `draw`: `x0 = frame.gutter + CHART_GAP`; Compare the same (`onepager_compare.py:1926`) | `timeline layouts 324 distinct x0 [(112.0, 217), (129.0, 5), (146.0, 7), (163.0, 5), (180.0, 71), (197.0, 1), (214.0, 18)]` | **FELL**: `x0` is the GUTTER's, chosen after `scene()`; an absolute x cannot be computed there. → ONE COMPUTATION is made in DATES (§2.2): `done_through(…)` decides the legend in `scene()` and the span's existence in `draw()`; only `draw()` turns that date into x |
| A8 | The record carries no Stop and an older reader's width is 11 | READ `VALUES_WIDTH = 11`, `_values_row`, `_values_of`; `restore_range.py` | `values row 0 ['2', '1', '100', 'task', '', '1 d', '100%', 'P1', '1.1', '501', '2'] width 11`; `12th cell: a values row of the record's list schedule is wider than eleven cells` | TRUE → a 12th cell, LAST (§2.4) |
| A9 | L5: the restore range-checks nothing | `restore_range.py` | `percent '150': restored, item uid 1 percent 150.0`, `'-5': … -5.0`, `'1e3': … 1000.0`, `'100.0001': restored`; `'nan': REFUSED: the values of row 2 of the record's list schedule carry a percent complete that is not a number` | TRUE (L5 stands) |
| A10 | A LIVE item's percent is always in 0..100, so L5's refusal can never refuse a record an export wrote | READ `_read_task`: `percent = min(100.0, max(0.0, float(complete)))`; `hand_stop.py` | `uid 2 percent 100.0` (stored 150), `uid 3 percent 0.0` (stored -5) | SURVIVED |
| A11 | Which program reads a record carrying the new cell | `git show bb33bd23:…/session_payload.py` (2.4.0) and `ab48e3ec` | 2.4.0: `FORMATS = (1, 2)` → a format-4 record is refused by name whatever its cells (unchanged); the operator's TEST BUILD (`ab48e3ec`): `VALUES_WIDTH = 11` → it refuses EVERY 2.5 schedule record written after D2a (JSON rows are written full width: 12) with "… wider than eleven cells" | consequence, not a blocker (format 4 is unreleased) — the lead tells the operator: records saved from the test build open in the new build (no Stop → no span); records from the new build do NOT open in the test build |
| A12 | The Excel carrier holds a 12-cell values row | READ `onepager_actions.RESTORE_COLUMNS = 13` ("the links sheet is the widest, 13"); `_schedule_from_sheets` passes each row's cells on unchanged | — | SURVIVED (no change to `onepager_actions.py`) |
| A13 | `CompareRow` gains a DATE: everything that serializes it must convert it | READ `compare_json`: `asdict(doc)`, converts only `prior_start…current_finish`; `test_onepager_schedule_tables.py::test_the_comparison_as_plain_data_dumps_whole_with_each_slack_a_float` runs `json.dumps(oc.compare_json(…))` over the `_ssi()` pair — 269 in-progress items with a Stop (A4) | — | a builder who forgets `current_stop` in `compare_json` turns that test red (`TypeError`) → `compare_json` converts it (item 2) |
| A14 | Pins on the item's field list | `grep -rn "fields(OnePagerItem\|NEW_ITEM" tests` | `test_onepager_schedule_model.py:66 NEW_ITEM = {"percent": None, "shape": "", "extras": (), "slack_days": None}`, `:196 assert [f.name for f in dataclasses.fields(OnePagerItem)] == [*ITEM_2_4, *NEW_ITEM]` | MOVES by name (`stop` added LAST, default `None`: the repr `_repr_since_2_4` prints it only when set — an Excel list's item prints as it did) |
| A15 | `OnePagerItem(` sites for a schedule | `grep -rn "OnePagerItem(" src` | `lodestar_schedule.py:208` (the builder), `session_payload.py:564` (`_positional`: base items; `schedule_from_record` then `replace(it, percent=…, shape=…, extras=…, slack_days=…)`), `onepager.py:1340` (Excel parser), `:3463` (a risk's synthetic item) | two sites set `stop`: the builder and `schedule_from_record`'s `replace` |
| A16 | Positional `CompareRow(` | `grep -rn "CompareRow(" src` | `onepager_compare.py:805` (`from_current`), `:828` (`from_prior`), `:868` (the matched row, positional to `cur.extras`), `:1675` (a risk's synthetic row) | new fields go LAST with defaults; the matched row passes them BY KEYWORD |
| A17 | The two pins' files and the population digest today | `pytest tests/reports/test_onepager_date_runs.py` / `…_window.py` / `test_record_2_2.py` / `test_session_payload_schedule.py` (one at a time, `-q -p no:cacheprovider`) | `92 passed, 1 skipped in 114.91s`; `15 passed in 0.32s`; `22 passed in 2.45s`; `94 passed in 2.43s`; 648 digest: `test_onepager_date_runs.py::test_switch_off_is_the_pinned_2_2_population`, `SWITCH_OFF_POPULATION_SHA256 = "e20e78d622b7104c267a5158a81ad0d40f66dfa8b60ce5e0ecc6115910a01681"` (line 1731) | recorded (the plan's `3 failed, 89 passed, 1 skipped` on its proto = 92 + 1: consistent) |
| A18 | `build_layout` / `build_compare_layout` callers | `grep -rn "build_layout(\|build_compare_layout(" src --include=*.py` | `web/onepager.py:247`, `:256`; `web/onepager_compare.py:243` | SURVIVED (D2a.md item 4 stands) |
| A20 | §2.2's two functions, typed in a probe (no product change), behave as claimed on H's own placements | `proto_through.py` (hand schedule with stored Stops; no window, then window 3/16–4/30) | `uid 3  60.0% stop 2026-03-06 through 2026-03-06 bar 138.839..246.194 progress_x 246.19354838709677 … ==x1 True`; `uid 4 100.0% stop None … ==x1 True`; `uid 2  40.0% stop 2026-03-04 … progress_x 192.51612903225805 in(x0,x1] True`; `uid 5  50.0% stop None through None … progress_x None`; `uid 6  20.0% stop 2026-03-16 through None` (Stop == start); `uid 7  50.0% stop 2026-03-03 … bar 165.677..168.677 … ==x1 True` (one-day 3-pt bar, Stop on its day: whole bar); windowed: `uid 1  30.0% stop 2026-03-10 through None bar 112.000..310.957 progress_x None` | SURVIVED (a prototype — the builder's tests decide) |
| A19 | The plan's pristine digests Z1/Z2/Z3 (`254ea1f9`, probe `sched_same.py`) still hold | the probe is GONE; `git diff --stat 254ea1f9 ab48e3ec -- src` | `onepager.py \| 30 …`, `lodestar_studio.py \| 36 …`, `lodestar_studio.css \| 7 …` | STALE → re-made on H by a NEW probe (§2.6) |

The ODD ROWS the rule draws (for the lead, all as the file says — Law 2): 24 h file UID 267 at 99 % with Stop == its start
(`'2026-10-27T13:00:00'` = Start) → NO span; 2 in-progress 24 h tasks whose Stop date is their Finish date → the WHOLE bar shaded, no
mark, no check (`hand_stop.py` shows the same for a Stop at 08:00 on the finish day: `uid 4 percent 50.0 Stop text
'2026-03-06T08:00:00' -> date 2026-03-06 | Finish rule 2026-03-06`); in-progress summaries with Stop == start → no span (LTF 25 of 162).

## 2. The design delta (against D2-PLAN.md b.2, b.4–b.6 and brief D2a)

### 2.1 The item and the rows carry the stored Stop
- `reports/onepager.py::OnePagerItem` gains, LAST: `stop: dt.date | None = None` — the task's STORED Stop reduced by the Finish
  rule; set ONLY when `0 < percent < 100` (Excel lists, 0 %, 100 %, and a file with no Stop: `None`). Docstring: "what a
  SCHEDULE's task adds" list gains it. `_ITEM_FIELDS_2_4` unchanged (the repr prints `stop` only when set).
- `web/lodestar_schedule.py`: beside `_stored_dates`, `def _stop_date(task: SchedTask) -> dt.date | None: parsed =
  _parse_datetime(value(task, "std:Stop") or None); return None if parsed is None else parsed.date()` (import `_parse_datetime`
  from `schedule_read`); the builder passes `stop=_stop_date(task) if 0 < task.percent < 100 else None`.
- `reports/onepager_compare.py::CompareRow` gains, LAST, after D2a's `current_percent: float | None = None`: `current_stop:
  dt.date | None = None` — the CURRENT item's `stop`; set in `from_current` and the matched row (by keyword:
  `current_percent=cur.percent, current_stop=cur.stop`); `compare_json` adds `"current_stop"` to its ISO conversions (A13).

### 2.2 ONE COMPUTATION, in dates (replaces b.2's `progress_x(a, b, drawn, percent)`; A7 fell) — NUMBERS — the lead's model checks this
```
def done_through(start, finish, milestone, percent, stop, window) -> dt.date | None:
    if milestone or percent is None or percent <= 0:          # a milestone, an Excel list, 0 %: nothing
        return None
    if window is not None and not overlaps(start, finish, window):
        return None                                           # (Compare: the current bar is not drawn)
    if percent >= 100:
        return finish                                         # complete: the whole bar (A3: never from Stop)
    if stop is None:
        return None                                           # LAW 2: no Stop stored -> no span, never a guess
    end = min(max(stop, start), finish)                       # clamped to the bar's UNCUT dates
    if end == finish:
        return finish                                         # Stop == Finish: the whole bar
    left = start if window is None else max(start, window[0])
    return end if end > left else None                        # at or before the DRAWN left end: nothing

def progress_x(through, finish, x_through, drawn) -> float | None:
    if through is None:
        return None
    if through == finish:
        return drawn[1]                                       # EXACTLY the bar's drawn right end (A6)
    return min(x_through, drawn[1])                           # x_through = x_of(through, x0); a window may cut the right
```
- Timeline: `scene()` decides the legend entry `progress` from `any(done_through(it.start, it.finish, it.milestone, it.percent,
  it.stop, window) is not None for it in shown)` (kept items, risks excluded — `seq`'s risks are synthetic items with `percent
  None`); `draw()` calls the SAME function on the SAME item and window, then `progress_x(through, it.finish, x_of(through, x0),
  (p.x0, p.x1))`. Compare: one helper `current_through(r, window) = None if r.current_start is None or r.current_finish is None
  else done_through(r.current_start, r.current_finish, bool(r.current_milestone), r.current_percent, r.current_stop, window)`, used
  by `scene()` over `seq` (synthetic risk rows: `current_percent None`) and by `draw()` for the row's `pk.cur`.
- Why exact (proved by reading, then by tests in the brief): `progress_x` is `None` iff `through` is `None` (same function, same
  inputs in both calls). When not `None` it lies in `(drawn[0], drawn[1]]`: `through > left` ⇒ `x_of(through) > x_of(left) =
  max(a, x0) ≥ drawn[0]` (a window's 3-pt relocation only moves `drawn[0]` LEFT: `(xe − 3, xe)` with `xe − 3 < xs`); `min(…,
  drawn[1])` caps it. Stop == Finish (and 100 %) ⇒ `drawn[1]`, bit for bit. A 3-pt floored bar: `x_of(through) < x_of(f) ≤ b`.
- `Placed.progress = min(100.0, percent)` iff `progress_x is not None` (L4). A bar ending its finished part at `drawn[1]` while
  `percent < 100` (Stop == Finish, or the window cut the right end) draws NO mark (`progress_x < x1` fails) and no check.

### 2.3 The layout carries the Stop it used (so the oracle can recompute — D2b)
`ADDED_2_5_ITEMS = ("progress", "progress_x", "slack", "stop")` — `Placed` / `PlacedCompare` gain, LAST, `stop: str = ""`: the ISO
date of the item's stored Stop (Compare: CURRENT's) on a bar that carries one, else `""`. Painters ignore it. THIS IS A CHANGE TO
"THE NAMES THE PLAN FIXES" (Q-L6-1 below): without it the oracle cannot recompute `progress_x` from the layout (it knows dates and
`progress`, not the Stop) and D2b's `progress_x` rule degrades to a bounds check.

### 2.4 The record's new optional cell, and L5 — `reports/session_payload.py` (LAW 1 — the lead's model checks this)
- `VALUES_WIDTH = 12`; `VALUES_HEADERS` gains `"Stop"` LAST (after `Value 6`); comments/docstrings "eleven" → "twelve".
- `_values_row`: a 12th cell, `"" if item.stop is None else item.stop.isoformat()`. LAST, so every older position stands.
  **[L6A-01] REPLACED:** the 12th cell is written ONLY on a row that carries a Stop (`*([] if item.stop is None else
  [item.stop.isoformat()])`); a Stop-free row stays ELEVEN cells. A blank 12th cell on every row moved the EXPORT digests of
  the 0 % schedule (§2.6's own Z constants): `w12` (H + only a blank 12th cell) printed `Z1 … pptx 97c5794c3ec956c7 pdf
  d72a28b34a87f8b4`, `Z2 … pptx 023f6cddd5853bee pdf b3f1e8d2daa0b039`, `Z3 … pptx 2b3177405c5455e5 pdf 4795984808f5e4b9`
  (layouts unmoved); `m4` (the rule) printed all six of H's. And the test build (H) restores m4's Stop-free pptx/pdf/xlsx
  (`t/ reads pptx Restored`, `pdf Restored`, `xlsx Restored`) but refuses m's pptx/pdf (`… wider than eleven cells`).
  Consequence: `test_a_row_is_padded_to_its_width_and_a_longer_one_refused` must pad its row to `VALUES_WIDTH + 1`, not append
  one cell (on m4 one appended cell is a legal twelve: `Restored(…)`; with the extend: `94 passed`; same test on H: `1 failed,
  93 passed`).
- `_values_of`: unpack `row_text, uid, percent_text, shape, days_text, *shown, stop_text` — **TRAP**: bumping the width alone puts
  the Stop into `shown`, and `any(shown[len(extras):])` then refuses every in-progress row as "a value with no field". Then, by name,
  in the wording of the restore's other refusals (`said = f"the values of row {row} of {where}"`):
  `f"{said} carry a percent complete outside 0 to 100"` when `not 0 <= percent <= 100` (L5, right after the isfinite check);
  **[L6A-08] ADDED:** `f"{said} carry a percent complete no export writes"` when `_percent_text(percent) != percent_text`
  (`m4c`: `-0`, `-0.0`, `0.0`, `100.0`, `050`, `1e2`, `5e-1` refused by it; every live form restores on all carriers);
  `f"{said} carry a Stop that is not yyyy-mm-dd"` when `stop_text` is set and `_iso(stop_text) is None`;
  `f"{said} carry a Stop, but no percent complete between 0 and 100"` when set and not `0 < percent < 100` (no export writes it).
  No check of Stop against the row's dates (A3: the layout clamps; a check here could refuse a record the export wrote).
- `schedule_from_record`: the 5-tuple adds `stop`; `replace(it, …, stop=stop)`.
- AN OLDER RECORD (the test build's, eleven cells): padded to twelve, `stop_text == ""` → `stop None` → no span (Law 2: the record
  does not say), no refusal. The Excel carrier drops a trailing blank cell, so a row with no Stop comes back ≤ 11 wide: padded, the
  same. 2.4.0 never reads format 4 (A11).
- LAW 1: the record (and the Excel export's visible "Schedule (restore)" sheet) now carries each in-progress drawn task's Stop
  DATE — a date of a drawn row, the class of its Start/Finish, which the slide's span already shows.
  **[L6A-09] THE LINE ABOVE IS FALSE — REPLACED:** the record carries the Stop of EVERY in-progress task of each document's
  list, drawn or not: PRIOR's (`prior_stop.py` on m4: `prior values [['2', '1', '40', …, '2026-03-04'] …]`; no Compare slide
  draws PRIOR's span) and the rows left off at capacity (`capacity_stop.py` on m4c: `items 120 placed 115 values rows 120 rows of
  unplaced tasks 5 with a Stop 5`) — the same rows whose percent/shape the record already carries (G26). Nothing of a task
  outside the list (`leftout_stop.py`: `left-out task's Stop 2026-03-19 found in set()` on pptx/pdf/xlsx; positive control found).
  A Stop is a stored field the analyst never selected (unlike extras): the lead rules (§5 D-3). CONTRACT G10/G26/G44 say
  "eleven cells"/"the values" — the lead's documents need the amendment.

### 2.5 Unchanged by L6
`extras_text` (b.4), the slack run (b.6), `format_value_days`, `slack_legend` + L3, the day-length sentence (D2T-05), the legend
predicate's ONE computation (now `done_through`), `settle_capacity` (O2-A), `PROGRESS_LEGEND = "Shaded: % complete"` (O1-A).
D6's literal "a legend entry 'Shaded: % complete' when any item carries a percent" stays REVISED [D2T-01] (only with something shaded).

### 2.6 The stale items
- The probes are gone; every line above is from `$B/scratch/L6-plan/probes/`.
- THE PRISTINE DIGESTS, on H, by `sched_zero.py` (re-created; uses only names on `1807d003`; strips `ADDED_2_5` if present; run
  twice → identical): `Z1 timeline zero% layout f6ea4889558fa403 pptx 78b4ba81b05128d6 pdf f6631152bf977a24`; `Z2 compare
  no-target layout 83c54d04b71ef67a pptx c6a929362ec820ae pdf 982220c41b4022b3`; `Z3 compare target-4 show-off layout
  83c54d04b71ef67a pptx 71bf5f645bb1024f pdf 97ebc79a1ec1fb34` (Z3's exports differ from Z2's: the record carries the target).
  Teeth on H: a scratch copy with the legend word "Milestone (dates)" → `Z1 … layout fa47cd719f0c2b33 pptx 6e42aad7f2beeef4 pdf
  0b1d9f7df491b985`. The builder copies the probe's fixture and digest code into the test, the constants WITH the command.
- The test name `…_is_drawn_as_254ea1f9_drew_it` becomes `test_a_schedule_with_nothing_new_to_draw_is_drawn_as_the_stage_c_head_drew_it`
  (docstring: "stage C's head, `1807d003` — the code of `ab48e3ec`").

## 3. Questions for the lead (each with my default; the brief builds the default)
- Q-L6-1 `stop` joins `ADDED_2_5_ITEMS` (a 4th layout field, §2.3) — default YES; D2b's brief must then recompute from it.
- Q-L6-2 the briefs D2b, D2c, D2p, D2t build fixtures "percents 0/1/50/99/100" from the hand builders, which store NO Stop (A5):
  under O3-A those 1–99 % bars draw nothing. Their fixtures must add `<Stop>` (D2b's oracle rule too) — the lead revises them.
- Q-L6-3 a task in progress whose Stop date is its Finish date (24 h file: 2) draws the whole bar shaded with no mark and no check
  — default: as the file says (Law 2), named in the tests.
- Q-L6-4 the operator's test build cannot open a record written after D2a (A11) — default: say so to the operator, no shim.
  **[L6A-01/07] NARROWED:** after [L6A-01] the test build opens every new export with NO Stop (pptx/pdf/xlsx `Restored`); it
  refuses one that carries a Stop, on all three carriers (`cross_carrier.py`: `… wider than eleven cells`).

## 4. UNVERIFIED
Painters, renders, the oracle (D2b's rule under Stop); MS Project's own meaning of a Stop at the START of a day (the date rule reads
`3/6 08:00` as 3/6 — the bar's own convention, `x_of(finish)` is the start of the finish day, A6); Stop in a Primavera / non-MS
Project MSPDI (only MPXJ-made and the committed SSI exports were read); the whole regression set (only the four files of A17 ran);
the Python 3.10 run of the new functions (none exists yet: the builder's gate).

## IF THE OPERATOR ANSWERS OTHERWISE
- **[L6A] under O3-B:** [L6A-01], [L6A-02] (item 9a, and with it the ownership of `web/onepager_actions.py` and
  `tests/reports/test_deck_fallback_schedule.py`), [L6A-03], [L6A-09], [L6A-F1] and the Stop parts of [L6A-10] fall with the
  Stop; [L6A-08] (the "no export writes" refusal) STAYS with L5; the width pin does not move at all.
- **O3-B (percent × calendar length):** revert §2.1, §2.3 and the Stop parts of §2.4: no `OnePagerItem.stop`, no
  `CompareRow.current_stop`, no `Placed.stop` (ADDED_2_5_ITEMS back to three), no 12th record cell (`VALUES_WIDTH` stays 11), no
  `lodestar_schedule.py` change, `test_onepager_schedule_model.py` and `test_session_payload_schedule.py`'s width pin do not move;
  `done_through`'s `0 < percent < 100` branch becomes the calendar point `start + (finish − start) · p/100` as a FRACTION (days, a
  float) and `progress_x` maps it as b.2 did (`a + p/100 · (b − a)`), the visibility test still in dates (`fraction > (left −
  start).days`) — but with a 3-pt floored bar cut at a window's left edge the x test and the date test can disagree (A7: `x0` is
  not known in `scene()`): name that corner in a test or accept it. L5 STAYS (it is independent of O3; `session_payload.py` stays
  owned for it alone). The red-first tests "Stop …", "no Stop → no span", the record-Stop tests and the mutants "calendar guess where
  no Stop" / "Stop read as Start" are dropped; the plan's b.2 tests (0/None/1/50/99/100/150, 3-pt bar, window cases) come back.
- **O1-B (shading without the mark):** no D2a line changes (the mark is the painters' — D2b/D2c/D2p/D2t drop it).
- **O1-C (no shading, MS Project's progress line):** D2a: `PROGRESS_LEGEND` changes its words (e.g. `"Line: % complete"` — the
  operator's), and the legend glyph note; `progress_x` still says where the line ends. Painters redraw (not D2a).
- **O2-B (extras yield before a row is left off):** D2a item 4 no longer folds the extras into `label` unconditionally: `pack()`
  takes a switch `with_extras`, and `settle_capacity` gains a step — after the chips and before `left_off` — that lays out again with
  `with_extras=False` (all items, or from the last row upward: the operator's choice), the notes naming the items that lost their
  fields; the test `test_the_extras_follow_the_whole_label…` gains a crowded case. O2-A (the build) leaves `settle_capacity` as it is.

## 5. The attack L6A, ruled (`L6-fold`, 2026-12-06 ~00:20–00:45Z; every line RE-RUN on `$B/scratch/L6-fold/`)
Copies (each a `git -C $M archive 1807d003 src tests tools pyproject.toml lodestar`): `t` = H; `m` = H + `$B/scratch/L6-attack/
probes/apply_design.py` (the brief's items 2 and 8 as typed — NOTE: that script does NOT add the matched row's two keywords; the
attack's own `m` on disk had them added by hand); `w12` = H + only a blank 12th values cell (width 12); `m4` = m with the 12th cell
only when a Stop is set; `m4p` = m4 + the width pin padded to `VALUES_WIDTH + 1`; `m4c` = m4p + the "no export writes" check + the
matched row's keywords; `m2` = m4 with the Stop read at every percent; `m5` = m4 + the matched keywords − `compare_json`'s
`current_stop`; `m6` = m4c + item 9a's sentences. MSPDI: the 24 h file re-made by me with the vendored MPXJ (`exit 0`; differs from
`$B/scratch/L6-plan/xml/` only in `<CurrentDate>`); the other six reused from `$B/scratch/L6-plan/xml/` and `$B/scratch/L6-attack/xml/`.
Probes and outputs: `$B/scratch/L6-fold/probes/`.

| id | attack's class | ruling | the line MY run printed | folded as |
|---|---|---|---|---|
| L6A-01 | BLOCKING | ACCEPTED | `w12`/`m`: `Z1 … pptx 97c5794c3ec956c7 pdf d72a28b34a87f8b4` (H `78b4ba81b05128d6`/`f6631152bf977a24`), Z2/Z3 likewise, layouts held; `m4`: all six = H; H reads m's pptx/pdf: `… wider than eleven cells`, m4's: `Restored` ×3; `m4c` Z = H | brief item 8, item 10 (width pin: pad to `VALUES_WIDTH + 1`), Z test's second red twin; §2.4 |
| L6A-02 | GAP | ACCEPTED | `m4`: `pptx WITHOUT record: [('1', 40.0, None), …]`; sentence `… Any extra fields were in the record this deck has lost, with the schedule's swimlane field, include flag and left-out tasks.` — no word of shading; `m6` (sentences name the Stops): `4 failed, 21 passed`, the four named | brief item 9a, OWNED gains `web/onepager_actions.py` (`_from_shapes` only) + `tests/reports/test_deck_fallback_schedule.py`; new red-first test; alt text unchanged (D-1) |
| L6A-03 | GAP | ACCEPTED | `CURRENT 4136 83.0 2023-09-05 2026-05-06 stop 2024-05-31 row 1515 of 2125`; `placed 40 4136 placed: False`; alone `x(stop) 338.23107569721117`, 83 % point `784.8924302788844`; PRIOR `80.0 … 2026-05-11 stop 2024-05-31` | brief red-first UID 4136 witness (alone; 80 % PRIOR / 83 % CURRENT) |
| L6A-04 | NOTE | ACCEPTED (held) | my MPXJ: `267 task 99.0 … Stop '2026-10-27T13:00:00' -> 2026-10-27` (= start), `302 … Stop '2026-10-15T13:00:00' -> 2026-10-15` and `385 … '2026-10-18T22:24:00' -> 2026-10-18` (= finish), `389 67.0 … -> 2026-11-12` | none (Q-L6-3 stands) |
| L6A-05 | NOTE | ACCEPTED (held) | `stop_census.py` ×7: `ODD total 0` each; `real_through.py` (24 h + Large Test File, 3 windows): `BAD 0 []` both | none (clamp tests synthesize, as the brief says) |
| L6A-06 | NOTE | ACCEPTED (held) | `fields on H {'OnePagerItem': 12, 'CompareRow': 24, 'Placed': 35, 'PlacedCompare': 53}`; all-positional `onepager_compare.py:868 CompareRow 24` only | none (brief already keywords the matched row) |
| L6A-07 | NOTE | ACCEPTED (held) | H's record in m4: `[('1', 40.0, None), …]` on pptx/pdf/xlsx and JSON; `test_record_2_2.py` on m4 `22 passed`; 2.4.0: `PayloadError the record is format 4; this program reads formats 1 and 2`; H reads m4's Stop-bearing exports: refused ×3 | Q-L6-4 narrowed (§3) |
| L6A-08 | NOTE | ACCEPTED | m4 (row with no Stop): `'-0' … -0.0`, `'0.0'`, `'100.0'`, `'050'`, `'1e2'`, `'5e-1'` restored; m4c: all seven `… carry a percent complete no export writes`; live `37.5`, `33.333333333333336`, `0.30000000000000004`, `1e-07`, `99.99999999999999` restore on pptx/pdf/xlsx; m4c suites: sps `94`, deck_fallback `25`, record_2_2 `22`, sp `18`, sp_uid `41`, restore_api `15`, schedule_actions `44`, tables `15` passed | brief item 8 (the refusal) + two red-first tests on a Stop-free row; §2.4 |
| L6A-09 | NOTE (Law 1) | ACCEPTED | `prior values [['2', '1', '40', 'task', …, '2026-03-04'] …]`; `capacity_stop.py`: `items 120 placed 115 values rows 120 rows of unplaced tasks 5 with a Stop 5`; `leftout_stop.py`: `left-out task's Stop 2026-03-19 found in set()` ×3, drawn task's found in each carrier | §2.4's Law-1 line replaced; brief item 8's Law-1 paragraph; D-3 |
| L6A-10 | GAP | ACCEPTED | `bar_end.py` on t: `uncut bars 6446 / x1 == b and x0 == a (bitwise) 6446`; `proto_nobranch.py` (no Stop==Finish branch): one-day bar `progress_x 165.67741935483872` (its left; x1 `168.677`), uncut bars still `==x1 True`; `m2`: `FAILED …test_a_numbered_settings_series_of_ten_or_more_is_read_in_number_order[Hard_File_updated, 138]` | brief: teeth named in the Stop==Finish test, item-level assert at 100 %, the no-Stop legend case |
| L6A-11 | NOTE | ACCEPTED IN PART | the "two named pins only" claim re-run on m4c (a superset design; 18 files, the first nine before the matched keywords were added, tables and the last nine after): red only `test_onepager_schedule_model.py::test_an_excel_lists_document_and_items_are_what_they_were` (the width pin fixed per L6A-01); compare_json: `m5`: `TypeError … not JSON serializable`, `1 failed, 14 passed` — BUT only with the matched row's keywords: `m` minus the conversion (apply_design alone) stays `15 passed` → new finding L6A-F1 | L6A-F1 |
| L6A-12 | NOTE | ACCEPTED (for D2b, not D2a) | read: `plot_window` without a window returns `_first_of_month(min(lo, today))`, `lo = min(drawn_dates(i)[0] …)`, and `drawn_dates` of a bar is `(start, finish)` → `max(start, t0) == start`; with a window `t0 = window[0]` | none in D2a; the lead's D2b revision |
| L6A-F1 | (mine) GAP | — | `m` (no matched keywords) − conversion: tables `15 passed`; `m5` (keywords) − conversion: `1 failed, 14 passed` `TypeError` → no test on H sees the matched row's `current_stop` | brief item 2 note; Compare tests pin a MATCHED row and its ISO `current_stop` |

Counts: ACCEPTED 11 (of which held notes 5, one for D2b), ACCEPTED IN PART 1 (L6A-11), REFUTED 0; one finding of my own (L6A-F1).

### WHAT THE LEAD MUST DECIDE (each with my default; the brief builds the default)
- **D-1 [L6A-02]** how the deck that lost its record treats the Stop: (a) NAME the lost Stop dates in `_from_shapes`'s schedule
  sentences — the brief's build; D2a then owns `web/onepager_actions.py` (that function only) and
  `tests/reports/test_deck_fallback_schedule.py` (four `SAID_*` pins + one test); or (b) carry `stop` in the item alt text
  (`_facts` / `_compare_facts` / `listed()`), restoring the spans — a LAW-1 widening of G27 ("shape and percent") and stale
  docstrings in D2c's `reports/pptx.py`. **Default (a).** The words themselves are the operator's to change.
- **D-2 [L6A-08]** refuse a percent cell whose text is not the one the export writes (`"-0"`, `"0.0"`, `"050"` …) by name, beyond
  L5's range check. **Default YES** (G29's rule; refuses nothing an export writes — executed).
- **D-3 [L6A-09]** the record carries the Stop of PRIOR's rows and of rows left off at capacity (as it carries their percent and
  shape today). **Default YES, as built** (a restored document equals the live one); the lead's model checks it on Fable in stage E,
  and CONTRACT G10/G26/G44 ("eleven cells", "the values") are amended by the lead.
- **D-4 [L6A-01]** a values row is eleven OR twelve cells (the Stop only when set). **Default YES** — it keeps every Z export digest
  and lets the operator's test build open every Stop-free export; the alternative is re-pinning Z's exports after item 8.
- **D-5 [L6A-12]** D2b's oracle recomputes the window's left edge from the layout's `t0` (no `window` field on the layout).
  **Default YES** — fold into D2b's revision with Q-L6-1/Q-L6-2.
- (unchanged, still open) Q-L6-1 … Q-L6-4 of §3, and O1–O3 for the operator.
