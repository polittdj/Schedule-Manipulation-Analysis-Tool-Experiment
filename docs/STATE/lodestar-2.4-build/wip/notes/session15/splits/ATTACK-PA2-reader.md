# ATTACK-PA2-reader — plan attacker PA2 (route and reader): P8, P9, P11, P14
Tree: /tmp/claude-0/s/563901153162/scratchpad/build/wt/OP @ c664873 (detached; untouched — no tracked file edited, no git
that writes). Every probe lives in /tmp/claude-0/s/563901153162/scratchpad/build/splits/probes/PA2/. Python run as the brief
says; `schedule_forensics.__file__` printed by every probe =
`/tmp/claude-0/s/563901153162/scratchpad/build/wt/OP/src/schedule_forensics/__init__.py`. The bridge's private folder ran under
TMPDIR=probes/PA2/tmp. The operator's XML was only READ (out/Large_Test_File.xml), never copied.
Inputs read whole: DESIGN-OPTIONS.md, M1-data.md, LEAD-RULINGS-A181.md (R-74..R-80). Code read: intake.py 140-230,
mpp_bridge.py 1225-1255 / 1405-1517 / 826-860, server.py 105-176 / 690-770, schedule_read.py 1-150 / 175-260 / 441-475 /
548-657 / 701-802 / 905-984 / 1084-1147 / 1427-1529, test_schedule_read.py 198-310 / 1270-1300 / 1480-1720 / 2190-2230 /
3440-3470, test_audit_20260923_cpm.py 195-300, schedule_slack.py 175-200.

## The prototype (a PROBE, not the build) — probes/PA2/proto/schedule_read_proto.py
A copy of `src/schedule_forensics/reports/schedule_read.py` (sha256 e49c5cf9…105f10d at the head) with three hunks
(full diff: probes/PA2/proto/PATCH.diff):
1. after `MAX_SCHEDULE_ELEMENTS` (head line 141): module flags `VALIDATE_UNASSIGNED`, `READ_SEGMENTS`, the dicts
   `SEGMENTS` / `SEGMENT_STATS`, and `_probe_segments(root, tasks, registry, project_calendar)`: every booking of a task
   (ANY ResourceUID), its Type 1/2 blocks; a block whose Start/Finish/Value is unreadable is COUNTED and the task gets no
   segments (never a refusal); worked blocks (Value > 0) sorted and merged unless the hole between two holds a working
   day of the task's calendar as the reader builds it (weekday pattern + holidays + extra working days).
2. head lines 1120-1121 `if task_uid is None or resource_uid is None or resource_uid < 0: continue` became
   `if task_uid is None or resource_uid is None: continue` + `if resource_uid < 0 and not VALIDATE_UNASSIGNED: continue`
   — i.e. variant **V** runs the head's assignment refusals on unassigned bookings too (the design's "must then also
   VALIDATE the unassigned bookings it starts reading", §2 Option A FILES); variant **L** keeps the head's skip.
3. in `read_mspdi`, after `unresolved = …` (head 1501-1503): `if READ_SEGMENTS: _probe_segments(...)`.
The segment rule is NOT M1's exact rule (mine gives 27 split tasks on the operator's file; M1 reports 33, MPXJ 34): it is
here only to cost a refusal path and a parse; its counts are no evidence for P2.

