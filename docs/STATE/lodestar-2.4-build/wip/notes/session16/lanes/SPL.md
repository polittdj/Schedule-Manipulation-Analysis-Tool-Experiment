# LANE SPL — "C'": a stopped task is drawn UNSHADED (LAW 2, a NUMBERS lane). Leads A181 / A182.

THE UNIT (one unit, built by S0 + S1 + C2A, all in T, staged): the oracle (`tests/reports/GapSplits.java`,
`tests/reports/splits_oracle.py`, `tests/reports/test_schedule_splits.py`), the reader (`SchedTask.segments`,
`SchedTask.segments_withheld` in `src/schedule_forensics/reports/schedule_read.py`), and C' itself (`_done_part` and the
"treated, and why" helper in `src/schedule_forensics/web/lodestar_schedule.py`; the page-only notice in
`src/schedule_forensics/web/lodestar_studio.py`). The operator chose "save this for later" for DRAWING the gaps; 2.5.0 ships C'.

THE RULINGS (read each WHOLE in the two rulings files; they WIN over `$B/splits/DESIGN-v2.md`): R-80 (why: no shading across a
recorded no-work period), R-83 L1-L9 (the stoppage rule in WORDS; unassigned bookings read leniently for segments only;
`_refuse_unread_assignments` and the G14 pin do not move), R-85 (`segments_withheld`: a closed set of fixed reasons, no schedule
content), R-86 as REPLACED by R-90 (the predicate is on the DRAWN done point; the SLIDE gets no new words; a page-only notice),
R-95 (the 17 moved asserts and the anti-weakening rules), **R-99** (the first verifier's F1: L1's WORDS win — a hole is a gap
when ALL the working time of some day of the task's own calendar lies inside the hole's INSTANTS; the oracle's generator AND
the reader change; the table is regenerated; never a guess — a boundary date whose hours the reader cannot establish WITHHOLDS),
**R-102** (the fixer's narrowing of "a shape it does not read" is confirmed as a named limit, and must be attacked both ways).
Also read `$B/splits/DESIGN-v2.md` §3 and §4 "Common first two" (the design the unit was built from; where it says DATES
strictly between, R-99 has replaced it for the two boundary dates).

THE NOTES OF EVERYONE BEFORE YOU (testimony): `$B/notes/S0.md`, `S0-RETURN.md`, `S1.md`, `S1-RETURN.md`, `C2A.md`, `C2A-RETURN.md`,
`SPL-V1.md`, `SPL-V1.json`, `SPL-V1-RETURN.md` (the first verifier: F1 PRODUCT; T1, T2, T3 TEETH; TX1-TX3 TEXT), `SPL-FIX1.md`
(the R-99 fixer, STOPPED MID-RUN when its container died: its edits are in T, its scratch is gone).

A FIXER OF THIS LANE OWNS: `src/schedule_forensics/reports/schedule_read.py`, `tests/reports/test_schedule_read.py`,
`tests/reports/test_schedule_splits.py`, `tests/reports/splits_oracle.py`, `tests/reports/GapSplits.java`,
`src/schedule_forensics/web/lodestar_schedule.py`, `tests/lodestar/test_lodestar_schedule.py`,
`tests/lodestar/test_lodestar_stopped_tasks.py`, in `src/schedule_forensics/web/lodestar_studio.py` ONLY the notice function and
its one call site, and — for a pin that moves BY NAME under R-95's rules only — `tests/reports/test_onepager_progress_layout.py`,
`tests/reports/test_onepager_progress_exports.py`, `tests/reports/test_onepager_deck_exports.py`. Nothing else.
NOT THIS LANE'S: the product's importer, `work_pieces`, the CPM, `tools/mpxj/**`, the bridge, the installers, the item, the
layout, every painter, the record's format (R-83 L2, R-90).

THE TABLE MAY CHANGE ONLY AS R-99 ORDERS: regenerated from the committed .mpp files by the generator, never typed; its diff
against the table at the lane's base listed TASK BY TASK in the return (file, Unique ID, old entry, new entry, why).

LAW 2 GUARDS OF THIS LANE (a re-verify re-runs every one): (1) the regeneration test — the committed table equals the
generator's output on every committed .mpp (`literals compared N DIFFS 0`); (2) the reader equals the table to the minute on
every committed file (bridged .mpp and tracked MSPDI), the withheld sets equal by class; (3) the reader's whole output, field by
field, against the lane's base e0a0c215 on every committed schedule: only `segments`, `segments_withheld` and the one counting
note differ; no new refusal; `_refuse_unread_assignments` byte-identical (its hash pin) and the G14 pin unmoved; (4) C': the
Unique IDs that lose their shading equal a HAND application of R-90 to the table and each task's drawn done point; an unstopped
schedule's exports are byte-identical to the base's, member by member; (5) the notice names exactly the DRAWN treated bars and
reaches no export, record, workbook Notes or `doc.notes`; an undrawn task is never named or counted; (6) Hard_File_updated2 / 3 / 4
Unique ID 187 (the first verifier's committed witness) is now SPLIT in the table and UNSHADED on the slide.
The archive carries `schedule_read.py`, `lodestar_schedule.py` and `lodestar_studio.py`: Python 3.10 syntax, std-lib only, a 3.10
probe of what changed; "REBUILD NEEDED".

## AMENDED BY R-121 (LEAD-RULINGS-A182.md; it WINS) — for the FIXER after the SECOND verifier
Fix exactly: F1 (never raise on a date the arithmetic cannot step past: the calendar is NOT ALLOWED — the base's reading of every
other task unchanged), F2 (two exceptions giving one date DIFFERENT working time: NOT ALLOWED — CENSUS FIRST, and STOP with the
list if any committed paused task would newly withhold), T-A … T-D (each mutant killed BY NAME: re-create from
scratch/SPL-V2/), TX-A, TX-B. NOT N1, N2, N3 (named limits, stage F). The lane's six LAW 2 guards re-run; the table DIFFS 0.
- AMENDED BY R-123: F2 is built in its STRICT form — no date of a consulted calendar may be covered by more than one exception
  entry (nested, overlapping, alike or not): NOT ALLOWED. Census first (0 committed tasks moved, or STOP with the list).
- CORRECTED BY R-124: F2's strict form is FORM B — two DIFFERENT exception entries over one date -> NOT ALLOWED; exact duplicates
  (and a recurrence occurrence equal to a one-day exception with the same reading) stay allowed. R-121's pin "a holiday range and
  a holiday in it" moves to NOT ALLOWED by name.
