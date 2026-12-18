# LEAD-RULINGS-A181 — session 15 (lead A181, Fable 5.2), 2026-12-10. Wins over every brief of this session.
(A176 … A180's rulings R-1 … R-73 stand except where this says otherwise.)

## R-74 (14:30Z) — ruling 16 is NOT built inside stage E's re-check; it goes to the operator (the synthesizer's X-01)
- What the notes say (read by the lead, 14:25Z): CONTRACT.md :998 "The delta basis (the operator's ruling 16; NOT built before
  stage C — its plan is attacked first)"; nothing of it is in `src/` (grep: 0 hits); R-48 and session14's NEXT-LEAD-PROMPT list
  "ruling 16" after stage E's re-check; the operator, 2026-12-05 01:14Z (S7-lead.md :133): "I don't want to do the finish
  variance now. We can come back to that later."; NEXT-SESSION.md :182 read that as deferring only the MS Project check — an
  earlier lead's reading, not the operator's words; NEXT-SESSION.md :249: questions O3 and O5 are to be asked "before ruling 16 is
  built" and were never asked.
- RULED: stage E's CHECK AREAS hold only lines of what IS built at the head. No agent builds any part of ruling 16 (C3, C4, C7,
  C8, C9). The R16 list stays in the work-list, marked "awaits the operator". The operator is asked ONE question (build it in
  2.5.0, or 2.5.0 ships without it) together with O3 and O5; until they answer, the default is: not in 2.5.0, and stage F's ADR
  and README say so in words. WHY: building a NUMBERS feature on unanswered operator questions is the failure QC-3 names
  (a plan executed on an untested premise), and it is not the lead's to decide what the operator asked to leave for later.
- THE OPERATOR ANSWERED (typed in this session, 2026-12-10 ~14:45Z / 9:45 AM ET). Asked: "Should LODESTAR 2.5.0 include the
  'Finish minus a date you pick, in working days' column (your ruling 16, the finish variance) — or ship 2.5.0 without it and do
  it later?" Answer, verbatim: "Don't do this now." So ruling 16 is NOT in 2.5.0: nothing of it is built in stage E or stage F;
  O3 and O5 are not asked now; stage F's ADR and README say in words that the delta basis is not in 2.5.0 (later, if the
  operator asks). R-48's "ruling 16" item is CLOSED this way; X-01 is closed.