---------------------------------------------------------------------------------------------------------------------
## P8 — what LODESTAR receives from the bridge already carries the TimephasedData; nothing between strips or caps it
PROBE 1 (the server's route, server.py:710-723 = `intake.sniff` → `intake.read` → `mpp_bridge.convert` → `read_mspdi`):
`cd …/wt/OP && TMPDIR=…/PA2/tmp PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=…/src:…/tests python …/PA2/p8_bridge.py
"00_REFERENCE_INTAKE/mpp/Large_Test_File.mpp" …/PA2/ltf_intake.xml`  (output: probes/PA2/p8.out)
PRINTED:
  sniff: mpp ''
  convert: 22,970,660 bytes in 4.4s; MAX_SCHEDULE_BYTES=67,108,864
  elements: 468,888 (MAX_SCHEDULE_ELEMENTS=5,000,000)
  TimephasedData: 5,158 total; 3,377 under ResourceUID<0; types {'1': 1095, '2': 3593, '4': 469, '3': 1}; neg {'1': 895, '2': 2482}
  max blocks on one booking: 1138
  UID 5540/5541/5543/6997: [(-65535, 4, 1)] each   (ResourceUID, blocks, empty-or-zero Type 1/2 blocks)
  UID 3948: [(-65535, 21, 2)]   UID 7262: [(-65535, 7, 3)]
  read_mspdi: 2126 tasks in 1.3s
PROBE 2 (does any step between the converter and the reader alter the XML?): the same committed .mpp through the vendored
converter DIRECTLY (`java -Xmx512m -Djava.io.tmpdir=… -cp tools/mpxj/classes:tools/mpxj/lib/* MpxjToMspdi in out`, in
probes/PA2/direct/), then `diff` against the bridge's bytes with the `<CurrentDate>` line (the conversion clock) removed.
PRINTED: `IDENTICAL_MODULO_CURRENTDATE` (both 22,970,660 bytes; 1 CurrentDate line).
READ: `_run_converter` returns `output.read_bytes()` whole (mpp_bridge.py:1467); its only gates are size (0 → refused;
> MAX_SCHEDULE_BYTES → refused, 1456-1465; an overrun while writing, 1435-1440); `intake.sniff` reads the OLE2 directory
only (intake.py:151-170, 210-222); `intake.read` hands the bytes to `read_mspdi` unchanged (173-189); the server's body
cap for a schedule slot is SCHEDULE_BODY_CAP = 64 MiB + framing (server.py:129, 172-176), and the 20 MB
MAX_UPLOAD_BYTES passed to `studio_actions.perform` sees `b""` for a schedule (725-727). The element cap counts every
element as it arrives — the TimephasedData are ALREADY counted at the head (the XML is the same), so the design adds no
element: 468,888 / 5,000,000 here, 472,906 on the operator's XML (P11 probe). No per-booking or per-block cap exists in
the reader today.
VERDICT: **SURVIVED.** The XML handed to the reader carries the split blocks for the four operator UIDs (on the COMMITTED
intake .mpp: 4 blocks each, one empty, all on ResourceUID -65535 — the same shape M1 measured on the operator's file;
whether the DATES equal the operator's is P3, not mine). Nothing between converter and reader strips, samples or caps
them; 34 % of the byte cap, 9.4 % of the element cap.

---------------------------------------------------------------------------------------------------------------------
## P9 — reading the unassigned bookings raises NO new refusal on any committed schedule
PROBE A (every committed schedule, three readers: head / V / L): `…/PA2/p9_population.py <tree> p9.tsv` (pass 1, by name:
.xml/.xml.gz/.mpp from `git ls-files`; every .mpp through `intake.sniff` + `mpp_bridge.convert`), then
`…/PA2/p9_pass2.py <tree> p9.tsv p9b.tsv` (pass 2: the suite's OWN enumerator `tests/reports/test_schedule_read.py::
_tracked_schedules` — any name, gzip sniffed, root parsed — plus `intake.sniff` over EVERY file under
00_REFERENCE_INTAKE and tests/fixtures for a native .mpp under any name). Pass 1 missed one file by construction (the
comment-led `tests/fixtures/mspdi/NEGFLOAT_SubDay_Probe.xml`); pass 2 found it and nothing else.
PRINTED (tally over p9.tsv + p9b.tsv): `files 72 mpp 29 mspdi 43 head_refused 0 V_refused 0 L_refused 0`;
pass 2: `suite MSPDI population: 43 tests/: 29 intake: 14`, `native .mpp under any name: 29 of which not named .mpp: []`.
(The population is: 29 MSPDI under tests/fixtures = the 15 goldens + 5 under mspdi/ + 9 under test_projects/; 14 intake
MSPDI; 29 intake .mpp through the bridge. Split tasks found by the prototype rule: 0 on most, 1 on the Hard_File family, 27-29 on the Large_Test_File
family, 100 on Large_Test_File2 / SRA Large Test File2 — p9.tsv column 5.)
PROBE B (the hostile fixtures the reader's tests build): the named test file run with the prototype swapped in for
`schedule_forensics.reports.schedule_read` via `sys.modules` before import (`…/PA2/run_tests_with_proto.py <HEAD|V|L>
tests/reports/test_schedule_read.py -q -p no:cacheprovider`; the tree untouched). Also `tests/lodestar/
test_lodestar_intake.py tests/lodestar/test_lodestar_bounds.py` under V.
PRINTED:
  HEAD: `277 passed in 16.26s`
  V:    `2 failed, 275 passed` —
        `FAILED …::test_a_bad_value_where_the_product_passes_over_it_refuses_nothing[an assignment of no resource, whose
        work is not a span]` with `ScheduleError: The assignment of resource -1 to the task with Unique ID 1 carries a
        <Work> that cannot be read.`; and `FAILED …::test_the_modules_import_and_read_with_nothing_but_the_standard_library`
  L:    `1 failed, 276 passed` — only the std-lib test.
  V, intake + bounds: `50 passed`.
The std-lib test's failure is an ARTEFACT of the swap, not a finding: it builds `sys.path` from
`Path(sr.__file__).parents[2]` (test_schedule_read.py:3447), which for the swapped module is the probe folder
(`ModuleNotFoundError: No module named 'schedule_forensics'`); it passes at HEAD. The swap is proven live by V's red
on the one case and L's green on it (red before green for the instrument itself).
WHICH EXISTING TESTS READ A FILE DIFFERENTLY: grep of every test building an assignment (`ResourceUID` in tests/:
test_schedule_read.py:1283 builder, 1498-1567 refused table, 1647-1669 read-by-both table; test_schedule_slack.py:332
resource 1) — every `_G14_REFUSED` assignment case uses resource 1 (unchanged under V and L); exactly ONE hostile input
carries an unassigned booking: `_G14_READ_BY_BOTH["an assignment of no resource, whose work is not a span"]`
(test_schedule_read.py:1647-1649, `_assignment(1, -1, "<Work>MARK</Work>")`). Under V it INVERTS (refused here, read by
the product); under L it is read as today.
CAPS on the 23 MB operator XML (P11 probe): bytes 23,167,488 of 67,108,864; elements 472,906 of 5,000,000; tasks 2,126 of
200,000; max TimephasedData on one booking 1,138; Type 1/2 blocks walked 4,688. No cap of the reader bites, and the reader
has NO per-booking/per-block cap — a builder who adds one must set it above 1,138 (and re-measure on Large_Test_File2,
whose split count is the largest here).
VERDICT: **SURVIVED** as stated (zero new refusals on all 72 committed schedules, both variants). BUT the design's
companion step FELL — see NEW PREMISE N1: validating the unassigned bookings ("V") makes LODESTAR refuse a file POLARIS²
reads and inverts a pinned G14 test; reading them leniently ("L") does not.

---------------------------------------------------------------------------------------------------------------------
## P11 — parsing the extra blocks keeps upload time acceptable
PROBE: `…/PA2/p11_time.py …/scratch/operator/out/Large_Test_File.xml` — `read_mspdi` five runs each, interleaved head / V /
L in one process, median. (output: probes/PA2/p11.out)
PRINTED:
  head: median 0.837s  runs [0.91, 0.946, 0.837, 0.813, 0.833]
  V: median 0.899s  runs [0.933, 0.931, 0.865, 0.89, 0.899]
  L: median 0.891s  runs [0.949, 1.016, 0.865, 0.891, 0.887]
  segment stats: {'blocks': 4688, 'split_tasks': 27, 'tasks_withheld_unreadable': 0}
  6997 [11-01 08:00-17:00] [2025-01-06 08:00 - 2025-03-14 17:00]; 5541 [07-22..11-01] [12-05..2025-01-10] [02-25..03-03];
  5540 [07-22..09-17] [10-14..2025-01-10] [02-11..03-03]; 5543 [07-22..2025-01-10] [01-14..03-03]
VERDICT: **SURVIVED.** +0.06 s (+7 %) on a 0.84 s read, against the head's 6.9 s upload (PROBE §3). UNVERIFIED for the
shipping rule (mine is a day-walk over the hole, M1's rule is the same order of work; a rule that walks every calendar
day of a 325-block bar is still bounded by the 4,688 blocks). (The four operator UIDs' segments from this crude rule equal
MPXJ's 9 segments as R-80 quotes them — a side observation, not P2 evidence.)

---------------------------------------------------------------------------------------------------------------------
## P14 — (a) every place LODESTAR's reader is documented or tested as reading "as the product reads it"; (b) the product's
## importer and engine need no edit
PROBE (a): `grep -rn -i "as the product reads|as the product read|the product reads it|exactly the files|reads exactly|
same as the product|what the product reads|product passes over|POLARIS² reads|G14|held to the product|value for value"
src/ lodestar/README.md docs/ tests/` — 140 hits outside the logs; the load-bearing ones (the rest are wip notes / product
ADRs about other readers) are below, each marked by what the departure does to it.
FALSIFIED by the design under EITHER variant (a sentence that becomes untrue):
  - src/schedule_forensics/reports/schedule_read.py:9-13 "Held to the product, not to its own reading … Where this module
    reads something the product does not (the row number, the baselines numbered 1 to 10, a custom field with no value)
    the value is the file's own text, never a derived one." — segments are DERIVED (a calendar-aware hole rule) from
    bookings the product does not read.
  - schedule_read.py:5 "This module reads the same document the same way, for the part a One-Pager needs" — no longer the
    same way for assignments.
  - schedule_read.py:76-80 "an assignment's … time-phased values … Where the product passes a field over (… an assignment
    of no resource, a block it skips), so does this module." — it no longer passes an assignment of no resource over.
  - schedule_read.py:1114-1115 `_refuse_unread_assignments` "Every assignment as the product reads it (mspdi.py:1241-1368);
    none of it feeds a number here." and :1121 "# the product skips it before reading anything else" — segments feed the
    drawn geometry (and, under V, unassigned bookings are no longer read "as the product reads it").
FALSIFIED under V only:
  - tests/reports/test_schedule_read.py:1603-1605 (comment over `_G14_READ_BY_BOTH`), 1647-1649 (the case), 1683-1696
    `test_a_bad_value_where_the_product_passes_over_it_refuses_nothing` docstring "the new refusals reach exactly as far as
    the product's, no further — … an assignment of no resource, a block the product skips: the product reads each file, and
    so does this reader, value for value" — EXECUTED red (P9 probe B).
  - schedule_read.py:60-61 / docs/STATE/lodestar-2.4-build/CONTRACT.md:226 G14 "LODESTAR reads exactly the files POLARIS²
    reads" — becomes a sixth "refuses MORE" (CONTRACT's safe direction), which schedule_read.py:82-93 enumerates as "G14's
    three … And two more" and would have to name.
STILL TRUE under both (checked, not falsified): test_schedule_read.py:1 "held to the product importer" and `_disagreements`
(198-260) — it compares named fields only (population, dates, percent, calendars, links, …), so a new `SchedTask` field
needs no product counterpart; `test_every_file_the_product_refuses_is_refused_here_by_name` (1581-1600) — every refusal
still happens (V: 275/276 others green; L: all green); docs/STATE/lodestar-2.4-build/NEXT-SESSION.md:999 "refuses every file
the product refuses — G14" (true under both). lodestar/README.md carries none of the phrases; its :200 "built from the
same modules as the One-Pager pages of POLARIS², so both draw the same slide from the same list" is about lists, untouched.
The design's doc list (§2 A: "CONTRACT D6 amendment + R-78 ruling entry, lodestar/README.md, the 2.5 ADR section, LESSONS")
does NOT name the schedule_read.py docstrings above — see N2.
PROBE (b): read the design's FILES list (§2 Option A, B, C) — none is under importers/ or engine/; `grep` of the imports
of every file it names (schedule_read, lodestar_schedule, onepager, onepager_compare, pptx, pdf, session_payload,
onepager_actions) for engine/importers/model: 0 hits. `git diff --stat origin/main HEAD -- src/schedule_forensics/importers
src/schedule_forensics/engine` and the same against `git merge-base HEAD origin/main` (= 54c5c96, origin/main itself):
both EMPTY.
VERDICT (b): **SURVIVED** — the importer and the engine need no edit under the design; the CPM's `work_pieces` and the
product's `_timephased_pieces` stay as they are. Two notes for the plan, neither a fall:
  - The P14 check as written (`git diff --stat origin/main -- importers engine`) is only right while origin/main is the
    merge-base; once main moves (another PR touching the importer), it reports diffs that are not the build's. Diff against
    `git merge-base HEAD origin/main` (or the sub-stage's base commit) instead.
  - An OPEN, strict-xfail product finding reads the same data: tests/audit/test_audit_20260923_cpm.py:216-300
    A0923-CPM-002 ("the importer drops MS Project's unassigned-work placeholder booking (ResourceUID -65535) and with it the
    only record of an unresourced task's split", UID 7262 finishes 3-4 working days early; 46 finishes across the corpus).
    If that finding is ever fixed in the product, the importer starts reading -65535 bookings with `_timephased_pieces`
    (zero blocks only; M1 §3c: 2 pieces where MS Project draws 3 on 5541/5540) — two DIFFERENT split rules in one repository
    on the same blocks. The design should name A0923-CPM-002 and say which rule wins then. (Its docstring cites
    `importers/mspdi.py:1224`; the line is 1277 today — stale reference, TEXT.)
  - Scope (not a fall): "The PRODUCT is NOT touched" (§2) is true of importers/engine only. POLARIS² imports
    `web/onepager_actions` (web/app.py:267), which uses `reports/session_payload`; and `reports/onepager.py`, `pptx.py`,
    `pdf.py`, `onepager_compare.py` are POLARIS²'s One-Pager modules too (web/app.py:661, web/onepager.py:80). The 13th
    record cell and every painter change are POLARIS² One-Pager changes; the guards the design keeps (H_CENSUS,
    test_record_2_2) are the right ones, but the sentence should say "the importer and the engine are not touched".

---------------------------------------------------------------------------------------------------------------------
## NEW PREMISES (not in the design's list) found FALSE
N1 FELL — "Validating the unassigned bookings in `_refuse_unread_assignments` is a free companion of reading them"
   (design §2 Option A FILES: "which must then also VALIDATE the unassigned bookings it starts reading"). EXECUTED: with
   the head's refusals applied to ResourceUID < 0 bookings, `test_a_bad_value_where_the_product_passes_over_it_refuses_nothing
   [an assignment of no resource, whose work is not a span]` goes red ("The assignment of resource -1 … carries a <Work>
   that cannot be read."): LODESTAR would refuse a file POLARIS² reads. And the validation reaches fields the segments
   never use (Work, RemainingWork, Units, LevelingDelay, Type-5 values, baseline Cost, ActualCost — schedule_read.py:
   1123-1146). WHAT IS TRUE: zero real committed files are affected (P9), so the choice is a RULE, not a cost: either
   (V) refuse more — move the case from `_G14_READ_BY_BOTH` to the refused set BY NAME, add the refusal to the docstring's
   "refuses MORE" list and CONTRACT G14; or (L, narrower) read ONLY the Type 1/2 blocks of unassigned bookings for
   segments and, on a block that cannot be read, WITHHOLD the task's segments (draw as today) and say so in a note —
   no new refusal, the G14 pin unchanged. The design must pick and say why. (Lead ruling.)
N2 FELL — "The docs that move are CONTRACT D6, lodestar/README.md, the ADR, LESSONS" (design §2 A). The reader's own
   module docstring (schedule_read.py:5, 9-13, 76-80) and `_refuse_unread_assignments`' docstring/comment (1114-1115,
   1121) state invariants the departure breaks ("never a derived one", "an assignment of no resource … so does this
   module", "none of it feeds a number here"); they are not in the list and no test pins them (prose only — QC rule:
   load-bearing data with nothing asserting it). They must change in the same commit as the reader.
N3 UNDECIDED (a class, not an instance) — "The reader's calendar is the right calendar for the gap rule." The reader
   builds the product's single-pattern calendar: recurring exceptions, exception working times and alternate work weeks
   are NOT read (schedule_read.py:54-58; `_exception_range` drops a recurrence, 701-719). On the operator's file the
   calendar of all four split bars and of 1,413 tasks with blocks (UID 3, "Dynetics Standard") carries recurring exceptions
   and exception working times (probes/PA2/p_cal.py, p_cal3.py: Memorial Day / July 4th / Labor Day / Thanksgiving to
   2019, Christmas recurring 2011-2025, two working-time exceptions). A hole whose only "working" day is an unread
   recurring holiday would draw a gap MS Project does not. Probed for Christmas 2024 (p_xmas.py): the reader's calendar 3
   DOES hold 2024-12-25 as a holiday (from another exception) and no false-gap candidate exists on this file. So no
   instance found; the class is a candidate for P2's "34th task" and for other operators' files. What would settle it:
   P2's per-UID diff against MPXJ's getWorkSplits, with the gap days of each disagreement checked against the calendar's
   raw exceptions.

## Not mine, seen in passing (for the lead; no verdict)
- The crude prototype rule gives 27 split tasks on the operator's file and on the committed intake Large_Test_File.mpp,
  29 on the fuse_ltf golden, 100 on Large_Test_File2 / SRA Large Test File2 — the count is sensitive to the rule (M1: 33
  with zero blocks + calendar holes). P2's diff must be run per UID, not per count.
- M1 §4's reading that the fuse_ltf golden is MPXJ-written holds (`<Name>project.xml</Name>`, standalone="yes", LastSaved
  2026-07-15): the golden is a conversion, so P10 (MS Project's own Save-as-XML) stays UNVERIFIED.

## Files
probes/PA2/p8_bridge.py, p8.out, ltf_intake.xml (bridge output of the COMMITTED intake .mpp, non-CUI), direct/ (direct
converter output + views sidecar); proto/schedule_read_proto.py, proto/PATCH.diff; p9_population.py, p9.tsv, p9.log,
p9_pass2.py, p9b.tsv, p9b.log; run_tests_with_proto.py, t_HEAD.log, t_V.log, t_L.log, t_V2.log; p11_time.py, p11.out;
p_cal.py, p_cal3.py, p_xmas.py.

## Hygiene
The tree stayed clean (`git status --short` empty; schedule_read.py sha256 e49c5cf9… unchanged). One side effect, undone:
the HEAD run of `test_the_modules_import_and_read_with_nothing_but_the_standard_library` starts `python -I -S`, and `-I`
ignores PYTHONDONTWRITEBYTECODE, so it wrote 4 untracked .pyc under src/schedule_forensics/{,reports/}__pycache__ (none
existed before); they were removed. A later probe that runs that test in a measured tree should expect it.
