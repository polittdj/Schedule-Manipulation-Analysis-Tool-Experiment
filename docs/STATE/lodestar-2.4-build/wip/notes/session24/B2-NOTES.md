# Builder 2 notes: where work stops, as data; record format 8 (2026-12-23)
- **Data.** `OnePagerItem.pieces` (last field, compared) from `lodestar_schedule._pieces`: `SchedTask.segments` as dates, held inside the task's dates and to its two ends. Checked against MPXJ's table on six committed schedules
  and, for the four bars, MS Project's screen. UID 187 has two pieces that touch on one date.
- **`unshaded_why`** asks `segments_withheld` first. A withheld bar at 0 % stands in a notice of its own ("Work stops that could not be read"), with the brief's sentence; it never says "shading". A withheld bar in progress
  with no Stop is now named as withheld (was: no Stop). `STOPPED`, `_done_part` and every done part are unmoved.
- **Format 8.** Per list `pieces`: `[[row, uid, [[start, finish], ...]], ...]` and `parents`: `[[row, uid, uid of the flagged summary over it], ...]`, strings, written only where a list has one. One function decides the number
  (`extend_record`): 8 when any list has pieces. `parents` raises no number. The Title names 8 before the early return.
- **Readers.** `_check_pieces` (the whole record's rules) is asked by `check_format` and again by `restore_payload`; `_pieces_of` and `_parents_of` judge a list's own. A parent must be a task on an EARLIER row of its list
  (file order), so no loop and no unknown ID gets in. The cap is in the reader and in `export_refusal`.
- **Excel.** "Work pieces (restore)": List, Row, Unique ID, Piece ("2 of 4"), Piece start, Piece finish. "Summaries (restore)": List, Row, Unique ID, Under Unique ID. Counts `{slot} split tasks` and
  `{slot} tasks under a summary` in the settings. The "Piece" column was added because the count alone cannot see a MIDDLE piece deleted, or a one-day piece doubled: both came back as a valid, different split.
  `check_sheets` refuses; a list slot still recognises such a file as an export.
- **A deck that lost its record** and whose Title says 8 is rebuilt, with the brief's sentence, for one schedule, several, and Compare.
- **The page's sentence** (`RESTORED_STOPS`, notice `restored-stops`) replaces `RESTORED_SHADING`; asked of each list by itself (`stops_unrecorded`).
- **The released 2.8.1** (`git show efa90cea:lodestar/LODESTAR.pyz`, sha256 1f469392bbfe6fe0, FORMATS (1, 2, 4, 5, 6, 7)), run as a program on this tree's files:
  - 8 sessions x 4 doors (pptx, pdf, xlsx, stripped pptx) of format 8: 32 of 32 refused by "the record is format 8; this program reads formats 1, 2, 4, 5, 6 and 7", session untouched.
  - 3 sessions x 4 doors with `parents` alone (16, 110 and a Compare pair of tasks): 12 of 12 opened, every item and done part there. So `parents` needs no format 8 (R-A193-23 holds).
  - Its own 32 files (formats 4, 5, 7) opened here: 32 of 32; the 24 whole ones write its very record again.
