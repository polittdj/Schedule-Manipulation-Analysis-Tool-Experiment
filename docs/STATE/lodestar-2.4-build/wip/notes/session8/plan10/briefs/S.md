# Brief S — the finished part as DATA: `done_part` on the schedule's items, the no-Stop sentence, the record's 12th cell (PLAN 10; REVISED [P10T-01, P10T-05])

Your id: `S`. Group G2 with P1b (no shared file); after G1 (P1a, W) is carried in. Read `$B/plan10/briefs/_COMMON-10.txt` (part of this
brief) WHOLE first. Design: `$B/plan10/PLAN-10.md` b.2 (NUMBERS and LAW 1 — the lead's model checks this, every sentence), b.6 (the
no-Stop sentence); CONTRACT G10, G26, G44, G45, G35 (counts and Unique IDs only). Never end your turn on a run.

## You OWN
`src/schedule_forensics/web/lodestar_schedule.py`, `src/schedule_forensics/reports/session_payload.py`;
`tests/reports/test_session_payload_schedule.py` (the width pins, moved BY NAME); NEW `tests/reports/test_onepager_done_part.py`.
(REVISED: `OnePagerItem.done_part` is P1a's — it is in your head already; you do NOT edit the Timeline layout module — P1b owns it in your group.)

## IN (anchors by name: `OnePagerItem.done_part` (P1a), `web/lodestar_schedule.py::document` (where `percent=task.percent` is set),
## `_stored_dates`, `schedule_slack.done_part` / `done_through` / `PROGRESS_END` (W's), `session_payload.VALUES_WIDTH`, `VALUES_HEADERS`,
## `_values_row`, `_values_of`, `_percent_text`, `_list_record`, `build_payload`, `schedule_from_record`, `payload_tables`,
## `payload_from_sheets`, `_schedule_from_sheets`)
1. `document(...)`: `done_part=done_part(task, schedule)` (W's function, `PROGRESS_END`) for every item; and the document's `notes`
   gain ONE sentence when some selected task has 0 < % < 100, is not a summary or milestone, and has no `Stop`: "N in-progress tasks
   carry no Stop date in the file: their finished part is not shaded." — COUNTS ONLY, no name (G35); words follow `PROGRESS_END` ("no
   Actual Start / Actual Duration" for "walk"). LAW 1 — the lead's model checks this. (Both real files: 0 such tasks.)
2. THE RECORD: `VALUES_WIDTH = 12`; `VALUES_HEADERS` gains "Done part" LAST; `_values_row` writes `repr(done_part)` or `""`; `_values_of`
   reads it (an 11-cell row pads to 12, G44; a 13-cell row is refused by name — the sentence says "twelve"; a cell that is not a float
   in `(0, 1]` is refused by name, as a malformed percent is — READ `_values_of` — never repaired); a restore sets `done_part` from it,
   so a restored slide is drawn exactly as the live one. Both carriers (the JSON and the Excel "restore" sheet). NUMBERS and LAW 1 —
   the lead's model checks this.
   LAW 1, SAID TRUTHFULLY (REVISED [P10T-05]): `build_payload` writes `_list_record` for BOTH "prior" and "current", and `_list_record`
   writes a values row for EVERY item — so the cell travels for prior items that Compare never shades, and for items whose shading is
   not drawn (outside the window) — exactly as `Percent complete` already does. The plan's default keeps it so (LEAD Q6); if the lead
   rules otherwise, the alternative is ONE condition in `_list_record` (the "current" slot only) — write it so that it is one line.
   The planner EXECUTED: 2.2.2 / 2.4.0 refuse any format-4 record before its width (`… reads formats 1 and 2`); this tree refuses 12
   cells (`wider than eleven cells`) — so only 2.5.0's own pins move.

## OUT
The layout's use of the number (`progress_x`, D2a1 / D2a2); `CompareRow.current_done_part` (D2a2); exporters; the page's display of
the no-Stop sentence (P6a shows the document's notes as it does today — check it does).

## Red first (`test_onepager_done_part.py` unless named)
- A hand-built schedule (`_task` + `.replace("</Task>", "<Stop>…</Stop></Task>")`; W's tests show the way): items' `done_part` for a
  5-day 60 % task with Stop Wed 17:00 (`0.542857` — `$B/scratch/P10-revise/probes/p_frac.py hand` → `UID 4 … frac 0.5429`), a 90 % task
  with Stop 13:00 on its last day (`0.985348` = 269 h / 273 h, NOT 1.0), 0 % with Stop (None), 100 % (1.0), a summary (None), no Stop (None + the
  sentence "1 in-progress task…" — agree the number) — RED on the unchanged tree.
- THE ROUND TRIP: export → record → restore of that schedule: every item's `done_part` equal (`==`, not approximately); an 11-cell
  record (made by the unchanged tree) restores with `done_part None`; a 13-cell row refused by name; a cell "1.5" and a cell "x" refused
  by name.
- THE REAL FILES (your scratch, counts only): a document of `Large Test File.mpp` (the file WITH spaces) with every 0 < % < 100
  non-summary task selected (choose a mapping the reader offers; say which): `done_part` set on 108, UID 6997 → 0.737… (W's pin).
- Width pins: `tests/reports/test_session_payload_schedule.py` — run it first on the unchanged tree, then move each pin that names 11
  BY NAME, for this reason. MUTANT: `_values_row` writes the number in cell 11 → red by name.
- LAW 1: the sentinel name on a task with no Stop never reaches the sentence, the record or an export (grep the bytes).
- Tripwire: `tests/reports/test_record_2_2.py` green (an Excel list has no values row).

## Gate
Your files; `test_record_2_2.py`; every test file naming `VALUES_WIDTH`, `VALUES_HEADERS`, `OnePagerItem(` positionally or
`lodestar_schedule.document` (grep, then run each); ruff, format, mypy, bandit; the 3.10 probe of a round trip. REBUILD NEEDED.