## R-75 (14:55Z) — stage C's built NUMBERS / LAW 1 lines ARE in stage E (the plan attacker's P-25)
- R-48 names "every NUMBERS / LAW 1 line G1-G6" only; stage C (the studio, the server's doors, the disk, the Java bridge) was built
  on Opus in sessions 7-8 BEFORE G1. Read by the lead: NEXT-SESSION.md :56-57 "Law 1 and the numbers get their Fable attack in stage
  E"; :132-134 "stage E (the Fable attack on Law 1 and the numbers; the re-check of everything Opus built)". No later passage
  withdraws either. RULED: IN — areas E-07 (the server's doors) and E-08 (disk, temp folders, the Java bridge) are launched with
  the rest, and the "stage-C built" lines of E-05 and E-11 are checked like any other.

## R-76 (14:55Z) — stage E's shape in this session
- ONE Fable verifier (effort high) per check area E-01 … E-21 of `worklist.json` (version 2, after the two attacks and the fold),
  each in its own detached worktree at the head, under `briefs/_BRIEF-E-VERIFY.md`: refute with an independent oracle, mutants
  only in copies, FIX NOTHING. An area whose verifier reports a PRODUCT finding gets a SECOND Fable verifier that tries to
  refute each such finding from scratch (ADR-0564: the one second verifier on a NUMBERS / LAW 1 stage). Fixes are NOT in this
  workflow: the lead reads the confirmed findings and rules on the fix round (which files, which model, one commit per round).
- E-21 ("process lines") is not a seam: its verifier says, line by line, which area's check covers it, or checks it.
- UNVERIFIED by construction (no agent may claim otherwise): a real Firefox / Safari print (only Chromium is on this machine);
  "right against MS Project" for any number whose only oracle is the operator's machine.

## R-77 (15:20Z) — THE OPERATOR'S ANSWERS of 2026-12-10 ~10:15 AM ET (typed: "1 yes, 2 yes, 3 yes, 4 yes"), and what each makes owed
Asked in plain words (the lead's message of ~15:02Z); the questions are Q11, Q8, Q5, Q17 and Q14 of `worklist.json`.
1. Q11 — "Should LODESTAR's own pages force the CUI marking onto every printed sheet in any browser, the way POLARIS now does?"
   YES. OWED in 2.5.0 (LAW 1, a BUILD item): LODESTAR's pages get the print guard. Planned only after E-01 and E-02's verifiers
   return (a guard copied from a pattern the re-check then faults is waste); builder Opus high, then a Fable verify (LAW 1).
2. Q8 — "The Excel workbook's print header and footer say CUI even when the session is marked UNCLASSIFIED. Should they follow
   the session's marking?" YES. OWED (LAW 1 marking, `reports/xlsx.py` — shared with the product: the change is named in the
   ADR as a product change riding in #738, or goes to its own POLARIS pull request; the lead rules after E-02 returns).
3. Q5 — the Spanish banner ("Clasificada", the "No" missing, `web/i18n.py`): YES, in its own POLARIS pull request AFTER 2.5.0.
   Nothing in #738. Recorded for stage F's "after 2.5.0" list.
4. Q17 — "Chrome offers to translate the LODESTAR page. Turn that offer off?" YES. OWED in 2.5.0; planned after E-03 returns.
5. Q14 — not answerable on the operator's machine yet. Their words: "In the version of Lodestar that you last loaded on my
   computer, this was version 2.4 I believe, it does not show the shaded 'done' parts and the task bars also don't show where
   work stoppage occurred on tasks. I used Text 4 for the swimlane and Flag 13 to indicate if I wanted the task to be included
   in the onepager or not." They sent: an MS Project screenshot of Large Test File (Flag13 = Yes, swimlane TEST: 15 non-summary
   tasks, 4 of them drawn SPLIT with dotted gaps, the progress lines ending at the status-date line), their `.mpp`
   (sha256 b196f7b4…, NOT byte-identical to any of the five intake copies: their own edit — scratch only, never committed), and
   the deck their installed build made today (LODESTAR, "Prepared 2026-12-10 · data date 2025-02-07 · 18 items · 1 swimlane ·
   0 milestones · 18 activities": the 15 tasks plus 3 rows the MS Project view hides — the lead's reading: flagged SUMMARY rows
   at IDs 1239, 1244, 1251, UNVERIFIED until the probe reads the file).
   - The lead's reading (UNVERIFIED): their installed build is session 8's TEST BUILD (native .mpp and field mapping, before
     the shading was built; its footer says 2.4.0).
   - "WORK STOPPAGE" (split tasks) is NOT in CONTRACT.md (grep: no line). It is a NEW ask until the operator says otherwise:
     asked in plain words whether they want the gaps drawn, and when. Nothing is built for it without their answer.
   - A probe (workflow `operator-file-probe`) runs their file through the head's archive and sets it beside the screenshot:
     MS Project's own screen is an INDEPENDENT oracle for the done part (E-09, E-10) that no verifier had at launch.

## R-78 (15:55Z) — THE OPERATOR on work stoppage (split tasks), 2026-12-10 ~10:50 AM ET — a NEW operator ruling
- Asked: "The gaps where work stopped — do you want LODESTAR to draw them like MS Project does (the dotted stretch in the middle
  of a bar)? (a) Yes, in 2.5.0. (b) Yes, but later — ship 2.5.0 without them. (c) No." Answer, verbatim: "YES". They did not
  pick (a) or (b): WHEN is asked again in one line; nothing is BUILT for it until they say. Mapping and design start now (they
  are owed under either answer, and the facts decide a 2.5.0 question either way — see the next bullet).
- THE FACTS SO FAR (the probe's `splitprobe.txt`, MPXJ's own answer on the operator's file — read by the lead): the vendored
  MPXJ exposes `task.getWorkSplits()`; UID 6997 has TWO segments, 2024-11-01 08:00-17:00 and 2025-01-06 08:00 - 2025-03-14 17:00
  (no work 2024-11-04 … 2025-01-03), Stop 2025-02-07 17:00 = the status date. The MSPDI LODESTAR reads carries Stop / Resume
  only. So TODAY's shading (start -> Stop, ruling 24) runs across nine weeks in which the file records no work: a LAW 2 question
  for 2.5.0 whether or not the gaps are drawn (UNVERIFIED until the probe's render is read: what the head actually draws).
- NOT the lead's to decide: when it ships; how a gap looks (the operator said "like MS Project does": a dotted stretch).

## R-79 (15:55Z) — E-04-F1 (LAW 1, PRODUCT, first verifier; the second verifier is attacking it) and answer 1 are ONE build item
- E-04's first verifier: a LODESTAR deck (K >= 2) printed on paper shorter than Letter / A4, or scaled 103 % / 110 %, puts whole
  slides on sheets with NO marking strip and no source line ("strips/sheet [1, 0, 1, 0, 1, 0, 1]"; cause named:
  `lodestar_studio.css` `.ls-print-page{height:7.3in}`). E-01's verifier: POLARIS's margin-box marking and its guard HOLD
  (22 entries, 0 PRODUCT; 2 TEETH). The operator's answer 1 (R-77): LODESTAR's pages get the guard.
- RULED: if the second verifier confirms F1, the fix and answer 1 are planned as one item — LODESTAR marks every PHYSICAL
  printed sheet by the mechanism the re-check just held for POLARIS (ADR-0565's margin boxes + ADR-0566's guard), not by
  fixed-height pages. Planned after E-04's second verifier returns; builder Opus high; a Fable verify (LAW 1).

## R-80 (16:25Z) — LAW 2: 2.5.0 does NOT ship shading that crosses a recorded no-work period (the operator-file probe's findings 1-2)
- MEASURED on the operator's own file by two Fable agents independently (probe + checker, `session15/operator-probe/PROBE.md`,
  `CHECK.md`) and SEEN by the lead in the head's render (`lodestar-2.5-slide.png`):
  * Q14 HOLDS: on all eight tasks with progress the head's shading ENDS on the file's Stop date, which is where MS Project's
    progress line ends (hand arithmetic = the state's done_part = the deck's shape widths to 1 EMU = the record's 12th cell;
    the screenshot read to +-1 day). 15 of 15 screenshot rows equal the file. Ruling 24 (the END) is met.
  * THE MIDDLE IS WRONG on 4 of those 8: the shading is one unbroken run from the start to the Stop, across periods for which the
    file records NO work — 6997 2024-11-04 … 2025-01-03 (61 calendar days), 5541 2024-11-04 … 12-04, 5540 2024-09-18 … 10-11,
    5543 2025-01-13 — under a legend that reads "Shaded: work done through the Stop date". MS Project breaks its line at each gap.
  * MPXJ's `Task.getWorkSplits()` equals the screenshot's segments to the day on all 9 segments of the four flagged split tasks
    (not checked on the file's other 30 split tasks: UNVERIFIED). The segments are in the converted XML already (assignment
    TimephasedData, ADR-0491 turned it on) but BOTH readers skip assignments with ResourceUID < 0, and all four flagged tasks
    hold their split there (27 of 29 such assignments are unassigned — the checker corrected the probe's unit).
- RULED (the lead's own model, a NUMBERS line): a picture that says "work done" over days the file says had none is a LAW 2
  defect of the shading built in G1-G3, not a missing feature. 2.5.0 does not ship it. HOW is the operator's (asked):
  (A) draw the gaps and shade only worked segments, in 2.5.0 — LARGE, the probe's judgement, not a measured plan;
  (B) 2.5.0 leaves a task with a stoppage UNSHADED and says so by name; the gaps come in a later version.
  Under either, the reader must learn a task's worked segments, the unassigned assignment included — a deliberate departure from
  the product importer's skip that the design must defend and its attack must test. NO build before the design
  (`splits-understand`, running) has survived its attack (QC-3).
- ALSO FROM THE PROBE, each confirmed by the checker: (i) the head draws the three FLAGGED SUMMARIES (UIDs 6446, 6528, 5570) as
  ordinary unshaded bars and counts "18 activities"; 5570 stretches the axis to July 2025 — the operator's call (asked);
  (ii) the data date defaults to the computer's date although the file stores StatusDate 2025-02-07 (MS Project's red line),
  so no line is drawn until the analyst types one — the operator's call (asked); (iii) every archive, the head's too, says
  "LODESTAR 2.4.0" (`web/lodestar_shell.py` VERSION) and no export carries a build identity — stage F's bump, and NO archive goes
  to the operator before it says 2.5.0; (iv) "1 swimlanes" in the studio headline (`web/onepager.py` ~:776) — backlog, TEXT;
  (v) the operator's installed build is the 2.5 development archive of 2026-12-05 (ab48e3e reproduces their deck's 19 members
  byte for byte; origin/main's archive cannot read a .mpp at all).

## R-81 (16:45Z) — the operator did not answer the four questions of 16:30Z; what the build does meanwhile
- The four (work stoppage: when; flagged summaries; the data date's default; do they ever load an .xml) went out as a tap dialog;
  the operator dismissed it with a message about something else ("NO....keep autocompact for all models at 1M", then typed
  `/autocompact keep all` and "continue"). NONE of the four is answered. They are not asked again as a dialog; they stand in
  chat as numbered yes / no lines, each with the default below.
- THE COMMON PATH STARTS WITHOUT THE ANSWER: every way out of R-80 (draw the gaps on one slide, on both, or leave a stopped task
  unshaded) needs the same two things first — the ORACLES (MPXJ's segments and MS Project's screen, from a committed file) and
  LODESTAR's own READER learning a task's worked segments. These are the fix of a LAW 2 defect (R-80), not the new feature, so
  R-78's "nothing is BUILT until they say" does not hold them back. They start only after the design's premise attack has
  been folded (QC-3) and the lead has ruled on what fell. Painters, the record and Compare wait for the operator's answer.
- DEFAULTS while unanswered (each is "no change"): flagged summaries stay drawn as today; the data date keeps starting at the
  computer's date; an .xml with no gap information draws as today.

## R-82 (16:45Z) — second batch of first verifiers (E-05 … E-08, E-10): what the lead holds until the second verifiers return
- E-07-F1 (LAW 1, PRODUCT): a page of another origin gets a 200 for the state, a page and an export, and TAKES the one-shot
  sentence, through a WebSocket handshake (no `Sec-Fetch-*` there; `_may_get` reads no Origin). It reads nothing; it changes
  state and can time the answer. E-07-T1 (TEETH on a LAW 1 guard): nothing pins the listening address — bound to 0.0.0.0, 385
  tests pass. ADR-0564: a survivor of a LAW 1 guard reopens the stage like a PRODUCT finding -> both go to the fix round.
- E-08-F1 (LAW 1, PRODUCT): the first run executes a `gio` planted in the working folder when PATH holds `.` or an empty entry
  (`lodestar/shortcut.py` bare `shutil.which`; also `py`, `powershell`). Known since session 6 (D-S1); #753 (ADR-0561, open,
  POLARIS frozen) holds the product-side rule. E-08-F2 (LAW 2): an MS Project XML that declares ISO-8859-1 / windows-1252 is
  read as UTF-8 (garbled names on the slide, no word); the product does the same and #748 (ADR-0558, open) is its fix.
  RULED for both: the fix lands in LODESTAR's own modules inside #738 (the archive ships them); #748 / #753 stay untouched and
  are named in the ADR as the product's twins. Planned after the second verifiers return.
- E-06-F1 (TEETH on a LAW 1 escape: LODESTAR's file card, `_e(doc.source)` removed, 256 tests pass) -> fix round, not backlog.
- E-05 (what a sink may carry): 31 of 32 HOLD, 14 mutants all red — clean. E-10 (shading): 7 of 8 HOLD, 3 TEETH, 1 TEXT; its N1
  repeats R-80 from a third independent reading.

## R-83 (16:50Z) — the split-bars design after its premise attack: the lead's rulings L1-L9 (`session15/splits/DESIGN-v2.md` §6)
The attack (three Opus attackers, executed probes on the untouched tree) FELLED P2, P13, P4 and six unlisted premises; the design
was rewritten on what fell (QC-3: recorded in DESIGN-v2 §1-§2). The lead read §3 (the data rule) and §4's first two sub-stages whole.
- L1 YES — the data rule is THE STOPPAGE RULE of §3: the Type 1 / Type 2 blocks of EVERY booking of a task (the unassigned one
  included); a block with no Value or a zero Value is a hole; a hole is a GAP only if a whole working day of the task's own
  calendar lies in it. One segment = `()` = drawn exactly as today. The oracle is MPXJ_W (MPXJ's `getWorkSplits` on the .mpp,
  gaps merged where MPXJ's own calendar finds no working day) — measured equal to the minute on 30 committed files and the
  operator's, one task refused by name. NAMED LIMITS (the ADR says them): MS Project's own screen backs the rule on FOUR bars
  (ten segments) only; what it draws for the no-working-day class (621, 732, 5766, 5767) and the same-day pair (7376, 7378) is
  UNVERIFIED (question Q8); MPXJ_W and the rule share MPXJ's reading of the .mpp, so they are not fully independent of each
  other — the screenshot is the only oracle that is; a calendar with recurring exceptions the reader does not read could flip
  a verdict (no instance in 30 files).
- L2 YES — unassigned bookings are read LENIENTLY for segments only; `_refuse_unread_assignments` and the G14 pin do not move;
  the reader's docstrings that the departure falsifies (schedule_read.py :5, :9-13, :76-80, :1114-1121) are corrected in the
  same commit. The product's importer, `work_pieces`, the CPM, `tools/mpxj/**`, the bridge and the installers do not move.
- L3 YES — a task whose blocks are reversed, outside its span or unreadable has its segments WITHHELD: drawn whole, UNSHADED,
  named in the document's notes. Never the file refused; never shading over a stretch the rule could not judge (R-80).
  A task with NO blocks at all draws exactly as today (the file is silent, not contradicting): README sentence owed.
- L4 CONDITIONAL — the record's 13th heading is written only on a list that has a split row (a schedule with no stoppage moves
  no byte); the reader accepts exactly the two shapes and refuses any other by name; RESTORE_COLUMNS rises with VALUES_WIDTH and
  the 14-cell refusal is tested through the Excel door.
- L5 NO — the done mark STAYS where the done point is a segment's end (the operator's ruling 22: "a thin line where done
  ends" — no edge case is carved out of an operator ruling by the lead; every "one Done mark per shaded, not complete item"
  pin keeps its meaning). The one-day segment's floor is the floor a one-day BAR already gets: no new number.
- L6 YES, L9 YES — if the operator says "later", what ships is C': every task with a stop before its done point is UNSHADED,
  complete ones included; D (today's drawing plus a README sentence) is forbidden by R-80.
- L7 YES — S0 (oracles) and S1 (the reader) start now (R-81). S1 is the READER ONLY: `SchedTask.segments` and its tests;
  `web/lodestar_schedule.py`, the item, the layout, every painter and the record wait for the operator's WHEN.
- L8 AMENDED — the MPXJ_W table is committed as a Python module of literals with its provenance, beside its Java generator,
  AND a test regenerates it wherever Java is present (CI has Java) and compares: a committed table that nothing re-derives rots.
  NO new file under `tests/fixtures/` (the build's standing rule): synthetic schedules are built in test code; the real-file
  witnesses are the committed `00_REFERENCE_INTAKE/mpp/Large_Test_File.mpp` and the fixtures already in the tree.

## R-84 (17:03Z) — THE OPERATOR'S FIVE ANSWERS of 2026-12-10 ~12:50 PM ET, verbatim, and what each makes owed
Asked as five numbered yes / no lines (the lead's message of ~16:48Z, question 1 re-priced at ~17:40Z: "main slide only, 3-6
working days; both slides, 4-7; no gaps but stopped tasks left unshaded, 1-2"). Their reply, whole:
"1 no - save this for later, 2 no - if a summary row is flagged i want it included, 3 yes - and if comparing files I want you
to use the most recent version, 4 no - but in the future I want to be able to do that, 5 yes".
1. DRAW THE WORK GAPS IN 2.5.0? — NO, LATER. So 2.5.0 ships C' (R-83 L6 / L9, DESIGN-v2 §4): no gap is drawn; every
   non-summary task whose worked segments put a stop of a working day or more BEFORE its done point is drawn UNSHADED, complete
   ones included (their Complete check stays), and the withheld (R-a / R-c) tasks the same. OWED in 2.5.0: S0 + S1 (running),
   then C2 — `_done_part` consults the segments; the SLIDE ITSELF says that some bars are not shaded and why (R-80's "says so by
   name": a reader of an exported slide must not take an unshaded 95 % bar for "no work done"); the studio names the tasks;
   README / CONTRACT / ADR sentences. OWED LATER (not 2.5.0): the gaps themselves — DESIGN-v2's options A / B, the maps and
   the attacks are kept (stage F moves `session15/splits/` to a durable place before the working notes are deleted).
   Questions Q3, Q4, Q5, Q7 of the design fall away for 2.5.0; Q8 (621 / 7376 on MS Project's screen) stays open, optional.
2. LEAVE FLAGGED SUMMARIES OFF THE SLIDE? — NO: "if a summary row is flagged i want it included". An OPERATOR RULING: a
   flagged summary is drawn and counted as today (unshaded, L-1). Nothing to build. The CONTRACT gets the sentence at stage F.
3. START THE DATA DATE AT THE FILE'S OWN STATUS DATE? — YES, "and if comparing files I want you to use the most recent
   version". OWED in 2.5.0 (a NUMBERS line: the data-date line and the subtitle's date): a schedule's data date starts at
   its StatusDate; on Compare at the status date of the MOST RECENT version. THE LEAD'S READING, told to the operator in
   plain words so they can object: "most recent version" = the file in the CURRENT role (the newer of the two as the analyst
   loaded them; Swap changes it with the roles). A file with no status date starts at the computer's date, as today, and the
   page keeps saying which it is. An Excel list is untouched. The analyst can always type another date.
4. DO YOU EVER LOAD AN .xml SAVED FROM MS PROJECT? — NO, "but in the future I want to be able to do that". Nothing in 2.5.0.
   RECORDED as a future requirement (stage F's "after 2.5.0" list): an .xml saved by MS Project itself must be accepted and
   checked; whether such a file carries the work blocks at all (P10) needs one file from the operator at that time.
5. ADD FABLE 5.2 TO THE REPO'S SETTINGS SO NEW SESSIONS START AT 1M? — YES. A process change: its own pull request from
   `main` (ADR-0564), on this session's own branch `claude/quirky-bell-uuce65`. It also corrects ADR-0564 decision 4, whose
   words "(Fable already defaults to 1M)" FELL today: this Fable 5.2 session began at max_tokens 400,000 / threshold 367,000
   (source "experiment", enforced — `get_session`, 13:45Z). UNVERIFIED, and the ADR must say so: that a project-file entry
   beats that source; the next Fable session's first `get_session` settles it.

## R-85 (17:10Z) — S0's question: how the reader shows a task whose segments are WITHHELD (S0 stopped the chain for this)
- RULED (b), with the reason: `SchedTask.segments_withheld: str = ""`, the LAST field, after `segments`. Empty = the rule judged
  the task (its `segments` is `()` or two or more ranges). Not empty = the NAME of the refusal, one of a closed set of module
  constants in `reports/schedule_read.py` (a reversed block; a worked block outside the task's span; an unreadable block) — a
  fixed string with NO schedule content in it (LAW 1). A withheld task's `segments` stays `()`, so S0's `()` pins stand unedited.
  WHY NOT `None`: `if task.segments:` treats `None` and `()` alike, and the failure L3 forbids is exactly a withheld task taken
  for an unsplit one and shaded; a named field with the reason is also what the "named" sentence needs downstream.
  S1 adds the tests S0 could not write: on every real-file case of the oracle table and every hand-built withhold case,
  `segments_withheld` is non-empty exactly for the table's withheld Unique IDs (by class) and empty for every other task.
- THE SCREEN LITERALS STAY in `tests/reports/splits_oracle.py`: ten date pairs for four tasks of the reference schedule, whose
  committed twin (`00_REFERENCE_INTAKE/mpp/Large_Test_File.mpp`) carries the same ranges to the minute (PA1, P3); dates only,
  no name, no field; their header says where they were read (MS Project's own screen, the operator's screenshot of 2026-12-10)
  and by whom re-read. The screenshot itself is not committed.
- S0-N2: the oracle TABLE decides which tasks are withheld (UID 210 in Hard_File_updated2 too), not the lists in R-83 / DESIGN-v2.
- OWED AT CARRY-IN (the lead): read CI's own log line for `test_schedule_splits.py`'s regeneration test — a SKIP there (no
  `jdk.compiler` on the runner) means the committed table is re-derived by nothing on CI, and that is a finding, not a pass.

## R-86 (17:10Z) — C' is built and verified as ONE unit: S0 + S1 + C2a (the operator's "save this for later", R-84 (1))
- C2a (NUMBERS, LAW 2), after S1, in the same worktree: `web.lodestar_schedule._done_part` consults the reader's segments.
  THE RULE: for a non-summary, non-milestone task, the done part is None (no span, no mark, an eleven-cell record row) when
  (i) `segments_withheld` is not empty, or (ii) the task has two or more segments and some segment ENDS on a date strictly
  before the done point's date (a stop lies inside what would be shaded) — complete tasks included; their Complete check stays.
  A stop that begins AT the done point or after it leaves the shading as today (nothing false is shaded). Every other task:
  byte-for-byte today's answer.
- "SAYS SO": (a) the studio names each DRAWN task so treated, with its Unique ID and the reason — a task that is not an item
  of the document (left out, unflagged) is NEVER named, only counted (LAW 1, the build's standing rule); (b) THE SLIDE ITSELF
  carries one plain sentence wherever a bar on THAT slide was so treated — studio, print, PPTX, PDF — default words (the
  operator co-decides them at close-out): "N bars not shaded: work stopped part-way (gaps are not drawn in this version)".
  N counts the bars drawn on that slide, at K = 1 and K >= 2. If that sentence cannot be added at ONE seam that every painter
  already reads, the builder STOPS with the map and the lead rules — no painter is edited on a guess.
- DD (the data date starts at the file's status date; Compare: the CURRENT role's — R-84 (3)) is its own chain after this unit.

## R-87 (17:23Z) — THE OPERATOR on the early test build, 2026-12-10 ~12:25 PM ET
- Asked: "do you want an early test build as soon as the shading fix passes both verifiers? [default: yes]". Told: it would hold
  the shading fix only (the data date's default only if its chain finishes in time), NOT the LAW 1 fixes, so "Large Test File
  only, no real schedules, and don't print CUI from it"; the finished 2.5.0 is estimated Saturday to Monday. Answer, verbatim:
  "yes - send me the early test build once it is ready however once that is done continue with the rest of the build".
- SO: when C' (S0 + S1 + C2A) has passed BOTH verify loops, the lead (1) carries it into #738 (its own read of the diff, the gate,
  the archive rebuilt, pushed, CI read); (2) builds a TEST archive from a scratch COPY of that commit whose screen names itself
  — "LODESTAR 2.5.0 TEST" with the date and the commit — never the branch's own archive with "2.4.0" on it (R-80 (iii));
  (3) runs it on the operator's own file (Text4 / Flag13), under Python 3.10 too, exports, renders and LOOKS; (4) hands it over
  the way session 8 did (`session8/TEST-BUILD.md`: PowerShell, one step at a time, a raw address at a pushed commit, the
  SHA-256 to compare) with what to test and what NOT to trust; (5) goes on with the rest of the build without waiting for them.
- WHAT ONLY THEIR MACHINE CAN SHOW (ask them to look): Windows itself, real PowerPoint against LibreOffice's render, Edge's
  print dialog and a real printer, MS Project side by side.

## R-88 (18:14Z) — the data date's design after its attack (`session15/dd/DESIGN-DD-v2.md` §"rulings"): L1-L10
The attack (Opus, executed probes) held 9 premises, left 2 for the operator's machine (A7, A8) and found 5 the design had not
listed; v2 was rewritten on them. The lead read the attack's own list and the design's LAW 1 passages.
- L1 **NO — the lead overrules the design's default.** The record carries ONLY the date the slide DRAWS (and where it came
  from), never a status date the slide does not show: not the PRIOR's on Compare, not the file's own under a typed date.
  WHY: the attack measured that v2 would send the PRIOR's 2025-02-07 out in a Compare export whose slide draws 2025-03-10 —
  schedule content the analyst did not put on the slide, leaving in every deck. The build's precedent is G49 (a name leaves
  only while it is drawn) and G10's closed list of what the record carries; the status date is not one of G35's nine
  properties, so no PIN is broken, but the principle is. LAW 1 is the law whose miss costs most: the conservative side needs
  no permission; the convenience would need the operator's, as G49 did. WHAT IS GIVEN UP, and the page must SAY so where it
  bites: a deck restored WITHOUT its .mpp cannot go back to "the file's status date" after a typed date is cleared, and
  cannot give the other file's date after Swap — in both cases it falls to the computer's date and says which.
- L2 YES — the Title's settings text carries the DRAWN status date only (key `status`, the drawn slot, nothing typed), so a
  deck that lost its record restores the date it drew (the attack's G-1: without it a status-default deck restores at the
  clock under a subtitle that says another date — a LAW 2 defect the first design would have CREATED).
- L3 YES (`OnePagerDoc.status_date`: last field, `repr=False`). L4 YES — ADR-0541's "one data date per session" is amended
  in words: the analyst's typed date is still one setting for both pages; with nothing typed each page starts at its own
  file's status date, so two dates can be live at once, and the launch tile, the restore sentence and the clear message say
  which page. L5 YES — the studio says so when the PRIOR's status date is LATER than the CURRENT's (the operator said "use the
  most recent version"; the lead reads that as the CURRENT role — A7 stays theirs to correct — and this notice is what
  catches two files loaded the wrong way round). L6 YES (the slide gets no new words). L7 YES. L8 YES (the orphan legend
  entry is backlog). L9 YES — the F3 re-pin is SPLIT: the old digest stays for the 33 cases that do not move; the two
  large-test-file cases are pinned by their old bytes plus exactly the new key (anti-weakening: the lead sees each assert).
- L10 YES, and LATER: DD-a (the document and the record) then DD-b (the seam and the words) run in ONE worktree AFTER the C'
  unit is carried in — C2A and DD both edit `web/lodestar_schedule.py` and the slide's sentences, and two builders on one
  function is how a merge goes wrong. So the early test build (R-87) most likely does NOT hold the data date's default.
- STILL OPEN, the operator's machine only: A8 (what MS Project itself falls back to when a file has no status date); A5's
  sub-case (a status stamp at 00:00 — no instance in 72 committed files).

## R-89 (18:47Z) — stage E, the EVEN areas are in (E-02 … E-20: ten first verifiers, three second verifiers; 4.48 M tokens)
CONFIRMED by a second Fable verifier with its own reproducer (each goes to the fix round; none is dismissed):
- E-04-F1 (LAW 1): a deck of K >= 2 printed on paper whose short side is under 8.1 in (Executive, B5, A5, Statement), or scaled
  (Letter >= 120 %, A4 >= 110 %: a bare sheet; Letter 106-110 %, A4 103 %: one strip lost), puts whole slides on sheets with NO
  marking. One site: `lodestar_studio.css` `.ls-print-page{height:7.3in}`. POLARIS² measured fine. -> LANE P (R-79: the margin
  boxes and the guard; with the operator's answer 1). Designed and attacked before it is built.
- E-08-F1 (LAW 1): the first run executes a working-folder `gio` when PATH holds `.` or an empty entry (`shortcut.py`), AND
  every start executes a working-folder `xdg-open` through `__main__.py`'s `webbrowser.open` (the second verifier's
  same-class site). Windows (`py`, `powershell`): read only, UNVERIFIED. -> LANE S: tools are looked up by the bridge's own
  PATH rule (`mpp_bridge.py`: never the working folder, never a relative or empty entry), the browser opener included.
- E-08-F2 (LAW 2): an XML that declares a single-byte encoding, or declares UTF-8 over invalid bytes, is read as UTF-8 and
  draws U+FFFD with a pass toast. No known writer produces one (MS Project and MPXJ write UTF-8; 38 tracked XML files: none).
  RULED: REFUSED BY NAME (a declared encoding that is not UTF-8; bytes that are not valid UTF-8) — never read by the
  declaration (G14 stands), never drawn garbled. -> LANE R, after C' is carried in (same file as S1's reader).
- E-14-F1 (LAW 1, also in the RELEASED 2.4.0): a record whose data date is not yyyy-mm-dd (the export's date cell TYPED in a
  spreadsheet) answers HTTP 500 AFTER its lists are on the session and BEFORE its marking is applied: a CUI export's list is
  then drawn and exported under Unclassified strips. -> LANE S: the date is read before the session is touched; refused by name.
- E-14-F2 (LAW 1): on the no-script form route a restore that LOWERS the session's marking says nothing, and the other page's
  CUI deck loses its strips. -> LANE S: the restore's sentence is written to the landed page's banner. WHETHER A FILE MAY LOWER
  THE MARKING AT ALL is the operator's (asked in plain words; the lead recommends: a restore may raise it, never lower it).
ALSO TO THE FIX ROUND, not the backlog (a surviving mutant on a LAW guard reopens the stage, ADR-0564): E-07-T1 (nothing pins
the listening address), E-06-F1 (the file card's escape), E-20-F1 (no test reads a schedule on Python 3.10), E-02-F1 (no test
holds that LODESTAR's printed strips can be READ — lane P). E-07-F1 (a foreign page through a WebSocket handshake) is in LANE S
now on the first verifier's reproducer; its second verifier (the odd workflow) is still to return — if it REFUTES, the lead
rules again before that fix is kept.
HELD: E-12 (pager, headline, sheets: 18 of 18; ZF-09's final word is YES, the counts are right — 3 TEETH, 2 TEXT to the
backlog), E-16 (13 of 14; R-35's change-summary box is still the operator's Q1), E-06, E-10, E-18, E-20 (no PRODUCT).
THE LANES (each: a builder on Opus high in its OWN worktree, files strictly disjoint from every other lane in flight; a Fable
first verifier; a Fable second verifier — LAW 1 / numbers; fix and re-verify after each; the lead carries each lane in):
- LANE S (server, start-up, restore): E-07-F1, E-07-T1, E-08-F1 (+ the opener), E-14-F1, E-14-F2 (the sentence), E-06-F1.
- LANE P (print): E-04-F1 + the print guard + E-02-F1 + Chrome's translate offer off (answer 4; the page head) — design first.
- LANE X (the workbook's and the .docx's header / footer follow the session's marking — answer 2): after the odd areas return.
- LANE R (reader): E-08-F2, E-20-F1 — after C' is carried in. DD (R-88) after C' as well. The TEETH / TEXT backlog ONCE, last.

## R-90 (18:54Z) — C2A STOPPED on R-86's "says so": three of the lead's own premises FELL; R-86's parts (a) / (b) are REPLACED
C2A (Opus) mapped before editing, as its brief ordered, and returned STOP with nothing edited. What fell (QC-3, recorded):
- "ONE seam feeds every painter" — FALSE. The read-me line exists only in the PPTX and PDF writers; the studio's slide and the
  printed sheet paint none; the layout's subtitle and legend are built in two modules, and an unknown legend kind is drawn by
  all three painters as a SWIMLANE SWATCH. A per-slide count also needs each item to say it was treated, and `OnePagerItem`
  cannot (done part None already means "in progress, no Stop").
- "the record can keep the why" — FALSE without a format change: a treated row (eleven cells and its percent) is identical to
  the row of an in-progress task with no Stop.
- "name them through doc.notes" — FALSE: `doc.notes` is one function of what the record carries (the G35 pin), reaches the
  workbook's Notes and both Compare slots, and vanishes on a restore.
RULED INSTEAD — C' stays the small thing the operator chose ("save this for later"); an on-slide sentence would need the item
field, the record cell and three painters, which is most of what they deferred:
1. THE RULE, restated on what is DRAWN: `_done_part` returns None for a non-summary, non-milestone task when
   `segments_withheld` is not empty, or when some segment other than the last ENDS on a date strictly before the DRAWN done
   point (the task's start date plus the k whole days `_done_part` computes today; the finish date for a complete task). A
   stop that begins exactly at the done point leaves today's answer. No new item field; no record, layout, legend or painter
   change; a treated row writes eleven cells like any unshaded row.
2. THE SLIDE CARRIES NO NEW WORDS. An unshaded bar makes no claim (the build's LAW 2 convention: a missing value draws
   nothing) — as an in-progress bar with no Stop date already does. NAMED RISK, told to the operator: a reader of an exported
   slide may take an unshaded 95 % bar for "no work done"; the legend still defines only what SHADED means.
3. THE STUDIO PAGE SAYS SO, live session only: a page-only notice, built like `left_out_named` (its caps, its escaping), in
   `web/lodestar_studio.py`: how many DRAWN bars are without shading because the file records a stop of a working day or more
   before the Stop date, and their names with Unique IDs; a second sentence for bars whose work records could not be read
   (R-a / R-c), by the reason's fixed words. A task that is not drawn is neither named NOR counted (it is not on the slide).
   Default words (the operator's to change at close-out): "N bars are drawn without shading: the file records that work on
   them stopped for a working day or more before the Stop date. LODESTAR does not draw work stoppages yet." The notice never
   enters an export, the record, the workbook's Notes or `doc.notes`.
4. AFTER A RESTORE without the .mpp the bars stay unshaded and the page cannot say why (the schedule is not there). Accepted;
   the README says it in words (stage F). No weaker sentence is invented.
5. C2A now OWNS, beside R-86's list: the notice function and its ONE call site in `web/lodestar_studio.py`; and the F3 digest
   re-pin in `tests/reports/test_onepager_deck_exports.py`, SPLIT as R-88 L9 does (the old digest stays for every case that
   does not move; the case whose task 3948 loses its shading is pinned anew, the reason beside it; the lead reads each assert).

## R-91 (19:00Z) — STAGE E's RE-CHECK IS COMPLETE: 21 of 21 areas, 335 lines (26 Fable agents, 9.2 M tokens)
THE COUNT: 306 HOLD · 11 FAIL · 9 MOOT · 9 UNVERIFIED. PRODUCT findings: NINE, each confirmed by a second verifier's own
reproducer or (R-80) by three independent readings — LAW 1: E-04-F1, E-07-F1, E-08-F1, E-14-F1, E-14-F2; LAW 2: R-80, E-08-F2,
E-11-F1, E-11-F2. None is dismissed (ADR-0564: only an equivalent or an unreachable one may be).
R-48's THREE NAMED ITEMS ARE CLOSED:
- "The slack numbers on the real pair" — RIGHT. The pair is `Large Test File.mpp` / `Large Test File2.mpp` (session 8's counts
  and its 15 rows reproduce). Target 5603: the page, Excel, four slides, four PDF pages and the restore from all three carriers
  equal the product's engine (186 rows, 0 off), the verifier's own brute-force oracle from the raw XML (142 of 142, both files)
  and three links by hand; every task as target: 211,513 values, 0 differences. Against SSI's own exports (UID 152, both
  files): PRIOR 783 of 783 at two decimals, CURRENT 782 of 783 — the one is the PRODUCT's known A0923-IMP-010 (a holiday;
  UID 6123: 955.77 against SSI's 956.77), which LODESTAR repeats as LAW 2 orders it to. UNVERIFIED: target 5603 against SSI or
  MS Project (no export of it exists).
- ZF-09 — RIGHT (E-12, 18 of 18): the headline's K equals the PPTX's slides, the pager's pages and the printed sheets.
- Ruling 16 — the operator: "Don't do this now." (R-74).
NEW TO THE FIX ROUND (confirmed; reachable by ONE MS Project action each, though no committed file reaches them):
- E-11-F1 (LAW 2): Compare pairs an extra field by its id alone, so where the two files give one id two names PRIOR's values
  stand under CURRENT's label, on the page and in Excel. RULED: each side's values are headed by ITS OWN file's label; where
  the two differ the page says so in words; the same for the swimlane and include fields copied by "use the other
  schedule's fields" (the second verifier's same-class site). Never a silent pairing. -> lane R (after C').
- E-11-F2 (LAW 2): a duration extra's day is named nowhere though CONTRACT says "named" ("19 d" beside "15.2 d" for one
  9,120-minute task under an 8- and a 10-hour day). RULED: the day is named TO THE READER where the figure stands (the
  extra's heading: the hours of the day it is counted in), not only in the ADR. -> lane R.
- TEETH on LAW guards, to the fix round: E-13-T1 (a PDF with no done mark on pages 2..K passes every test), E-15-T1 (the
  exporters' finished tone taken from the lane's place instead of its colour passes 506 tests), beside R-89's four.
E-01's QUESTION IS OPENED, not waved through: whether Chromium's REAL print dialog at "Margins: None / Minimum" still prints
the @page margin boxes that carry POLARIS's marking (ADR-0565 left it UNVERIFIED; it is the SUPPORTED path, and lane P would
copy the mechanism). Lane P's design must MEASURE it in a headed Chromium (the full browser is on this machine; xvfb-run:
see the design's notes) before anything is built on it. If the boxes vanish there, that is a LAW 1 finding on `main`.

## R-92 (19:07Z) — lane X's builder STOPPED before editing (two premises of the lane brief fell); the lead rules
- FELL: "the workbook can be handed the marking inside reports/" — `reports/*` imports nothing from `web/*`; LODESTAR's only seam
  holding the session's sentence is `lodestar/server.py` `_get` (lane S's file), POLARIS's is `web/app.py` `_export_response`.
  FELL: "the header says exactly what the slide's strips say AND a CUI workbook does not move" — the strips read "Controlled
  Unclassified Information • CUI", the workbook (ADR-0113) "CONTROLLED UNCLASSIFIED INFORMATION (CUI)"; changing the CUI words
  turned 21 pins red in a copy, the input hashes of `test_record_2_2.py` among them.
- RULED (the builder's own proposal): `render_xlsx(tableset, *, marking: str | None = None)`. None writes TODAY'S BYTES — every
  CUI workbook and every internal caller is unchanged, ADR-0113's words stand, and a caller that forgets the argument
  OVER-marks (the safe direction). A call site hands in the session's UNCLASSIFIED sentence (the one the slide's strips
  carry in that session — one source of the words) only when the session is UNCLASSIFIED. Escaped for XML and for Excel's
  header codes. The operator asked that the header FOLLOW the session's marking, not that the CUI wording change.
- OWNERSHIP: lane X takes POLARIS's call site in `web/app.py` `_export_response` (no lane holds it; say in the return every
  export route that passes through it), and — ONLY the export call-site lines — in `lodestar/server.py` `_get` (the
  `_EXPORT_MEDIA` loop and the risks-template route). Lane S is editing OTHER functions of that file in its own worktree: the
  lead merges the two at carry-in (three-way; a conflict there is the lead's to resolve by reading both). Nothing else in
  `server.py` is lane X's.
- NAMED CONSEQUENCE: `web/app.py` is the PRODUCT. Every POLARIS workbook exported in an UNCLASSIFIED session changes its printed
  header and footer; the ADR says so, and the product's version moves at the build's close-out (stage F), not in this lane.

## R-93 (19:25Z) — lane S's builder: items 2-6 are built; item 1 (E-08-F1) stopped on a file it did not own. RULED: yes, narrowly
- The brief's premise "the bridge's Java rule can be reused as it stands" FELL: `_java_on_path()` hard-wires "java". Lane S now
  OWNS `src/schedule_forensics/lodestar/mpp_bridge.py` for ONE change: `_program_on_path(name)` with the SAME body, and
  `_java_on_path()` returning `_program_on_path("java")` — one rule, no second copy. CONDITIONS: every test that holds a part of
  the bridge identical to the product's importer (`importers/mpp_mpxj.py`) passes UNTOUCHED — if such a pin covers the changed
  function, STOP again; the Java judgment's own tests (`tests/lodestar/*bridge*`) are run one file at a time before and after.
- The census pin in `tests/ai/test_txlog_law1.py` may move BY NAME — `lodestar/__main__.py`: {"webbrowser.open"} ->
  {"webbrowser.open", "subprocess.Popen"} — with its reason beside it (on Linux LODESTAR starts `xdg-open` itself, found by the
  rule, by its full path, under a PATH of full entries only, because `webbrowser` runs `xdg-open` AND `xdg-settings` by bare
  name). The lead reads that assert at carry-in (anti-weakening).
- Linux with no qualifying `xdg-open`: nothing is opened and the console prints the address — fail closed. Windows
  (`os.startfile`) and macOS keep `webbrowser.open`. macOS on Python 3.10 runs `osascript` by bare name (the same class):
  NOT changed blind — no host here can run it; RECORDED for the README's limits and the backlog, UNVERIFIED.
- UNVERIFIED on Windows (the operator's platform): the `py` and `powershell` look-ups under the rule. The operator's own
  machine is the first real run: the test build's note asks them to look at the Desktop shortcut once it holds lane S.
- Recorded from the builder's notes, not built: N1 (`fromisoformat` reads a record's data date differently on 3.10 and 3.11+:
  a NUMBERS difference between interpreters — to lane R's list), N3 (the risks upload answers 500 on a 400-digit figure),
  N4 (a record's data date that is a JSON number silently means the computer's date) — backlog, each costed there.

## R-94 (19:35Z) — lane S, all six items built; the builder's N1 (two interpreters, two answers) is ruled: STRICT on both
- MEASURED by the builder: a record's data date written `20250207` or `2025-W06-5` is RESTORED as 2025-02-07 on Python 3.13 and
  REFUSED by name on 3.10 (`date.fromisoformat` differs by version); the window's two dates split the same way.
- RULED: every date READ FROM A RECORD (the data date; the window's two dates) must be written yyyy-mm-dd — its shape is checked
  first, on every interpreter, then parsed. WHY: one input must give one answer on every interpreter the archive supports
  (LAW 2; the floor is 3.10 and the operator's machine may run any newer one); the refusal already says "not a date written
  yyyy-mm-dd", and on 3.13 that sentence was not the rule applied; the record's own writer writes no other shape (the builder
  PROVES that by reading the writer and by a round trip of every pinned population before relying on it — if the writer can
  write another shape, STOP). Red first on 3.13 for both forms; the mutant "shape check removed" red BY NAME on 3.13.
  The CLASS beside the case — a date TYPED into the page's own controls — is listed with what each interpreter does, and is
  changed only if it shares the helper; otherwise it goes to lane R's list.
- N6 IS NOT WAVED THROUGH: one test run saw the machine's proxy refuse four connections to www.google.com:443 and the source
  was not identified. The lead's reading (UNVERIFIED): lane P's design was driving the FULL Chromium headed at that time, and
  a full browser talks to its maker unless told not to. Lane S's FIRST VERIFIER settles it by measuring: the lane's own tests
  and LODESTAR started from the built archive, each run ALONE, while the proxy's log is read — LODESTAR itself must open no
  connection (LAW 1). A connection traced to LODESTAR's own process is a PRODUCT finding of the first rank.

## R-95 (19:37Z) — C2A has BUILT C' (green in every file it owns) and stopped on 17 asserts in two test files it did not own
`tests/reports/test_onepager_progress_layout.py` (7) and `tests/reports/test_onepager_progress_exports.py` (10): every one is a
real-file witness that C' now leaves unshaded (6997 and 4136; the 23 treated Unique IDs of the census; 3849 and 3858 in
`SSI_SPANS`). DESIGN-v2's own list of moving tests was wrong (C2A-F3) — the real list came from RUNNING. RULED:
1. C2A may edit those two files for EXACTLY these pins, each BY NAME with its reason beside it (the stop's dates from S0's
   oracle table and the done point's arithmetic written out) — and the old value stays in the comment as what C' takes away.
2. ANTI-WEAKENING — THE NUMBER OF HAND-COMPUTED REAL-FILE DONE PARTS DOES NOT GO DOWN. For each of the six numeric witnesses
   that becomes None, an UNSTOPPED in-progress task of the same document is added as a witness, its expected value computed BY
   HAND in the test from the dates it prints (A176's rule: literals with the arithmetic beside them, never by calling the rule
   under test) and shown NOT to be treated by the oracle table. A test that only asserts None has lost its teeth on the number.
3. The census's expected set is derived IN THE TEST from S0's oracle table and each task's own dates — never by calling
   `unshaded_why` or `_done_part`. `SSI_SPANS` becomes the three that still draw a span, and the lane's own new test module
   asserts, in the PPTX and the PDF, that 3849 and 3858 now draw NO "Done part" and NO "Done mark" shape.
4. THE NOTICE'S WORDS (C2A-F4) stand as defaults, the operator's to change at close-out: title "Bars drawn without shading";
   "1 bar is drawn without shading: the file records that work on it stopped for a working day or more before the Stop date.
   LODESTAR does not draw work stoppages yet."; "N bars are drawn without shading: the file's records of the work on them
   could not be read."; list items "… — work stopped before the Stop date" and "… — not read: <the reader's reason>".
5. The lead reads every changed assert of these two files at carry-in.

## R-96 (19:52Z) — lane S, items 1-7 built; the builder asks what a record's WINDOW does with a date of the wrong shape
- BUILT: such a window is NOT TAKEN (the slide shows all dates) — what Python 3.10 already did and what `_window` does with ANY
  unreadable window on both interpreters; the two interpreters now give ONE answer, which was the finding (R-94).
- RULED: CONFIRMED as built. R-94's "refused by the name the lane already uses" was written for the data date; making every
  unreadable window REFUSE the whole restore would change a behaviour older than this lane (STOP, not RECORD: the builder
  was right to ask). NAMED, to the backlog (costed ~20 min, tests and one sentence): a record whose window cannot be read
  restores with no window and the page does not say so — the restore's sentence should name a window it dropped.
- Lane S goes on to its first verifier with the builder's result as it stands.

## R-97 (20:20Z) — lane X: built; the first verifier (Fable) says FAIL on two things and asks the lead about both
- T1 (TEETH on a LAW 1 guard, POLARIS): nothing holds that the workbook's marking is read PER REQUEST — a mutant in `web/app.py`
  that reads it once survives. RULED: fix round, tests only — a new POLARIS test module flips the marking through the real
  `POST /settings` after `create_app`, in BOTH directions, and reads each workbook's header; red BY NAME on the mutant.
- X1 (TEXT): shipped sentences still say the Excel exports ALWAYS keep the CUI marking — false once this lane lands (the
  verifier lists them: LODESTAR's tour in `web/lodestar_studio.py`, the switch's title in `web/lodestar_shell.py` with its pinned
  test, `lodestar/README.md`, `README.md`, and what else its RETURN names). RULED: a sentence a change makes false is corrected
  IN that change, never left for close-out (a false LAW 1 sentence must not ship, not even in a test build). Lane X's fixer
  owns EXACTLY those sentences and the one pinned test, BY NAME; words (the operator's to change at close-out): the Excel
  workbook's printed header and footer follow the session's marking. In `web/lodestar_studio.py` it touches the tour's
  sentence ONLY (the C' unit holds a notice function elsewhere in that file: the lead merges the two at carry-in).
- CARRY-IN ORDER (the verifier's N1, a LAW 1 dependency BETWEEN lanes): on the ground of E-14-F1 / E-14-F2 (a CUI list left in an
  Unclassified session by the restore bugs) the workbook's header said CUI before lane X — the over-marking MASKED the bug —
  and says "Unclassified" after it (measured both). So LANE X IS NEVER CARRIED IN BEFORE LANE S: together, or S first.
  The same holds for a test build: one that holds lane X must hold lane S.

## R-98 (20:32Z) — lane S's first verifier (Fable): items 1-7 HOLD; N6 is SETTLED; one pre-existing LAW 1 finding; rulings
- N6 SETTLED BY MEASUREMENT — NOT LODESTAR: its own process tree under strace over 18 starts opened ONE socket, bound
  127.0.0.1, and made 0 connect() calls; the lane's tests alone: loopback only; 53 of 58 of the proxy's refused sockets were
  owned by the FULL Chromium of lane P's print-dialog probe. (A probe that drives a full browser gets
  `--disable-background-networking --disable-component-update --no-first-run` from now on.)
- LS-V1-F1 (LAW 1, PRODUCT, pre-existing, the old archive too): a record whose marking is present but is neither word restores
  a CUI export into an Unclassified session with the marking unchanged and the sentence silent. RULED: a marking the reader
  cannot read is CUI — the safe direction, LAW 1's default — applied like any CUI record's and SAID in the restore's sentence;
  red first. No operator question is needed to fail closed. -> lane S's fixer (the restore path it already owns).
- LS-V1-N1 (Windows, the operator's platform): `webbrowser.open` falls back to bare-name browsers when `os.startfile` fails.
  RULED: closed now — on win32 LODESTAR calls `os.startfile` itself and, if it fails, prints the address; never the bare-name
  fallback. Shown by simulation only (no Windows host): UNVERIFIED on Windows, said so in the README's limits.
- T1, T2 (surviving mutants on the PATH rule — a relative-NAMED folder): tests that kill them BY NAME. T3, T4, X1: the fixer.

## R-99 (20:46Z) — C' (S0 + S1 + C2A), the first verifier (Fable): FAIL on the RULE itself; the lead rules for L1's WORDS
- WHAT HELD (the verifier's own implementation and oracle): the table regenerated from 25 .mpp, 864 literals, 0 differences;
  its own reading of DESIGN-v2 §3 against S1's reader on 43 MSPDI + 29 bridged .mpp + the operator's XML: 0 disagreements;
  the reader's output against the base on 73 files / 30,299 tasks: only the two new fields and one counting note; C' by hand
  on 12 split files and the operator's (6997, 5541, 5540, 5543 unshaded; 6530, 6531, 5542, 6998 kept); the notice names
  exactly the drawn treated bars and reaches no export; unstopped schedules byte-identical; R-95's asserts each explained.
- F1 (LAW 2, PRODUCT): a stop of one or two WHOLE working days is MISSED when the blocks around it end at 08:00 of the stop's
  day and resume at 17:00 (or midnight) — DESIGN-v2 §3 counts only DATES strictly between the two stamps, and the reader, the
  rule AND the oracle's generator (`GapSplits.workingDateBetween`) all do the same, so the table could never catch it (the
  oracle shared the rule's arithmetic: QC-1's own warning). Committed witness: Hard_File_updated2 / 3 / 4, Unique ID 187,
  shaded across Wed 2026-08-12 while MPXJ's own calendar finds 8.0 hours of the task's working time in the gap.
- RULED — R-83 L1's WORDS win over §3's arithmetic: a hole is a gap when ALL the working time of some day of the task's own
  calendar lies inside the hole's INSTANTS. (i) THE ORACLE: `GapSplits` merges a gap only when MPXJ's calendar finds NO day
  whose whole working time lies in it (minute level, MPXJ's own calendar API — look each method up with javap); the table is
  regenerated from the .mpp files; the diff of the table is listed task by task in the fixer's return and the lead reads it.
  (ii) THE READER: for the hole's two BOUNDARY dates it must know that date's working hours on the task's calendar, read from
  the XML it already holds (the week days' working times, an exception day's); dates strictly between stay as they are.
  (iii) NEVER A GUESS: where the reader cannot establish a boundary date's working hours (a calendar shape it does not read),
  the task's segments are WITHHELD by a new fixed reason and C' leaves it unshaded and names it — it is not assumed unstopped.
  (iv) The rule's Python and the oracle's Java stay two implementations from L1's words, on two readings of the calendar.
- T1, T3 (surviving mutants on numbers guards), T2, TX1-TX3: the fixer. The verifier's notes on complete bars shaded over
  uncovered lead / trail days and on MS-Project-style day blocks go to the SECOND verifier's lens.

## R-100 (21:04Z) — lane P's design (measured, attacked, folded: `session15/lanep/DESIGN-P-v2.md`). A LAW 1 FINDING ON MAIN FIRST
- **LAW 1, POLARIS ON `main` (v1.0.318), MEASURED:** in Chromium's REAL print dialog at **Margins: None**, sheets 2 … n-1 of
  every multi-sheet POLARIS page print with NO marking — ADR-0565's margin boxes are placed off the paper (the top line at
  y = -3.2 pt, no bottom line): `/help` on A4, sheets 2-20 of 21; on Letter, 2-22 of 23. Three drivers and two routes of the
  dialog agree (the designer's two, the attacker's own); through the kiosk route "Minimum" fails the same way, through the
  dialog's own select it marks every sheet. ADR-0565 :132-133 left exactly this UNVERIFIED; E-01's HOLD on it is REOPENED.
  RULED: its OWN POLARIS item, from `main`, a hotfix like #757 — NOT lane P, NOT #738. The next lead designs it (measured
  input: `position:fixed` print bars repeat on every sheet at None but cover content rows). THE OPERATOR IS TOLD NOW, with
  the workaround: print POLARIS pages with the dialog's Margins at "Default".
- LANE P (LODESTAR), the design's twelve questions: 2 YES — R-79 is AMENDED: LODESTAR prints page-high in-flow sheets
  (`100vh`), NO margin boxes (measured: K = 3 gives 3 sheets, 2 strips and 1 source line each, at A5 None / Minimum, Letter
  130 %, A4 110 %); 3 YES (LODESTAR serves POLARIS's `printguard.js` unchanged; ADR-0543 amended for that one file); 4 YES;
  5 YES (the launch page and the empty studio print the two bars and "Nothing on this page prints. Load a list or a
  schedule, then print its slides." — the operator's words to change); 6 YES (the three false sentences corrected in the
  change); 7 YES (eleven pins move BY NAME, a lead note each; the archive test's "59" becomes "60"); 8 YES (A6 at 200 % with
  a 330-character source line is a README limit); 9 YES; 10 YES; 11 YES — the operator's answer 4 needs no markup change
  (the opt-outs are already in the page), and whether Chrome or Edge still OFFER to translate is asked of the operator on
  the test build (not observable headless: UNVERIFIED); 12 — the proxy refuses every such connection; noted, no rule added.
- LANE P IS NOT BUILT. The next lead launches it from DESIGN-P-v2 §"sub-stages" (P1 the sheets, P2 the guard and the words,
  P3 the documents) with the generic fix-lane script, a Fable first and second verifier (LAW 1). It touches
  `web/lodestar_shell.py`, `lodestar/server.py` (STATIC_ASSETS) and `web/lodestar_studio.py` — files lanes S, X and C' also
  hold: build it AFTER they are carried in.
