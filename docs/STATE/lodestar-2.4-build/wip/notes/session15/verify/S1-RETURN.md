# S1-RETURN (the reader) — DONE. REBUILD NEEDED.
BUILT (T): schedule_read.py — `SchedTask.segments` then `segments_withheld: str = ""` (LAST two); SEGMENTS_UNREADABLE/_REVERSED/
_OUTSIDE (+ SEGMENTS_WITHHELD, first-applies order); `_a_working_day_between` (counted, = product `Calendar.is_worked`);
`_stoppage`, `_worked_segments` after `_refuse_unread_assignments` (CODE sha 6a146113… unchanged, docstring corrected per L2);
one COUNTING note in Schedule.notes; docstrings :5, :9-13, :76-80, new "where a task's work stops" section.
test_schedule_read.py: 8 tests (39 items): code-hash pin, calendar vs product, withheld = table (25 .mpp, Java) + twin XML,
11 hand withhold cases, product-still-skips, population (43 files, no refusal, shapes, gaps hold a product working day).
QC-3: P8 survived (5,158 blocks, 4 bars on -65535 only); calendar predicate = is_worked 403,549 days, 0 differ (red: 8);
43 tracked read, 0 refused. U5: `doc.notes` is written ONLY by schedule_sentences from the record (mapping, left-out, count) —
a withheld note would NOT survive a restore; Schedule.notes never enters a document. So the reader COUNTS (no name, no UID);
naming DRAWN tasks is C2a's (R-86). RED/GREEN: S0 29f/27p -> 56p; mine 277 -> 316p. MUTANTS 15, all red by name (M4 withheld-
as-unsplit and M7/M15 calendar caught ONLY by mine). Pins moved: none. Timing (largest XML, median of 5): 0.951 -> 0.996 s.
3.10 -I -S probe: stdlib only, 27 split on twin. Gate: ruff/format/mypy/bandit clean; pyz 2 lockstep reds (expected).
NOTES for lead: test_schedule_read.py +73 s (25 bridge conversions); table-test reason order derives from module order (hand
case pins it). UNVERIFIED: Q8, recurring exceptions (U3), P10, CI jdk.compiler. Notes: build/notes/S1.md.
