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
- **Byte check** (`put_back_2_8_1` now also drops the record's two keys): 1,015 cases, 5,075 cells, 0 differ from `efa90cea`; on shard 0 a planted tint is seen in 458 cells, a planted line colour in 128. After it only one refusal
  sentence of `check_sheets` changed. Without the helper 2 of the 761 records move, both because they hold split tasks (27 a list) and flagged summaries: `t3-ssi-timeline-window` and `c3-ssi-compare-window`, 4 to 8;
  with the two keys and the number taken out again each is 2.8.1's record byte for byte.
- **Hostile.** At the cap (5,000 pieces): three exports 0.13 s, each restore under 0.2 s. A record of 290,000 pieces (8.1 MB): refused in 0.46 s. A workbook with 200,000 piece lines: refused in 9 s, 1.2 GB peak, of which this
  build's own reading is 0.43 s; the rest is the workbook reader's, as for any sheet of that size (the list slot reads the file three times: 27 s). Not changed here.
- **Tests.** New `tests/lodestar/test_lodestar_record_pieces.py` (123). `test_lodestar_restored_shading.py` follows the new sentence; three of its answers changed with the rule, each with a lead note (a deck that lost its
  record and a record with no done part say it now; a date window that leaves no bar does not). Lead notes also at: the "formats 1, 2, 4, 5, 6 and 7" sentences and `FORMATS` pins, "only formats 6 and 7 / format 7 carry",
  the number a later program's Title is tried with (8 to 9), the withheld task at 0 %, and the two pins of `OnePagerItem`'s last fields.
- **Mutants**, each in a scratch copy, red by name (39): `mut.py` in the scratchpad; the rules, the readers, the cap (reader, export, off by one), the sheets (count, numbers, names), the Title (not named, named after the early
  return, refused), the notice at 0 %, the sentence (any list, both sides, let go, with pieces, Excel, no bar). "Work not held to the task's dates" lived at first (the two ends are pinned anyway); its witness is a stretch
  that lies wholly in the minute before the start.
- Looked at, Bright: the Compare page after a restore, and the two notices on the Timeline (`stops-unread` beside `unshaded`). Other views and print: not looked at.
- **For builder 3.** `README.md` lines 80 to 83 still quote the replaced sentence. "LODESTAR does not draw work stoppages yet" and `STOPPED` stand, as briefed. The done part of a stopped task already travels
  (`test_a_stopped_tasks_done_part_can_travel`). `item.pieces` is on every document, both sides of Compare, the merged Timeline included.
- **Limits, for the README and the ADR.** A deck that lost its record also loses `parents`: a flagged summary is then ordered like any task (nothing false; the restore does not say it). A format-8 list whose split tasks travel
  suppresses the page's sentence, so a WITHHELD bar in it is solid and unnamed after a restore (the plan's default). A date edited by hand in the pieces sheet, still in order and inside the row, is taken, as in any restore sheet.
- **Gates on the final source** (four at a time, a frozen copy): 135 modules that name what changed; red are only the 2 `pdfdetach` tests. A wider run of 215 modules on the first commit: the pins above, `pdfdetach` (2), `test_onepager_caption_browser` (2), and three modules red under load that pass alone (one page load, a print guard, a control census). Python 3.10, PowerPoint itself: UNVERIFIED.
