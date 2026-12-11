# SPL-FIX1-RETURN — the whole fixer step (R-99, R-102, R-109, R-111, R-114, R-117), lead A182 — DONE 2026-12-11T07:22Z. REBUILD NEEDED.
CARRIED, not redone: R-99 to R-114. Their tests pass in the final gate.
TABLE vs the lane's base (R-99 (i)). No later ruling moved an entry. splits_oracle.py (sha 3800ab29) was not touched.
- Hard_File_updated.mpp 187: one run -> 08-05T08:00/08-12T08:00 ; 08-12T17:00/08-17T08:00. Wed 08-12 has 8.0 working hours in the gap.
- Hard_File_updated2.mpp 187: one run -> 08-05T08:00/08-12T08:00 ; 08-12T17:00/08-18T17:00. Same reason.
- Hard_File_updated2.mpp 269: one run -> 10-12T22:15/10-13T00:00 ; 10-13T18:00/10-14T00:15. Tue 10-13 08-17 lies inside the gap.
- Hard_File_updated3.mpp 187 and Hard_File_updated4 24 hour calendar.mpp 187: same as updated2.
R-117 BUILT (schedule_read.py): one traversal for the pause judgement.
- Each consulted calendar is parsed once into a record (`_ReadCalendar`), from direct children only.
- Leaves are taken as written, nothing stripped. Flags must be 0 or 1.
- Name and GUID must be leaves; their text is never read.
- Periods are judged as datetimes. UIDs must lie in 0..2**31-1.
- A task's -1 means the project's calendar; any other bad reference withholds the task.
- Removed: `_allowed_shape`, `_allowed_calendars`, `named_twice`.
RED FIRST: 15 of 16 new withhold cases failed on the unchanged tree. MPXJ was run on all of them.
CHECKS:
- Census: 72 files, 1,868 paused tasks, 0 rejected (teeth: 1,716).
- Before and after: byte-identical output. Guard 3: no other differences.
- P2: 116 calendars, 0 differ. Mutants: 60 of 60 red by name.
GATE: 20 files green; ruff, format, mypy and bandit clean. The 2 lockstep failures in test_lodestar_pyz are expected.
SCOPE: the product calendar path still reads the XML. The judgement only checks it was built from the same element.
UNVERIFIED: MS Project's own reading of these shapes. Operator-file probe not attempted (R-101).
