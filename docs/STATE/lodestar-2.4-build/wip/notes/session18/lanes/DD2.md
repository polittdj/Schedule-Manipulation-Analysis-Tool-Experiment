# DD, round 2 — RE-ATTACK DESIGN-DD-v2 on today's #738, then FOLD to v3 (session 18, lead A184). QC-3: the plan is wrong until it survives.

WHY: DESIGN-DD-v2 (`$B/dd/DESIGN-DD-v2.md`; attack `$B/dd/ATTACK-DD.md`; v1 `$B/dd/DESIGN-DD.md`) was ruled by R-88 L1-L10
(`LEAD-RULINGS-A181.md`; the operator's answer R-84 (3): "a schedule's data date starts at its StatusDate; on Compare at the
status date of the MOST RECENT version" = the CURRENT role, Swap moves it) and measured BEFORE C' (R-127, R-129), lane S
(restore: R-98 / R-103 / R-105), lane X, CONV (R-139 … R-147) and RS (R-160 … R-162: a page-only sentence when a RESTORED record
carries done parts, and its interplay with "a date window / a typed data date") were carried into #738. Every seam it names
(`web/lodestar_schedule.py`, the record / `reports/session_payload.py`, the Title's settings text, the studio's words, the launch
tile, the restore sentence, `OnePagerDoc`) may have moved. Nothing of DD is built.

T = `$B/wt/DD` (detached at ba09ff5 = #738's head 35bb85e + notes). Read-only for both agents (prototypes in COPIES).
Lane P (print) and lane R (reader / record robustness: E-08-F2, E-11-F1/F2, E-20-F1, R-110 D1/D2/H1/N3 — N3 is a record WINDOW
ending 9999-12-31) are designed IN PARALLEL: name every file DD would own, and flag every overlap with lane R's N3 and lane P.

## STEP 1 — DD-A2, the ATTACKER (Opus high). Notes `$B/notes/DD-A2.md`; document `$B/dd/ATTACK-DD2.md`.
Read WHOLE first: DESIGN-DD-v2, ATTACK-DD, DESIGN-DD, R-84, R-86, R-88 (A181), R-98 / R-103 / R-105 (A182), R-139 Q5 /
R-160 / R-161 / R-162 (A183), and RS's notes (`$B/notes/RS-*.md`).
1. RE-ANCHOR every seam v2 names BY NAME on T (`git -C T log --oneline` since the design's commit for each file; read each hunk
   that touches the data date, the status date, the record's keys, the Title's settings text, restore, Compare, Swap).
2. RE-JUDGE every premise of v2's §1a table and L1-L10 on T with an EXECUTED probe where the code moved: the StatusDate as read
   today (the committed twin `00_REFERENCE_INTAKE/mpp/Large_Test_File.mpp` through the real upload door — StatusDate
   2025-02-07 per R-126's reading of the operator's file; measure the TWIN's), Compare's CURRENT role and Swap, a restore of
   each carrier (JSON record, workbook form route scripted and no-script, PPTX, PDF) with and without a typed date, the launch
   tile, the clear message, L1's "the record carries ONLY the date the slide DRAWS" against today's record writer (does any key
   now carry a date the slide does not draw?), L2's Title settings key.
3. NEW INTERACTIONS since v2 (each a premise; measure): (a) C' / RS: shading is judged against the DRAWN done point, which
   depends on the data date — a data date that starts at the status date instead of the clock MOVES which bars are shaded and
   which are named; print the census of every committed schedule's shaded / unshaded / named bars under "clock" vs "status
   date" (the twin's status date is in 2025: today's clock shades more); (b) RS's restored-shading sentence vs a status-date
   default after a restore; (c) lane S's restore rules (marking never lowered, R-105) — does DD add any restore path?
   (d) CONV's converter naming on the card — any date shown there?
4. THE PROTOTYPE: re-create v2 §2 exactly from its words in a COPY of T (`cp -r T $B/scratch/DD-A2/proto`), run v2 §3's
   witnesses and §5's pins on it, save its diff as `$B/dd/DD-v2-on-ba09ff5.patch`.
Verdicts SURVIVED / FELL / UNDECIDED, each with its printed line. lead_ruling_needed ONLY for a LAW 1 finding or a fact that
makes the operator's answer (R-84 (3)) unbuildable as worded.

## STEP 2 — DD-F2, the FOLDER (Opus high). Notes `$B/notes/DD-F2.md`; document `$B/dd/DESIGN-DD-v3.md`; patch `$B/dd/DD-v3.patch`.
Read DD-A2's notes and ATTACK-DD2 WHOLE (testimony: re-run any line you build on). Write DESIGN-DD-v3 as a COMPLETE design:
the rule (precise enough to build), every seam BY NAME on T, what fell and how the design changes, the census of 3 (a) as a
NUMBERS line the build must hold, files owned per sub-stage (DD-a, DD-b), the witnesses (each red on T), the mutants (each to go
red BY NAME), the pins that move BY NAME (measured on a v3 prototype in a COPY), what stays UNVERIFIED (A8: MS Project's own
fallback — the operator's machine only), and RULINGS THE LEAD MUST MAKE (yes / no, one decision each, default in brackets, the
measured reason beside it). Carry R-88's answers unless a measurement overturns one (then a question). Operator-facing words are
marked "default words, the operator's to change".
