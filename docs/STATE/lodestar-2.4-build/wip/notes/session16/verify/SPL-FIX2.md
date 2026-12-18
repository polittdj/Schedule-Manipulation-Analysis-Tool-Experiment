# SPL-FIX2 — fixer after verifier 2 (SPL-V2), lane SPL (C', LAW 2), lead A182 — notes AS I GO
Started 2026-12-11T09:46Z. T = build/wt/SPL (HEAD e0a0c215, staged lane + unstaged predecessors' edits).
Read whole: _COMMON-S16.md, STAGE-RULES.md, LEAD-RULINGS-A181.md, LEAD-RULINGS-A182.md (R-101..R-121), lanes/SPL.md (with the R-121
amendment), SPL-V2.md / .json / RETURN, SPL-FIX1.md (all six instances) + RETURN, SPL-RV1-RETURN, SPL-V1.md / RETURN, S0, S1, C2A.
Import proof: schedule_forensics -> /tmp/claude-0/s/194192913051/scratchpad/build/wt/SPL/src/schedule_forensics/__init__.py
T at start: `git diff HEAD | sha256sum` = 126b8854…e350 (= SPL-V2's verified tree). Snapshots: scratch/SPL-FIX2/start_diffHEAD.patch,
schedule_read.PRE.py, test_schedule_splits.PRE.py. Scratch: build/scratch/SPL-FIX2/ (SPL-V2's scratch SURVIVED: reproducers reused).
Owned (R-121): F1, F2 (CENSUS FIRST; STOP with a list if any committed paused task would newly withhold), T-A..T-D, TX-A, TX-B. NOT N1-N3.
## status
- in progress: reading the reader's calendar code; reproducing F1, F2, T-A..T-D on T unchanged.
## REPRODUCED FIRST (T unchanged, 09:50-10:05Z; SPL-V2's scripts, which survived)
- F1 overflow.py head: O1, O2, O5 "RAISED OverflowError: date value out of range" — PAUSED AND ONE RUN alike; base: every case reads.
- F2 overlap.py: V1 reader "NO (one run)", MPXJ STOP (Wed 08-12, Thu, Fri worked); V2-V6 reader == MPXJ. REPRODUCED.
- demo_surv.py: M6 (3 shapes) unmutated split / mutant one run; M13 unmutated withheld UNREADABLE / mutant "RAISED Overflow";
  M23 unmutated "() ''" / mutant "RAISED OverflowError". demo33.py: M33 long THEN short unmutated withheld / mutant segments 2
  (MPXJ: STOP long-then-short, NO short-then-long: the LATER exception's hours). ALL REPRODUCED.
## QC-3 — the plan's premises, attacked on the unchanged tree
- Q1 THE CLASS BESIDE F2 (probe_d0.py, MPXJ = V2's P2.java + mpxj_verdicts): DayType-0 entries (the older form of an exception)
  with NO <Exceptions>: D1 "DayType-0 off Wed-Fri THEN DayType-0 work Wed" reader NO / MPXJ STOP = THE SAME HIDDEN STOP; D2 reversed
  equal; D3/D4 two working DayType-0 Wednesdays: reader WITHHELD (by _DayHours._add's None), MPXJ order-dependent (STOP / NO).
  E1 two working <Exception>s long/short: reader withheld, MPXJ STOP; E2 same over a whole Wednesday: both STOP; E3 alike holidays
  overlapping: both NO; E4 no overlap: both STOP. => F2's class is "two ENTRIES that give one date unalike", DayType-0 days among
  them (they are read as exceptions by MPXJ where a calendar has no <Exceptions>; where it has, _dated_days_agree already refuses
  a DayType-0 day the exceptions do not give alike). R-121's own words: "an order-dependent reading is not one".
- Q2 THE RULE'S REACH, CENSUS FIRST (census_f2.py; prototype proto_f2.py patched over _read_calendar in memory; SPL-V2's cache of
  the 72 committed schedules = 29 .mpp bridged + 43 tracked MSPDI, verified: index 72 = 29 + 43, git ls-files .mpp 29):
  "TOTAL files 72 | tasks moved 0 | calendars with a same-date pair 403 | calendars unalike 0". Every file "moved 0".
  TEETH (census_teeth.py: the BLUNT rule — any date given twice, alike or not): "tasks moved 1716 | calendars unalike 403"
  (LTF family 151-162 per file). => NO committed paused task newly withholds: no STOP (R-121's condition), build it.
- Q3 every F1 raise is inside the calendar's ONE parse (_read_calendar, reached only through _CalendarFile.read): the stepping
  sites are _dated_days_agree (last + 1 day) and _recurrence_falls_on (day + 7 days); _days_read / _judging_calendar / _DayHours
  step only inside a period; _a_working_day_between steps only when a day lies between; _a_whole_working_day_in steps back
  only from a block's midnight (blocks before 1985 are not read). To be shown by test + V2's hostile.py after the fix.
- Q4 after F2, `_DayHours._add`'s "two working entries that disagree" branch is UNREACHABLE (a calendar on which it would fire
  is not allowed: the same materialized days) — M33 becomes equivalent; T-D's test must be seen red on M33 BEFORE F2 lands.
(correction: the REPRODUCED heading's times were estimated; the reproductions ran 09:47-09:55Z by `date -u` around them.)
## TESTS FIRST (09:56-10:03Z) — tests/reports/test_schedule_splits.py (+ one line group in test_schedule_read.py); no assert edited
- CASES + JUDGED: T-A "no work from 08:00 one working day to 08:00 the next is a stop", "... Friday 08:00 to Monday 08:00 ...";
  T-C "a pause on the last day a date can name is judged with no date stepped past it" (9999-12-31 09:00-10:00, one run);
  T-B "a Value with more digits than a span can mean withholds the task and refuses no file" (PT + 1,000,001 nines + H) — CASES
  only; its reason pinned in test_schedule_read.py _WITHHELD_CASES (SEGMENTS_UNREADABLE).
- HOURS_UNREAD (T-D): "a pause on a day two working exceptions give different hours", "... two working DayType-0 entries ...".
- _NOT_ALLOWED (F2, F1; R-114's frame: task 1 on the base splits, task 2 withheld, task 3 one run judged): unalike range-then-
  working-day; the same as DayType-0 entries; two working exceptions different hours (away); working day on an ignored weekly
  holiday's Wednesday; working day an ignored yearly holiday gives PAST its period; working day inside an every-second-Wednesday
  holiday (cannot tell -> given); two unread recurrences unalike whose periods meet; the same with a third between; F1 9999 exception
  beside its DayType-0 twin; F1 "last Friday" recurrence on 9999-12-31.
- _ALLOWED (over-withhold side): alike range + holiday in it; two working exceptions same hours; working day inside an ignored
  weekly holiday's period off-pattern; working day inside an every-second-day holiday on a day it does not give; an ignored
  recurrence in the last week of 9999 whose pattern misses its first day (the span clamped, never stepped past).
- MPXJ on EVERY new document (mpxj_new.py -> mpxj_new.out; P2.java + mpxj_verdicts, an oracle independent of the reader): T-A both
  SPLIT exactly as written; T-C one run; HOURS_UNREAD both: MPXJ SPLIT at 08-12 (the later entry's hours); every NOT_ALLOWED (10) and
  ALLOWED (5) document: task 1 and task 2 SPLIT at Wednesday, task 3 one run ("task 2: SPLIT 03-03" x 15).
- RED FIRST: on T's src unchanged (red_pre.out): "6 failed, 105 passed" (the first six NOT_ALLOWED: F2 x4 task 2 "() ''" or split, F1 x2
  OverflowError at read); on a copy with the PRE reader (pre/src, __file__ printed) after all cases were written (red_pre2.out): the
  ten NOT_ALLOWED R-121 cases "FAILED" — "9 failed" + the third-between case "1 failed". CASES / HOURS_UNREAD / ALLOWED additions:
  green on PRE by design (teeth only, their reds are the mutants below).
## BUILT (10:00-10:03Z) — src/schedule_forensics/reports/schedule_read.py only
- F1: `_CalendarFile.read` takes OverflowError like _NotAllowed (the calendar's record None: no pause judged on it; a one-run task as
  before). The ONE site every calendar parse passes through.
- F2: `_one_reading_a_date(dated, exceptions)` called last in `_read_calendar` -> _NotAllowed. Days compared: each day `_days_read`
  gives an entry (DayType-0 and exceptions); for an UNREAD recurrence, each read day of another reading inside its span that its
  pattern gives (`_gives`: daily every Period-th day; Period > 1 weekly/monthly -> None = counted as given), the span stretched by
  `_RECURRENCE_REACH` (8 x 366 days, clamped at date.max) where its pattern misses its first day (MPXJ's first day past ToDate,
  SPL-FIX1's R-111 Q6); two unread recurrences read unalike whose spans meet -> not allowed (one sweep against the furthest reach:
  proof in the comment — while no unalike pair has met, two spans that share a day are alike). A first draft kept a second-best
  "unlike" reach: shown dead by that argument and removed before the campaign.
- First draft stretched the span unclamped: O3 of SPL-V2's overflow.py (an ignored last-Friday recurrence 9999-12-25..31) then went
  withheld though it read before — clamped (min(REACH, date.max - last)): O3 reads as before. Kept by an _ALLOWED case + mutant MF2h.
- TEXT: TX-A (module docstring "The rule": day sets and hours from the RECORD, `_judging_calendar` / `_DayHours`); TX-B ("refuses
  NOTHING and raises nothing", with R-121's not-allowed date; the allowlist comment now names the IGNORED / unread-working shapes and
  R-121's order-dependent pairs); the allowlist paragraph gains R-121's two conditions; `_DayHours` docstring: the disagreeing-hours
  branch is now a second guard; `_CalendarFile.read` docstring (F1). Test docstrings: "Seen red" lines for R-121 (NOT_ALLOWED,
  ALLOWED, CASES, HOURS_UNREAD).
## GUARDS after the build (10:00Z)
- overflow.py (after): O1, O2, O5 PAUSED withheld HOURS_UNREAD, ONE RUN "segments 0 withheld ''" (no raise anywhere); O3 / O4 as before.
- overlap.py: V1 and V2 WITHHELD (V2: MPXJ NO — the accepted over-withhold of an order-dependent pair); V3-V6 as before.
- probe_d0: D1-D4, E1, E2 WITHHELD; D5, E3 NO; E4 STOP — as before where no date is given twice unalike.
- PRE vs NOW, the BUILT code (pre_vs_now.py, repr of every task + notes, 72 committed schedules): "files 72 tasks 28173 | files differing
  0 | split 695 | withheld {reversed: 9, outside: 1}" (HOURS_UNREAD 0).
## in progress (10:04Z): mutant campaign mutants.py on the copy scratch/SPL-FIX2/m (src + tests copied from T, the rest symlinked)
-> mut/results.jsonl, mut/run.log. Next: M33 on the PRE reader (T-D red BY NAME before F2), census on the built code, hostile.py,
fuzz seeds, the gate (every test file naming a changed name), 3.10 probe, RETURN.
## MUTANT CAMPAIGN (10:04-10:20Z; mutants.py, copy scratch/SPL-FIX2/m; mut/results.jsonl, mut/run.log; the copy restored and checked
## after each — its schedule_read.py == sr.FINAL.py, diff -rq src clean). CONTROL "229 passed". Each run = test_schedule_splits.py whole.
- RED BY NAME: M6 (2: both "08:00 to 08:00" CASES) · M13 (the Value CASES) · M23 (the 9999 CASES + its JUDGED) · MF1 OverflowError not
  caught (the two F1 NOT_ALLOWED) · MF2a the check removed (8 NOT_ALLOWED) · MF2b DayType-0 left out (the DayType-0 NOT_ALLOWED) · MF2c
  unread-vs-read-day removed (3) · MF2d cannot-tell taken as not given (every-second-Wednesday) · MF2e span not stretched (yearly past
  its period) · MF2f unread-vs-unread removed (2) · MF2g (as written it dropped the recording: 6 NOT_ALLOWED) · MF2g2 the BLUNT
  over-withhold, any date given twice (10: the twin's committed XML, the five LTF-family bridges, the four bars, three _ALLOWED alike
  cases) · MF2h no clamp (the _ALLOWED 9999 recurrence) · MF2i daily gives every day (the _ALLOWED every-second-day) · MF2j Period
  told by pattern alone · MF2k furthest not kept · MF2l stretched on the wrong side.
- M33: SURVIVED on the final tree = EQUIVALENT (Q4, by construction: a calendar whose entries give one day two times is not allowed
  before any _DayHours is made). Its teeth: m33_pre.py on the PRE reader (copy pm/): CONTROL "9 passed"; M33 "2 failed" = both T-D
  HOURS_UNREAD cases BY NAME. Double mutant M33 x MF2a on the final tree: "10 failed" incl. both T-D cases.
## more guards after the build (10:18-10:22Z)
- hostile.py (SPL-V2's 20 cases) on T: verdicts identical to SPL-V2's out/hostile.out (timings only; H15 10,000 exceptions + twins
  0.82 -> 1.18 s); no raise.
- FUZZ (SPL-V2's fuzz.py COPIED into scratch/SPL-FIX2/fz so V2's outputs are not overwritten): seeds 1-4, 11, 13, 28, 40, 43 HIDDEN 0;
  BUT seeds 20, 21, 23, 27, 36: HIDDEN 1 / 1 / 3 / 2 / 1 — REFUTES "F2 closed by the unalike rule". Classified (s23_014, tasks 4/6/7 on
  project calendar 2): THREE NON-WORKING entries, all ALIKE — an unread yearly holiday (2nd Monday of March = 03-10) INSIDE a plain
  holiday range 03-09..03-15 (and an every-second-week holiday): MPXJ STOPS (works days of the range after 03-10), the reader keeps the
  range off. => the lead's premise "ALIKE pairs are read alike by MPXJ" (R-121 F2: "most are presumably ALIKE pairs, which stay allowed")
  FELL for NESTED / partly overlapping ranges. Working hypothesis (UNVERIFIED, from the shapes): MPXJ finds a date's exception as the
  LAST range starting on or before it, so a shorter range starting inside a longer one ends the longer one early, whatever the readings.
## THE FUZZ'S SURVIVORS, MEASURED FOR THE LEAD (10:22-10:29Z) — a NEW finding, NOT built (STOP, NOT RECORD)
- Whole fuzz, 44 seeds x 300 files (13,200 files, ~105,000 pauses; fz/, SPL-V2's generator unchanged, MPXJ = P2.java):
  BUILT tree (fuzz_all_built.log): HIDDEN 8 (SPL-V2's 18 on the base of this round), reader-raised 0, segments-differ 0, OVER 482;
  every HIDDEN classed "overlap" (s20_140 t7, s21_124 t5, s23_014 t4/t6/t7, s27_188 t4/t7, s36_067 t5).
- A STRICTER rule, PROTOTYPE ONLY (proto_f2b.py, installed over the built check in memory): among the entries MPXJ reads as exceptions
  (the <Exceptions>, else the DayType-0 days) a date given by two must be given by the SAME RANGE with the same reading (an unread
  recurrence's occurrence = a one-day range). Fuzz (fuzz_all_stricter.log): HIDDEN 0, raised 0; withheld +676 (243 where MPXJ
  stops, 433 where it does not — over-withhold on random hand calendars). CENSUS (census_f2b.py, 72 committed schedules, stricter vs
  built): "TOTAL files 72 tasks moved 0".
- Why not built: R-121 F2 says ALIKE pairs "stay allowed"; the stricter rule disallows some alike pairs (nested / partly overlapping
  ranges). That is a ruling's premise falling -> lead_ruling_needed. The built unalike rule stays (a subset; census 0).
- TEXT made true IN this change: `_one_reading_a_date`'s docstring and the allowlist comment say the nested-alike shape is still read
  otherwise and allowed — a limit not closed by R-121 (it would otherwise claim "reads the same way, or not allowed").
## TABLE / UNTOUCHED (10:30Z): splits_oracle.py, GapSplits.java, web/*, progress_* and deck_exports test files: no diff from me
(git diff --stat); test_lodestar_stopped_tasks.py's diff vs HEAD == the start snapshot's (sha 20430af1…, the predecessors'). The
table's diff vs the lane's base stays R-99's five tasks (SPL-FIX1-RETURN, carried); its regeneration test runs in the gate below.
## campaign copy vs final tree: schedule_read.py code-equal by AST, docstrings aside (only docstrings / comments edited after it).
## in progress (10:30Z): the gate, gate/run.sh -> gate/SUMMARY.txt (25 test files, one per run).
## GATE (10:30-10:54Z; gate/run.sh, one file per run, gate/SUMMARY.txt + *.out; -rs: no skip in the splits file -> the Java
## regeneration ran, table DIFFS 0 asserted)
splits 229 passed · read 409 passed (396 + 13: 10 NOT_ALLOWED + 2 HOURS_UNREAD + the Value case) · stopped_tasks 22 · lodestar_schedule 28 ·
progress_layout 109 · progress_exports 167 · deck_exports 30 · bounds 12 · intake 38 · schedule_actions 44 · restore_api 15 ·
deck_fallback_schedule 28 · deck_layout 23 (352 s, loaded machine) · page_space 203 · schedule_model 6 · schedule_shapes 8 ·
schedule_tables 15 · pptx_libreoffice_interop 21 · schedule_slack 127 · task0 10 · session_payload_schedule 94 · mpp_bridge 263 ·
onepager_deck 48 · lodestar_server 197 · test_lodestar_pyz "2 failed, 34 passed" = test_committed_pyz_is_byte_identical_to_a_fresh_build,
test_members_are_exactly_the_allowlist_and_each_is_its_source_verbatim: lockstep, REBUILD NEEDED.
ruff check . "All checks passed!"; ruff format --check . "2253 files already formatted"; mypy src/ "Success: no issues found in 195
source files"; bandit -q -r src exit 0.
3.10.20 -I -S -B (py310/, a copy of the module): the 20 new test documents and probe_d0's 9 read as on 3.13 (T-A split 2, T-C one run,
T-D withheld, NOT_ALLOWED task 2 withheld / task 3 judged / no raise on F1's, ALLOWED split); non-stdlib []; compile ok.
ANTI-WEAKENING: test_schedule_splits.py vs its start copy — only docstring lines rewritten (extended "Seen red" lines); test_schedule_read.py
— additions only. No assert changed: pins_moved none. One stray .pyc (reports/__pycache__/schedule_read.cpython-313.pyc) removed.
T: git status the same 11 files; `git diff HEAD | sha256sum` f7f086ce… (start 126b8854…).
The proxy's www.google.com:443 refusals during the gate: TRACED — a Chromium whose parent is another agent's
`xvfb-run … python drvM.py runs-FXb.json …/scratch/HOT-FIX1B/outFXb` (ps, 10:33Z). Not mine.
## UNVERIFIED
- MS Project's OWN reading of every hand-built shape of this round (MPXJ is the oracle; the order-dependence and the nested-range
  behaviour are MPXJ's, MS Project's is not measured). The operator's file (R-101). MPXJ's lookup rule (hypothesis above, not read in
  its code). That no pattern skips more than eight years (_RECURRENCE_REACH: reasoned from 29 February; an impossible pattern such as a
  yearly 31 April never falls, and what MPXJ does with it is not measured).
## STATUS: DONE for R-121's eight (F1, F2 as ruled + its DayType-0 sibling, T-A..T-D, TX-A, TX-B); STOP for the lead on the fuzz's
## survivors (nested ALIKE ranges). 2026-12-11T10:55Z. REBUILD NEEDED.

# R-123 (the SUCCESSOR of fixer 2, same id SPL-FIX2) — STRICT F2: no date of a consulted calendar covered by more than one entry
Started 2026-12-11T10:56Z. Read whole: _COMMON-S16.md, STAGE-RULES.md, LEAD-RULINGS-A181.md, LEAD-RULINGS-A182.md (R-101..R-123),
lanes/SPL.md (with the R-121 / R-123 amendments), SPL-V2-RETURN + SPL-V2.json (findings, mutants, entries), SPL-FIX2.md + RETURN (above).
Import proof: schedule_forensics -> build/wt/SPL/src/schedule_forensics/__init__.py.
T at start: `git diff HEAD | sha256sum` f7f086ce… (= fixer 2's end). Snapshots: scratch/SPL-FIX2/r123/{schedule_read,test_schedule_splits,
test_schedule_read}.START.py, start_diffHEAD.patch (START == sr.FINAL2.py byte for byte).
## status (R-123) — STOP for the lead, 11:12Z. NOTHING in T edited by me (git diff HEAD sha f7f086ce… before and after).
## REPRODUCED FIRST (T unchanged, 10:58Z) — r123/survivors.py, MPXJ = P2.java RE-RUN now on the five files (r123/survivors_p2.txt)
- "HIDDEN 8 of 8": s20_140 t7, s21_124 t5, s23_014 t4/t6/t7, s27_188 t4/t7, s36_067 t5 — reader ONE RUN '', MPXJ STOP. REPRODUCED.
- Shapes (r123/shapes.py): s20 an unread weekly holiday (Sun/Mon/Wed) giving days inside a holiday range; s21 a one-day holiday inside a
  holiday range (+ an unread monthly); s23 an unread yearly 2nd-Monday-of-March inside a daily holiday range (+ an every-second-week
  holiday whose span meets the range); s27 a WORKING 2-day range inside a WORKING 7-day range, alike; s36 an every-second-week holiday
  span over a holiday range. All: two DIFFERENT entries covering one date.
- MPXJ's mechanism, READ (javap -c org.mpxj.ProjectCalendar.getException, mpxj-16.2.0): a hand-written BINARY SEARCH over the expanded,
  sorted exceptions, each probe judged by LocalDateHelper.compare(from, to, date). Two different ranges that overlap break the list's
  monotonicity, so the answer turns on where the probes land (the order- and nesting-dependence the fuzz saw). Identical ranges (an exact
  duplicate; a recurrence's one-day occurrence equal to a one-day exception) do NOT break it: every probe of either gives the same answer.
## QC-3 — the ruling's premise "the simplest form = the prototype's measurement (census 0)" ATTACKED, and it FELL
- My implementation of R-123's words (r123/strict.py variant A: a date covered by MORE THAN ONE entry, exceptions else DayType-0 days,
  an unread recurrence's occurrences each a one-day entry — enumerated per pattern, a day it cannot tell = its whole span —, R-121's
  unalike-spans rule dropped as subsumed) — CENSUS (r123/census.py A -> census_A.out): "TOTAL files 72 | tasks moved 1401 | calendars 634
  not allowed: built 0 strict 46". The full STOP list: r123/census_A_list.txt (file, Unique IDs, calendar, every date covered twice with
  its two entries). 11 files, all the Large Test File family (the .mpp twins, LTF2, Leveled, SRA, the fuse_ltf / ssi_uid152 goldens):
  the PROJECT calendar 3 — a yearly Christmas recurrence 2011-12-25..2025-12-25 (Occurrences 15) AND one-day Christmas holidays on
  2020/2023/2024/2025-12-25; a yearly first-Monday-of-September 2011..2019 AND a one-day yearly 2018-09-03. Per file 119-135 paused
  tasks newly WITHHELD, e.g. Large_Test_File.mpp 135 = 26 now split + 109 now one run (shaded bars that would lose their shading),
  Unique IDs 605, 621, …, 3849, 3858, 5540, 5541, 5543 … (the operator's four bars among them; the table, regenerated DIFFS 0, says
  those split exactly as the reader does today: guard (2) and the four-bars test would go red). Hard_File family: 1 calendar not
  allowed each, 0 tasks moved.
- WHY the prototype measured 0: proto_f2b's carve-out — a date covered twice by the SAME RANGE with the SAME reading (an occurrence =
  a one-day range) is allowed. That carve-out is exactly the committed shape, and per MPXJ's binary search it is harmless.
- VARIANT B MEASURED (strict.py DUPLICATES_ALLOWED: no date covered by two DIFFERENT entries — a different range or a different
  reading; an exact duplicate is one entry written twice): census_B.out "tasks moved 0 | calendars … strict 0".
- FUZZ, the reader against MPXJ's SAVED verdicts on SPL-FIX2's 13,200 files (r123/fuzz_eval.py; START reproduces fixer 2's built
  numbers exactly): START HIDDEN 8, OVER 482, withheld(mpxj no) 20,385 | A HIDDEN 0, OVER 370, withheld(mpxj no) 21,238 (+853) |
  B HIDDEN 0, OVER 464, withheld(mpxj no) 20,724 (+339). reader-raised 0, segments-differ 0 in all three.
- HAND documents in the test module's own frame (r123/hand.py -> hand.out; MPXJ P2.java on each): H1 a holiday on the FIRST day of a
  holiday range: START one run, MPXJ STOP = HIDDEN; A and B WITHHELD. H2-H8 (other nestings: middle, written first, weekly / yearly /
  every-second-week / monthly occurrences inside a range, nested working ranges): MPXJ no stop on these instances; A and B WITHHELD
  (fail closed). H9 two identical ranges, H10 a yearly holiday + a one-day holiday on its date (the reference file's shape), H12 R-121's
  ALLOWED "two working exceptions the same hours": A WITHHELD, B judged (MPXJ STOP = reader SPLIT). H11 R-121's ALLOWED "a holiday range
  and a holiday in it": WITHHELD under A and B (R-123's words move that pin either way).
## NOT BUILT (STOP, NOT RECORD): R-123 says "the census re-run (0, or STOP with the list)" — the ruling's form moves 1,401 committed
## tasks. LEAD RULING NEEDED: (A) as worded (the list above), or (B) the form whose census is 0 and whose fuzz hidden is 0.
## If (B): the build is strict.py's B in src (renamed _one_entry_a_date, R-121's check replaced), the pin H11 moved BY NAME (_ALLOWED ->
## _NOT_ALLOWED, R-123), the 8 survivors' classes as _NOT_ALLOWED cases (H1 the hidden-stop witness; the fuzz files' shapes
## minimised with MPXJ re-run), H9/H10/H12 as _ALLOWED duplicates, mutants (rule removed; duplicates taken as different; an occurrence not
## counted; a cannot-tell span not counted), census, PRE vs NOW, hostile timing, gate. UNVERIFIED: the prototype's hostile timing
## (H15-style) — fuzz eval 26-29 s for all 13,200 files under each variant; MS Project's own reading of any overlap (MPXJ only).

# R-124 (the NEXT successor of fixer 2, same id SPL-FIX2) — build FORM B (no date covered by two DIFFERENT exception entries)
Started 2026-12-11T11:11Z. Read whole: _COMMON-S16.md, STAGE-RULES.md, LEAD-RULINGS-A181.md (C' rulings R-80/83/85/90/95/99 whole,
the rest by heading), LEAD-RULINGS-A182.md (R-101..R-124; C' ones whole), lanes/SPL.md (with R-121/R-123/R-124 amendments),
SPL-FIX2.md + RETURN (above, both halves), the r123 scratch (strict.py, census.py, fuzz_eval.py, hand.py, survivors.py).
Import proof: schedule_forensics -> build/wt/SPL/src/schedule_forensics/__init__.py.
T at start: `git diff HEAD | sha256sum` f7f086ce… (= the R-123 STOP's end). Snapshots: scratch/SPL-FIX2/r124/{schedule_read,
test_schedule_splits,test_schedule_read}.START.py, start_diffHEAD.patch (schedule_read.START == r123/schedule_read.START byte for byte).
## REPRODUCED FIRST (T unchanged, 11:14Z): r123/survivors.py -> "HIDDEN 8 of 8" (s20_140 t7, s21_124 t5, s23_014 t4/6/7, s27_188 t4/7,
## s36_067 t5: reader ONE RUN '', MPXJ STOP). MPXJ P2.java RE-RUN on the five files now (r124/survivors_p2.rerun.txt): identical to r123's.
## QC-3 — the plan's premises, attacked (11:14-11:20Z)
- P1 MPXJ keeps a plain range (no Type, or daily of frequency 1) as ONE entry and makes every other recurrence ONE-DAY entries, one
  per date: READ by me (javap -c org.mpxj.ProjectCalendarException.getExpandedExceptions, mpxj-16.2.0) — HELD. So form B's key is
  (first, last, reading) for an entry read as a range, (day, day, reading) for a recurrence's day. (A daily with NO Period: MPXJ's
  getInt(null) = 0 != 1 -> expanded; the reader keys it as a range: only ever MORE refusals — a one-day entry inside it differs.)
- P2 "build the prototype (strict.py B) as is" ATTACKED on cost: it ENUMERATES an unread recurrence's days over its whole span.
  r124/enum_cost.py (a weekly every-day holiday recurrence 1985..9999, allowed both ways): strict.py B 5.53 s for TWO such entries
  (~2.8 s each, linear: 200 -> ~9 min at the upload door); the built check 0.01 s for 200. FELL -> built WITHOUT enumeration: R-121's
  own unread handling kept (an unread recurrence's days checked only against the days the entries read, by bisect; two unread
  recurrences read unalike whose spans meet refused outright) with the key made form B's. Consequence measured below: the same
  hidden 0, a few more fail-closed refusals than the prototype on random hand calendars (+433 vs +339; START already refused those
  94 for meeting spans — none is NEW relative to START: fuzz_pair "judged->withheld 676", nothing else).
- P3 DayType-0 days: kept in the compared entries beside the exceptions ([*dated, *exceptions], as START), not strict.py's
  "exceptions else dated": keeps START's unread-recurrence-vs-DayType-0-day check (MPXJ ignores DayType-0 where <Exceptions> exist,
  the reader reads both). Census below decides it costs nothing on committed files: 0.
## BUILT (11:15Z) — src/schedule_forensics/reports/schedule_read.py: `_one_reading_a_date` -> `_one_entry_a_date` (form B; the call in
## `_read_calendar`); TEXT made true in the same change: the module docstring's allowlist sentence, the allowlist comment (R-121's
## "a limit not closed" sentence now closed by R-124), `_DayHours`' and `_read_calendar`'s docstrings.
## MEASURED after the build
- PRE vs NOW, 72 committed schedules (r124/pre_vs_now.py, PRE = r124/schedule_read.START.py, repr of every task + notes):
  "files 72 tasks 28173 | files differing 0 | split 695 | withheld {reversed: 9, outside: 1}" (HOURS_UNREAD 0). CENSUS 0 tasks moved.
- Calendars (r124/cal_census.py): "calendars 634, START refused 0, NOW refused 0, BLUNT (form A) 403" — the teeth: the census sees
  the 403 duplicate-holding calendars and form B allows each.
- FUZZ (r123/fuzz_eval.py, MPXJ's saved verdicts on 13,200 files): PRE (r124/pre/src) "HIDDEN 8, OVER 482, withheld(mpxj no) 20385,
  withheld(mpxj stop) 22374" (= fixer 2's numbers, re-run now); NOW "HIDDEN 0 (none listed), OVER 460, withheld(mpxj no) 20818,
  withheld(mpxj stop) 22617"; reader-raised 0, segments-differ 0 both. Per task (r124/fuzz_pair.py): {'judged->withheld': 676} only.
- The 8 survivors (r123/survivors.py on T): see below after the gate. hostile.py (SPL-V2's 20): verdicts identical to fixer 2's
  hostile_after.out (timings only; H15 0.79 s).
## TESTS (tests/reports/test_schedule_splits.py) — no assert edited
- _NOT_ALLOWED += 11 R-124 cases: "a holiday on the first day of a holiday range around the pause" (the HIDDEN-stop witness: PRE
  t2 one run, MPXJ splits), "a holiday on the last day of a holiday range", the MOVED pin, "a one-day holiday written before the
  holiday range it lies in", "two holiday ranges that overlap", "a working day inside a working range with the same hours",
  weekly / yearly / monthly recurrence giving a day inside a holiday range, "a holiday every second week whose span holds a holiday
  range", "two DayType-0 holiday ranges nested, in a calendar with no exceptions".
- PIN MOVED BY NAME: _ALLOWED["two exceptions that give one date alike: a holiday range and a holiday in it"] -> _NOT_ALLOWED[same
  name] (reason R-124: MPXJ's binary search over nested DIFFERENT ranges), its old home commented.
- _ALLOWED += "two identical holiday ranges", "a yearly holiday and a one-day holiday on a day it gives", the same written the
  other way, "two identical weekly holiday recurrences" (R-121's "two working exceptions ... same hours" kept).
- _YEARLY_21 moved up (defined before _NOT_ALLOWED uses it; its text unchanged).
- MPXJ on all 16 new / moved documents (r124/mpxj_r124.py -> mpxj_r124.out, P2.java + mpxj_verdicts): every one t1 SPLIT 03-03/03-04;
  03-06/03-14, t2 the same, t3 one run. Reader PRE: NOT_ALLOWED t2 SPLIT on ten, ONE RUN on the first (HIDDEN); NOW t2 WITHHELD on
  all eleven; ALLOWED PRE = NOW = MPXJ.
- RED FIRST (r124/red_pre.out; PYTHONPATH r124/pre/src = START's reader, __file__ printed): "11 failed, 64 passed" — exactly the
  eleven R-124 _NOT_ALLOWED cases BY NAME (the moved pin among them). NOW: CONTROL of the campaign "243 passed" (whole file).
## in progress (11:22Z): mutant campaign r124/mutants.py on copy r124/m (-> mut/results.jsonl, mut/run.log). Next: gate, 3.10, RETURN.
## MUTANT CAMPAIGN (11:22-11:42Z; r124/mutants.py on copy r124/m, whole test_schedule_splits.py per mutant; mut/results.jsonl,
## mut/run.log; the copy restored and cmp-equal to T's schedule_read.py after). CONTROL "243 passed". ALL 22 RED BY NAME:
- MB1 the rule back to R-121's unlike readings (R-124 REMOVED): 11 = all eleven R-124 _NOT_ALLOWED cases BY NAME.
- MB2 an unread recurrence's day inside a range: only its reading compared: the weekly / yearly / monthly / every-second-week cases.
- MB3 a day it cannot tell taken as not given: "a holiday every second week whose span holds a holiday range" + R-121's every-second-Wed.
- MB4 any date covered twice refused (R-123's FIRST wording, form A): the twin's committed XML, 5 LTF-family .mpp bridges, the four
  bars, _ALLOWED "DayType-0 days the exceptions give", "two working exceptions ... same hours", "two identical holiday ranges".
- MB5 an occurrence never equal to a one-day exception: the same committed 7 + "a DayType-0 holiday a yearly recurrence gives", both
  new yearly+one-day _ALLOWED cases.
- MB6 two unread recurrences read alike refused where their spans meet: the committed 7 + "two identical weekly holiday recurrences".
- MB7 a range told by its first day only: "a holiday on the first day ..."; MB8 by its last day only: "a holiday on the last day ...";
  MB9 a range told without its hours: R-121's "two working exceptions that give one date different hours"; MB10 DayType-0 days left
  out: both DayType-0 cases.
- R-121's campaign RE-RUN against the new function: MF2a the check removed (19: R-121's 8 + R-124's 11), MF2e, MF2f (2), MF2h, MF2i,
  MF2j, MF2k, MF2l, MF1 (2), and T-A/B/C's M6 (2), M13, M23 (2) — each RED BY NAME (results.jsonl). (MF2b/c/d/g/g2 of the old
  function are replaced by MB10/MB2/MB3/MB4.)
- Teeth of the R-124 docstring "Seen red" lines written into both test docstrings: each named mutant above is red. VERIFIED.
## ENUMERATION COST (r124/enum_cost.py): see QC-3 P2. ## in progress (11:43Z): the gate (r124/gate/run.sh -> gate/SUMMARY.txt).
## GATE (11:43-11:53Z; r124/gate/run.sh, one file per run, gate/SUMMARY.txt + *.out). Test files naming a changed thing
## (`_one_entry_a_date` / `_read_calendar` / the case tables): test_schedule_splits, test_schedule_read — plus the lane's consumers.
splits 243 passed (no skip: the Java regeneration ran, table DIFFS 0 asserted; re-run after the format fix: 243 passed) · read 420
passed (409 + the 11 new NOT_ALLOWED cases through _WITHHELD_CASES) · stopped_tasks 22 · lodestar_schedule 28 · progress_layout 109 ·
progress_exports 167 · deck_exports 30 · mpp_bridge 263 · test_lodestar_pyz "2 failed, 34 passed" = the lockstep pair
(test_committed_pyz_is_byte_identical_to_a_fresh_build, test_members_are_exactly_the_allowlist_and_each_is_its_source_verbatim):
REBUILD NEEDED. ruff check . "All checks passed!"; ruff format --check . first "1 file would be reformatted" (my new DayType-0
case's line wrap) -> `ruff format` on that file (whitespace only) -> "2253 files already formatted"; mypy src/ "Success: no issues
found in 195 source files"; bandit -q -r src exit 0. The proxy's www.google.com refusals during the gate: not mine (as fixer 2 traced).
## FINAL MEASUREMENTS on the finished tree (11:49-11:52Z)
- r123/survivors.py on T: "HIDDEN 0 of 8" — all eight WITHHELD (HOURS_UNREAD), MPXJ STOP each (red first was "HIDDEN 8 of 8").
- PRE vs NOW (72 files / 28,173 tasks, every field + notes): vs START (r124) "files differing 0"; vs fixer 2's PRE
  (SPL-V2's verified tree) "files differing 0". Guard 3 vs the base e0a0c215 is therefore START's (SPL-V2: OTHER 0), carried.
- FUZZ final: HIDDEN 0, OVER 460 (PRE 482), withheld(mpxj stop) 22617 (+243), withheld(mpxj no) 20818 (+433); per task only
  judged->withheld (676).
- 3.10.20 -I -S -B (r124/py310: a copy of the module): the 16 new / moved documents read identically to 3.13; non-stdlib [].
- ANTI-WEAKENING: test_schedule_splits.py vs START — removed lines are only: two docstring lines (extended), _YEARLY_21 (moved up,
  text identical), the moved pin (re-added verbatim in _NOT_ALLOWED), one comment line. test_schedule_read.py untouched (cmp).
  No assert changed. PIN MOVED: _ALLOWED -> _NOT_ALLOWED "two exceptions that give one date alike: a holiday range and a holiday
  in it" (R-124). One stray .pyc in T removed. T: git status the same 11 files; `git diff HEAD | sha256sum` ede3c57c….
## UNVERIFIED: MS Project's OWN reading of nested / duplicate exceptions (MPXJ is the oracle); the operator's file (R-101); that no
## pattern skips more than eight years (_RECURRENCE_REACH, carried). NOTE for the lead: over-withhold +433 on random hand calendars,
## not the prototype's +339 — the 94 are told-recurrence pairs read unalike whose spans meet, which START (R-121) already refused;
## built that way to avoid strict.py's day enumeration (5.5 s per two such entries; r124/enum_cost.py). 0 committed tasks either way.
## STATUS: DONE (R-124 form B built, red first, mutants red by name, census 0, fuzz 8 -> 0). 2026-12-11T11:53Z. REBUILD NEEDED.
