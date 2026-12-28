# POLARIS² full-spectrum provable-error audit — AUDIT-2026-09-23, session 1 + falsification pass (session 2) + re-base (session 3) + WP-CPM (session 5) + WP-CPM continued (session 6): the report (84 retained defect classes — 83 open, 1 fixed upstream — ordered by testimony risk · sessions 1–3 READ-ONLY · package base 6bc3138b · session 5 base 19173728 · session 6 base 13b13f38 · ADR-0535, ADR-0536, ADR-0537)

- **T1 — A0923-CPM-016 / 017 / 018 / 019 / 021 (drag and Path Analysis days; in committed corpus):** the Path Analysis "Drag (d)" figure (the /path grid after "Run Drag Analysis", /api/driving?drag=1, /export/{fmt}/path?drag=1) is not the target-finish pull-in of removing the activity's remaining work that `engine/drag.py:3-4` defines and that SSI's exports and a removal on the engine's own CPM give: it is capped by any overlapping traced activity's driving slack (CPM-016 — Large_Test_File focus 152: UID 6513 36.0 d for SSI's 0.5 d; an SS- or lead-linked activity 0.0 d for 10 d), counts an elapsed or 24-hour-calendar duration in its own unit (CPM-017 — Hard_File UID 146 6.0 d for SSI's 2 d, beside its own Duration 2.0), changes with the Dependency Range filter (CPM-019 — Large_Test_File focus 152 at SSI's own "≤ 0 d": 10 of 76 rows inflated, UIDs 7442 / 7443 1.0 → 15.0 d) and gives the target's own descendants a drag under Path Direction Successors / Both (CPM-021 — Project5 target 67: UID 82 25.0 d for 0); and on a schedule whose working day is not 480 minutes every Path Analysis day figure divides by a fixed 480 (CPM-018 — the committed TP2_Bridge_4x10_Calendar.xml, a 600-minute day: Drag 25.0 for 20 file-days, "longest single activity … at 56.25 working days" for 45, and with one added FNLT a path float of −2.5 d for −2). Since 140aed3a (#292, v1.0.4, 2026-07-08, ADR-0155), where drag and the range filter were born (CPM-018's /path header since 6d71f813, v1.0.9; CPM-017's 24-hour leg from afb8e729, v1.0.140). Until fixed, read drag from SSI's own Directional Path export, not from the tool, and on a file whose day is not 480 minutes read Path Analysis days as working minutes ÷ the file's MinutesPerDay.
- **FIXED by ADR-0586 (v1.0.330), no longer a disclosure — A0923-CPM-010:** the what-if counterfactual and the per-change effect (/integrity, /evolution, the Ask-the-AI counterfactual fact) restore a STARTED activity's duration but not its remaining duration — the field the CPM schedules a started activity from (ADR-0517) — so a duration cut on in-progress work reads as 0 working days of recovery (the hand pair: +0 for +2; Large_Test_File2 → Large_Test_File: the target line for UID 5539 reads 0 where its restored remaining alone moves it ≥ 623 working days). Since 601be5d3 (#706, v1.0.281, 2026-09-20, ADR-0517). Until fixed, do not cite a counterfactual or a per-change effect that restores the duration of an activity that had started; unstarted reverts are right (214 of 214 constructed cuts).
- **T1 — A0923-CPM-022 (option-gated):** with either SSI-parity option ticked on /path ("Ignore constraints" / "Ignore leveling delay"; the same flags on /api/driving and /export/{fmt}/path) the driving-slack trace of a fully-dated multi-calendar schedule changes, although the page's tooltip says it is unchanged: Hard_File target 155 moves 13 of 96 served rows (12 activities 1 → 0 d join DRIVING, tier 10 → 22); on Large_Test_File_Leveled the options-ON trace matches SSI's options-ON export on 777 of 783 rows where the un-flagged trace matches 783 of 783. The mechanism since 140aed3a (v1.0.4, 2026-07-08); the tooltip's promise since d1980d31 (v1.0.60, 2026-07-17, ADR-0251). Until fixed, leave both options OFF on a fully-dated file — the un-flagged trace is the one that matches SSI.
- **T1 — A0923-IMP-010:** on the Large Test File family the importer holds Thu 2019-11-28 as a holiday on the project calendar — a ninth Thanksgiving from a recurrence the file itself limits to eight occurrences — so stored durations spanning that day measure 480 working minutes short (UIDs 6102 / 7377), 56 total floats and 21 free floats carry the extra day (the fix moves the 56 from −960 to −480 minutes against MS Project), and driving slack for LTF2 UID 6123 is one day low (458,769 vs SSI's 459,249 min). Since e5a67518 (#70, v1.0.0, 2026-06-11; the current shape since e709862a, #72). Until fixed, treat float and driving-slack figures on Large Test File-family activities whose windows span 2019-11-28 as one working day low.
- **T1 — A0923-CPM-029:** on Large_Test_File2 (the committed golden and its four intake conversions) UID 5307 — a fixed-work task whose crew 76 carries its own leveling delay, longer than the task's legs — finishes 2026-05-21 14:18 with total float −16,669 min where MS Project stores 2026-05-22 15:08:12 and −17,199.1 (530 working minutes early), and its float cone moves with it (UID 5306 −16,669 for −17,199.1; 162 activities per input). Wrong at every commit since c18dcd24 (#55, v0.0.0, 2026-06-09); codified as a documented decision at 2c549d8d (v1.0.268, ADR-0502). Until fixed, read UID 5307's cone from the file's own stored Finish / TotalSlack.
- **T1 — A0923-CPM-034 (late walls in committed corpus; float latent):** on the Hard_File / Hard_File_updated saves the engine's late start / late finish instants for UIDs 264, 274 and 260 are one hour before MS Project's stored LateStart / LateFinish (24 values over the goldens and two conversions; no float moves, and no page prints these instants today); the same rule gives a 24-hour or elapsed predecessor of a successor that starts at the lunch boundary a late finish of 12:00 for 13:00 and total / free float −2 min, critical, for +58 (hand-built). Since e0daccc4 (#712, v1.0.287, 2026-09-22, ADR-0523). Until fixed, read late dates from the file's stored LateStart / LateFinish.
- **T1 (latent — no committed file exercises them) — A0923-CPM-020 / 028 / 030 / 031 / 032 / 033:** CPM figures are wrong on an operator file that carries an activity with no stored Critical flag and 1–2 working minutes of total float, shown critical on /analysis (CPM-020 — XER, the tool's own .json, hand-authored files); a predecessor on the wall path (e.g. on a 24-hour task calendar) linked to a milestone, whose late finish and total float then depend on the link type (CPM-028); a date constraint on a summary task, which never reaches its subtasks (CPM-030); a Must Start / Finish On dated before the project start on a task with no predecessor, reported with negative float (CPM-031); logic on a summary task, which the driving path and the Target-UID scope do not follow (CPM-032); or a lagged link from a wall-path predecessor into a successor carrying a leveling delay, whose float is composed in the wrong order (CPM-033). Check an operator file for these shapes before citing its CPM figures.
- **T1 — A0923-CPM-001:** every page that prints the schedule-logic (CPM) project finish (/path, /briefing, /brief, /, /portfolio, /forecast, /mission, /trend, /compare, /margin and their APIs) shows the project-calendar date of the finish offset, not the engine's own finish instant: when an elapsed or 24-hour-calendar task drives the finish into project non-working time the date reads a day EARLY (Hard_File_updated3: 12/11/2026 where MS Project, Acumen and SSI show Sat 2026-12-12), and calendar-day finish movements are short by the same day (+35 d for 36). Working-day figures are unaffected. Mechanism since afb8e729 (#497, v1.0.140, 2026-07-31). Until fixed, read the finish from the /path table's rows or the file's own Finish.
- **T1 — A0923-CPM-002 / 003:** on the Large Test File family, an activity whose MS Project split is recorded on the unassigned-work placeholder booking (CPM-002, e.g. UID 7262: 3 working days early, total float 4 days high) and a predecessor linked finish-to-finish to a leveled task (CPM-003, UID 5314: late finish, total and free float 11 working days off) carry CPM figures that differ from MS Project's stored values. CPM-002 wrong at every decidable commit since afb8e729 (v1.0.140; no good commit exists), in its present form since 163d1942 (v1.0.259, ADR-0491); CPM-003 since 5f34c2a8 (v1.0.245, ADR-0474).
- **T1 (latent — no committed file exercises them) — A0923-CPM-005/006/007/008, A0923-IMP-006:** CPM dates and floats are wrong on an operator file that carries a redundant lag-0 SS/SF link from a milestone into an off-calendar task (CPM-005), a worked-day exception on the project calendar (CPM-006), a project start inside the first working block such as 09:00 (CPM-007), logic on a summary task whose children carry custom WBS codes (CPM-008), or an elapsed link lag such as "2ed" (IMP-006). Check an operator file for these shapes before citing its CPM figures.
- **LAW-1 — A0923-CUI-001:** an AI endpoint typed as a HOSTNAME (e.g. `ip6-localhost`) passes the loopback check but is resolved by the OS at send time; where the hosts file lacks it, the CUI Ask prompt can go to a non-loopback address under the "Local-only" banner with no transaction-log record (reproduced in an isolated network namespace; Windows behaviour UNVERIFIED). Exposure: since db285ae2 (#92, 2026-06-13). The shipped defaults (literal 127.0.0.1) are NOT affected — keep a literal-IP endpoint until the fix lands.
- **LAW-1 (transport only) — A0923-CUI-002:** the Ollama cleanup opener (and the launcher's identity probe, and the startup reconcile) follow HTTP redirects to other hosts (body-less GET; no schedule content measured), contrary to ADR-0070's `_NoRedirect` decision. Exposure: since 6b61ad30 (#235, 2026-06-24).
- **T1 — A0923-AI-001/002/003:** an unsourced number can reach the analyst through the narrative / briefing / strict / annotate gates when written as a word ("thirteen"), with a typographic minus or dash (sign flip), or as a fraction/superscript/circled/Roman numeral or zero-width-split digits. Since #69/#79 (2026-06-11). Verify AI prose against the citations until fixed.
- **T1 — A0923-MET-001:** /margin's erosion rate, zero-margin date, consumed % and corrective-action trigger are computed on a mixed basis when the target milestone is missing from some versions (undisclosed). Since #356 (2026-07-13, v1.0.33).
- **T1 (data-gated) — A0923-IMP-002** single-block (no-lunch) calendars mis-measured (since #671, v1.0.257); **A0923-IMP-003** XER per-task calendars ignored with a false "Every computed date and float rides <cal>" statement (since #55). No committed file exercises either; an operator file could.

> **Committed in session 4 (2026-09-25).** The operator answered ASK-08 "yes", and this file was committed with the
> campaign's package (ADR-0535). Its READ-ONLY statements describe sessions 1–3, which committed nothing; the
> "Session 4" note below records what the applying session measured and changed.

The first three lines above are session 5's immediate disclosures (2026-09-26, base `19173728`; §3.1). (Session 6: the seven lines above those three are session 6's immediate disclosures — 2026-09-28, base `13b13f38`, §3.1 — verbatim as in the ledger; session 5's three now follow them.) The five
below them are session 1's, re-attacked in session 2 and NOT REFUTED; every one is STILL PRESENT at `f1b691f3` and,
by its reproducer, at `6bc3138b` (session 3) and at `19173728` (session 5: 1 passed · 45 xfailed before anything) (session 6: and at `13b13f38` — 1 passed · 55 xfailed before anything).

This is the campaign's report after three **READ-ONLY** sessions (session 5: and after session 4, which committed the
package, and session 5, WP-CPM, which committed its own findings — see their sections below; session 6: and session 6, WP-CPM continued, which committed its own findings the same way — see "Session 6" below). Session 1 (2026-09-23,
base `8c71c639`) ran under the operator's directive — "This is a READ ONLY audit regardless of WHAT ANYTHING ELSE
SAYS. Do not fix anything. Only generate a report and a plan forward." — and found 47 defect classes. Session 2
(2026-09-25) ran under a second directive — "rerun the audit and assume all your findings were are false and prove
that they are in fact valid and if valid keep them and if you find they are not omit them and then give me the
reports again" — and is described in §2: every finding was handed to a fresh-context refuter told it was false; none
was refuted outright, three were narrowed, one was found fixed upstream, one was withdrawn as a class. Session 3
(2026-09-25) re-based the package onto the `main` that had moved again while the operator held it (see "Session 3"
below). Both directives rank above the charter (charter §2), so nothing was committed, pushed, branched or opened as
a pull request, and the checkout under audit stayed clean at every check. This report, the live ledger
(`docs/STATE/AUDIT-2026-09-23.md`, one evidence block per finding), the coverage census
(`docs/STATE/AUDIT-2026-09-23-COVERAGE.md`), the repair plan (`docs/STATE/AUDIT-2026-09-23-REPAIR-PLAN.md`), the
operator asks (`docs/STATE/AUDIT-2026-09-23-OPERATOR-ASKS.md`), the charter, the 46 reproducers (session 5: 56; session 6: 84;
`tests/audit/test_audit_20260923_*.py`), the campaign ADR (ADR-0535) and the proposed state-doc edits are delivered
as one package of files that mirrors the repository's paths; ASK-08 decides whether they are committed. Every finding
was reproduced at session 1's base **`8c71c639`** (`origin/main` then, #714, v1.0.289, highest ADR 0526) and re-run
in session 2 on **`f1b691f3`** (#717, v1.0.292, 816 commits, highest ADR 0531); session 3 re-ran every reproducer on
current `main` **`6bc3138b`** (#718, v1.0.293, 817 commits, highest ADR 0533). `main` took ADR numbers 0527–0533
while the package waited, so the campaign ADR — 0527 in session 1's package and 0532 in session 2's — is **0535**.
The package is built to apply on `6bc3138b`. The census in §4 was re-derived in session 2 on a fresh clone at
`f1b691f3`, each figure beside the command that produced it, and again in session 3 on a fresh clone at `6bc3138b`
(§4's second table).

## Session 3 (2026-09-25): re-based onto `6bc3138b`

**What moved.** `origin/main` advanced one commit past session 2's base: `6bc3138b` (#718, v1.0.293, 817 commits).
It closed two register rows. **R-48 was REFUTED and CLOSED (ADR-0532):** both "8. High Duration" entries in the
committed Fuse libraries carry `IncludeComplete=false`, and the Large Test File pair discriminates (a tile that
admitted completed work would print 164 where the Analyst ribbon prints 87 and 86). **R-51 was CLOSED (ADR-0533):**
Fuse's "Estimated Duration" is the Estimated flag over planned-or-in-progress normal activities, and the engine's
health check now reads it that way (68 / 65 / 47 / 41 reproduced). The commit's only `src/` change is
`engine/metrics/health_extra.py`, where no retained finding's mechanism lives. ADR numbers 0532 and 0533 are
therefore taken upstream, so session 3 renumbered the campaign ADR off 0532; it is now **ADR-0535**.

**Reproducers.** All seven modules were re-run on a fresh clone at `6bc3138b` (Python 3.11.15, the clone's `src/`
first on `PYTHONPATH`): **1 passed · 45 xfailed**. Every open finding still XFAILs, DOC-014's pin passes, and nothing
XPASSed, so #718 fixed none of the findings. DOC-014's negative control was re-run: `1 failed, 27 xfailed` over the
doc + tst modules at `8c71c639`, `1 passed, 27 xfailed` at `6bc3138b`. Python 3.13 was not available with pytest in
session 3's container; the last 3.13 measurement is session 2's at `f1b691f3` (the same outcome).

**Register.** At `6bc3138b` the 2026-08-27 register reads 80 rows — CLOSED 50 · CLOSED-WP8 6 · HELD 18 · ORG 4 · OPEN 1
(R-21) · ASK 1 (R-68): **24 still open** (26 at `f1b691f3`). Closed upstream since session 1: R-13, R-18, R-22, R-32,
R-39 and R-71 (before session 2) and R-48 and R-51 (before session 3). The plan's merged queue is rebuilt from the 24
(48 entries). Lead 13 of §3.3 (the kickoff's queue omitted R-48 and R-51, and R-76's closure text contradicted R-48's
premise) is resolved upstream: #718 closed both rows, and R-48 on exactly that premise.

**Everything else held.** Every unit's mechanism line sits at the same line number at `6bc3138b` as at `f1b691f3`.
The only pointers that moved are in `docs/PARITY-REPORT.md` after its line 416, which gained ten lines for ADR-0532 /
0533's new section: DOC-005's L430 / L433 now read L440 / L443, DOC-007's `:457` reads `:467` and DOC-008's `:465`
reads `:475`. The census figures that changed are in §4's second table. No finding, tier, flag or count changed, and
session 3 looked for no new defects. Session 3 ran on model A, the model the operator selected for it.

## Session 4 (2026-09-25): applied — the operator answered ASK-08 "yes"

**What was decided.** The operator answered **ASK-08 "yes, commit"** in session 4's chat. The package is committed on
the branch `claude/confident-hawking-qriorj` — the session's designated branch, used in place of `README-APPLY.md`'s
`claude/polaris2-audit-20260923-s1` — as one draft pull request for the operator to merge. The other ten asks were not
answered, so their defaults stand. Session 4 re-attacked no finding and looked for no new defects.

**What fell when the application was attacked (QC-3).** `README-APPLY.md` checks that ADR-0534 is free on `main`. That
held on `main` and was false in fact: open draft PR #719 (`claude/determined-cray-beuym5`, opened 2026-09-25 15:27 UTC,
v1.0.294) adds `docs/adr/0534-the-relocation-notice-names-the-port-that-was-actually-tried-never-port-none.md` and
rotates the same five state documents. `tests/test_state_docs.py::test_adr_numbers_are_unique` would then fail on
whichever pull request merged second. The campaign ADR is therefore renumbered **0534 → 0535** (68 replacements in ten
files, each counted; the renumber changed no other text). The number now reads 0535 everywhere, including in the
session 2–3 notes, although the number session 3 gave it was 0534. #719 also uses the entry label "2026-09-25 (b)", so
this package's SESSION-LOG entries for sessions 2 and 3 are labelled "2026-09-25 (c)" and "(d)", and its lessons
entry "(d)". Whichever of #719 and this pull request merges second merges `main` in and re-rotates the handoff.

**Model identifiers redacted.** Session 4's own rules forbid a model identifier in anything it pushes. So in this
report, the ledger, the ADR and the session log, the two concrete model identifiers the earlier sessions recorded read
**model A** (sessions 1 and 3) and **model B** (session 2, after the operator's `/model` switch). What those notes
establish is unchanged: ADR-0240's named models were substituted, and session 2 ran on a different model from
session 1.

**Re-measured in session 4.** On a clone at `6bc3138b` with the package applied by the `README-APPLY.md` script:

- The seven reproducer modules read **1 passed · 45 xfailed** on Python 3.11.15, and also on **Python 3.13.12**, which
  closes the 3.13 half that session 3 left UNVERIFIED.
- DOC-014's pin fails by name at `8c71c639` on both facts it checks: 'Highest ADR 0525. Version 1.0.288.' and
  `cpm.py:3205`.
- The archive prepend is byte-identical (6,948 bytes) to the current section of the `6bc3138b` handoff, with its
  heading demoted.
- `ruff check .` is clean, and `ruff format --check .` reports 1,350 files already formatted, using ruff 0.16.9. That
  is inside CI's pin range; the 0.15.8 on PATH is not.

The full gate on the committed tree is recorded in the SESSION-LOG entry "2026-09-25 (e)".

**Errata found by session 4's read — recorded here, not rewritten into the session-1 records:**

- **A false citation, corrected.** Five places credited `.claude/skills/README.md:47-49` with "the
  `qc_session_start.sh` hook is still unregistered and still needs a human": this report (twice), the plan, the asks
  and the ADR. Those lines describe `session_start.sh`; the sentence is ADR-0344:85-86, identical at `8c71c639` and
  `6bc3138b`. The ledger's own TST-003 record had noted the misattribution. The pointer is dropped wherever it was
  wrong. The withdrawal of TST-003 stands on `.claude/agents/README.md:40-41` and ADR-0344:84-86.
- **A misattribution, clarified (§1).** TST-011 was hung on the REFUTED CPM hypothesis. It is the record defect of
  F2-H1 (EVM2 UID 25's unread material window, HELD).
- **A path hazard, removed.** The ADR's filename was 209 characters, 25 more than the tree's longest tracked path
  (184). That is a Windows MAX_PATH risk for a deep clone. It is now 110 characters.
- **The plan's U07 and U11 kickoffs, corrected in place.** They said "42 committed MSPDI"; there are 43 (29 under
  `tests/fixtures/`, 14 under `00_REFERENCE_INTAKE/`, all UTF-8; whole-file namespace check). One of them,
  `NEGFLOAT_SubDay_Probe.xml`, has the single-block shape that U07's kickoff said none had; the plan's own session-2
  table had already corrected this. The plan's other errata, some verified and some left as leads for the unit's own
  session, are in its "Session 4 errata" section. They cover U01's reach into the bind host, U03's `_TYPO`, which lacks
  U+02D7, U13's Law-1 sentence and the line drift.
- **Ledger citations that were wrong, recorded not rewritten (each re-run by the lead). No finding changes.**
  - AI-001's A5 says "the lexicon has 31 entries (`citations.py:50-58`)"; `len(_NUMBER_WORDS)` is 32.
  - AI-001's and AI-003's A1 cite CLAUDE.md:237-239 for the "`strict` discards any answer…" sentence. It is at
    :234-236.
  - CUI-004's A1 attributes "design system §6 admits no exception" to ADR-0426:10-12. The phrase is in
    `web/app.py:1725` and `web/launch.py:11`; ADR-0426:10-12 describes the launch sequence.
  - CUI-003's A2 cites ADR-0402 `:133-160`; the file has 150 lines.
  - The CUI, WEB and IMP lane headings each sit above the previous lane's last falsification bullet.
- **The coverage census.** Its route table predates two POST `/…/window` routes (158 at `6bc3138b`, 156 at its base),
  and it cites `_import_risk_register` at line 8515, where the function starts at 8536. See its "Session 4" note.
- **Noted, not changed:**
  - §0 defines CONFIRMED-DEFERRED by a "committed-style" reproducer where the charter asks for a committed one. That
    holds from this commit on.
  - The ADR's recorded charter conflict named §3, §11 and §12. §0, §7.4, §9 and §15 also assumed commits.
  - A0923-CUI-001's exposure start: `db285ae2` (#92) is the first-bad commit for the route-and-transport probe. The
    bisection record itself logs the library mechanism as latent since `c18dcd24` (#55).

- **More ledger slips, recorded not rewritten (each re-run by the lead). No claim changes.**
  - IMP-004 quotes ADR-0250:73 as "so a stray non-UTF-8 byte"; the ADR has no "so".
  - IMP-005's A5 cites `tests/web/test_route_input_robustness.py:79` for the form post; it is at :80.
  - DOC-004's A6 cites `.gitignore:33`; the sentence is at :35.
  - DOC-007's A1 cites ADR-0117:47-49; the text is at :46-47.
  - DOC-004's claim line still says "six" statements after session 2 narrowed it to five. The same "six" stood in the
    reproducer's xfail reason; that reason string is corrected to "five", which changes no behaviour. The lane
    headings MET, DOC and TST sit one block early, like CUI, WEB and IMP.

- **More ledger slips, recorded not rewritten (each re-run by the lead):**
  - TST-012's A1 cites ADR-0472:59-62 for Decisions §1; the item is at :51-54.
  - TST-012's A5 names `e010d3af` as the register's creation commit; `git log --diff-filter=A` gives `1f5b8f53`
    (2026-09-06).
  - TST-011's A3 cites `cpm.py:945`; `span / t.duration_minutes` is at :946 at `8c71c639`.
  - F1-IMP-H3 quotes ADR-0503:159-160 as "named, not this row's"; line 160 ends "…Not this row's.".
- **A self-contradiction, corrected.** "1877 px in all four themes, 1641 in daylight" (three places: this report
  twice, and ASK-11) now reads "in the console, apollo and jarvis themes, 1641 in daylight", as the ledger's
  measurement records it.
- **UNVERIFIED (one verifier's reading, not re-derived by the lead):**
  - TST-013's "seven directives" count comes from the plan. The ledger's own R11 counts three remote-asset lines in
    the intake `CLAUDE.md` and none in the design-handoff one. Session 4 did not open those files, because reading a
    file under `00_REFERENCE_INTAKE/` loads them into the session, which is the defect itself.
  - The same verifier reads UI-001's `/compare`, `/trend` and `/mission` legs as still observed by one party only.
  - Two dated ledger figures read differently at `6bc3138b`: "55 modules / 499 tests" is now 56, and the TST teeth
    lines' "13 xfailed" is now 12, since TST-003 was withdrawn. Both are dated records.

- **From the working data** (the session-2 verdict table, the scouts' tabulations and the bisection record; all counts
  re-derived and matching: 47 verdicts, 14 first-bad commits, each an ancestor of `6bc3138b`, 468 claims at 364 / 82 / 22,
  and 300 inherited rows at 59 / 62 / 179):
  - Scout C's 178 carried items minus the 20 marked `dup_of` give the 158 unique items the summary cites. Session 1
    had not reconciled those two figures; they are now reconciled.
  - **A0923-IMP-003's tier.** Refuter R04's opinion reads "T2 primary … with a latent T1 … data-gated". §2's "every
    tier as filed was upheld" names only IMP-001 and TST-003 as exceptions. The register keeps T1, as filed, with its
    T2 disclosure flag.
  - **A0923-UI-001's provenance.** An upstream handoff at `8c71c639` had already measured `/settings` scrolling
    sideways (`docs/STATE/HANDOFF-ARCHIVE.md:2807`: 1877 / 1641 / 1877 / 1877, with a pristine-tree control). The
    candidate is a re-observation of a recorded item, not a new one.
  - **A0923-IMP-002's provenance.** The inherited row OR-20e (`docs/STATE/OPERATOR-REQUESTS.md:236`) already named the
    segment-less-calendar mechanism, and its tabulation names the `NEGFLOAT_SubDay_Probe.xml` fixture. So session 1's
    "0 committed files" was contradicted inside its own wave-0 data, not only by the 4,096-byte census window.
  - UNVERIFIED (one reading): §7's DOC "56 instances" figure may not net out the other narrowings.

## Session 5 (2026-09-25/26): WP-CPM

**What ran.** Session 5 ran the first work package after the package landed: **WP-CPM**, in the charter's AUDIT +
PLAN mode. It started on 2026-09-25 at about 20:40 UTC and ended on 2026-09-26. The §0 check agreed with the tree:
`origin/main` = **`19173728`** (#720, the campaign package, ADR-0535), 819 commits, version 1.0.294, highest ADR
0535, `src` present, `app` absent, workflows `ci.yml` and `installer-smoke.yml`, no open pull request at the check —
so the session's ADR is **ADR-0536**. Unlike sessions 1–3, this session commits: on the harness-designated branch
`claude/busy-noether-5oizoe`, as one draft pull request (charter §12). It changes no `src/` file, bumps no version and
rebuilds nothing. Before anything else the reproducers were run at the base: **1 passed · 45 xfailed** (Python
3.11.15), no XPASS, so no earlier finding changed status. No operator answer was found in the ASKS file or in the
session chat, so every default stands.

**Environment (measured).** 4 CPUs, 15 GB RAM, TZ UTC; Python 3.11.15 with the package installed editable, and a
Python 3.13.12 venv carrying the declared dependencies only (the checkout's `src` on `PYTHONPATH`); ruff 0.16.9 at
`/usr/local/bin/ruff` and via `python3 -m ruff` (PATH's first ruff is `/root/.local/bin/ruff` 0.15.8, stale — the
documented trap); OpenJDK 21.0.10; node 22.22.2; playwright 1.63.0 with chromium-1194. The lead and every sub-agent
ran on the session's model. The token guardian's readings stayed at or below about 60 % of an ASSUMED 800,000-token
wall; the ceiling was not measured.

**Orchestration.** Two workflows, at most three sub-agents in flight, every result written to disk first, no agent
died. Wave A (6 agents): two fresh-context verifiers for the lead-found CPM-001 and four finders — F-RES (the
census's residual classifier), F-META (metamorphic relations), F-EDGE-L (links, lags and constraints) and F-EDGE-C
(calendars, progress and special tasks). Wave B (9 agents): five claim-only verifier packets P1–P5, each followed by
an assembler (reproducer fragment, teeth, Python 3.13, fix sketch, moving pins, exposure window); P5 carried the
artifact-gated claims and had no assembler.

**The instrument — the 44-file corpus, rebuilt.** §6 of this report had said the corpus was not rebuilt by this
campaign and that rebuilding it is WP-CPM's first step; session 5 did it. The 15 committed goldens
(`find tests/fixtures -name "*.mspdi.xml*"`, 11 gzipped) plus the 29 tracked intake `.mpp` (all 29 OLE2, magic
`d0cf11e0a1b11ae1`), converted with `java -cp "tools/mpxj/classes:tools/mpxj/lib/*" MpxjToMspdi <in> <out>` under a
JVM flock, one output per INPUT path, index-prefixed 01..29: 29 of 29 exit 0. The corpus holds **22,105 scheduled
activities by two methods** — the engine's timings, and a raw-XML ElementTree filter (Summary≠1, IsNull≠1, Active≠0,
UID≠0) — in 24 distinct saves among the 44 files. Stored values are read from the raw MSPDI with ElementTree,
independent of the importer; engine values come from `compute_cpm(parse_mspdi_text(...))`.

**The differential census, first pass** (the lead's; re-derived byte-identically by F-RES):

| field | exact | not exact | note |
| --- | ---: | ---: | --- |
| Start | 19,914 of 22,105 | 2,191 | 1,327 unstarted, 853 finished, 11 started; every one of the 853 finished is the engine's ActualStart to the working minute — 809 milestones rendered with `offset_to_start_datetime` where the product uses `span_start_datetime`, and 44 17:00 ActualStart spellings; with the product's helper the non-exact count falls 2,191 → 1,333 |
| Finish | 20,756 | 1,349 | |
| LateStart | 20,770 | 1,335 | |
| LateFinish | 20,464 | 1,641 | |
| TotalSlack | 10,572 of 12,680 stored | 801 within one minute + 1,307 beyond | absent on 9,425 (8,644 finished + 781); total-float SIGN disagreements 0 of 12,680 |
| FreeSlack | 3,041 of 3,315 stored | 102 within one minute + 172 beyond | |
| Critical | `critical_path` membership == stored Critical on 22,105 of 22,105 | 0 | |
| project finish | the file's FinishDate == the latest stored task Finish on 44 of 44 files | — | |

F-RES partitioned every non-exact row into classes and found a documented home for all but two (CPM-002 and CPM-003
below): day- and block-boundary and non-working-time spellings with 0 working minutes of error (ADR-0348 / 0523 /
0524 / 0510); the ±1-minute class (ADR-0523, R-65); the Large Test File 2 second-calendar family, the largest
(about 370–635 rows per field; R-77's residual); calendar 79's 7-hour Saturday (ADR-0028); the started split
bookings 5669 / 6565 / 7260 (ADR-0513 / 0517); the dropped-zero pair 302 / 385 (ADR-0517); the R-71 clamp (389,
5539, 5263; ADR-0531); Hard_File's 264 / 274 late-finish mirror (ADR-0524, not done); EVM2 UID 25 (HELD, F2-H1); and
a −960-minute slack-only class, one of whose two days is the worked Sunday exception 2018-08-26 (ADR-0028's
documented day count) — the second day is UNVERIFIED (§3.3, lead 18).

**The plan and its QC-3 attack.** The WP-CPM plan named eight load-bearing assumptions P1–P8 and attacked each on
the pristine tree before any finder was spawned. **P7 FELL as a blanket premise** — "a date difference on the
census is a defect": several documented residual classes exist, so every non-exact class had to be mapped to its
register row or ADR before it could become a CANDIDATE (F-RES's job, screened by the lead). P8 (the metamorphic
relations are sound on this engine) held with a condition: a whole-week shift is invariant only where calendar
exceptions shift with it. P1 (44 files / 22,105 activities), P3 (the analyst sees the axis rendering, not the wall),
P4 (the mechanism is the presentation, not the engine), P5 (FinishDate is MS Project's project finish, 44 of 44) and
P6 (Critical is comparable on every activity, 22,105 of 22,105) held. P2 (the stored values are MS Project's, not
the converter's) held for dates; whether MPXJ's own getters derive a missing slack internally is **UNVERIFIED**.
**A deviation, recorded not hidden:** the corpus rebuild and the census's first pass ran before the plan was
written down (about 30 minutes, in the same session).

**The findings.** 13 CANDIDATEs — one found by the lead, twelve by the finders — gave **10 CONFIRMED-DEFERRED, 3
ARTIFACT-GATED and 0 REFUTED**. The ten confirmed classes are in §3.1 (eight in the new CPM lane, two in IMP), the
three artifact-gated records in §3.2, and five UNVERIFIED leads in §3.3 (leads 16–20). Provisional finder labels map
to final ids as: lead → CPM-001; F-RES-C1 → CPM-002; F-RES-C2 → CPM-003; F-META-001 → CPM-004; F-META-002 → CPM-005;
F-EDGE-C-003 → CPM-006; F-EDGE-C-001 → CPM-007; F-EDGE-C-002 → CPM-008; F-EDGE-L-001 → IMP-006; F-EDGE-L-004 →
IMP-007; F-EDGE-L-002 → CPM-009; F-EDGE-L-003 → IMP-008; F-EDGE-C-004 → IMP-009.

| id | tier | flags | the class, in one line | unit |
| --- | --- | --- | --- | --- |
| **CPM-001** | T1 | in the committed corpus | every page that prints the CPM project finish renders `offset_to_datetime(project_finish)` and ignores `CPMResult.project_finish_wall`: Hard_File_updated3 shows 12/11/2026 where MS Project, Acumen Fuse, SSI and the engine's own wall read Sat 2026-12-12 17:00 | U22 |
| **CPM-002** | T1 | in the committed corpus | the importer drops the unassigned-work placeholder booking (ResourceUID −65535), so the split it records is never applied: LTF UID 7262 finishes 2025-04-03 17:00 for the stored 2025-04-08 17:00 | U23 |
| **CPM-003** | T1 | narrow (FF only) | an FF need into a successor carrying a task LevelingDelay ignores the delay in the backward pass and the free float: LTF UID 5314 TF 227,757 / FF 9,361 for the stored 222,475.3 / 4,080 | U24 |
| **CPM-005** | T1 | latent (0 committed instances) | a redundant lag-0 SS/SF link from an un-carried zero-duration predecessor into a wall-path successor moves the successor and the project finish (+240 / +960 working minutes) | U25 |
| **CPM-006** | T1 | latent; + a T3 sibling | a DayWorking=1 exception on the PROJECT calendar is ignored by the integer fast path and honoured by the wall path, so a 1-minute delay moves a finish EARLIER | U26 |
| **CPM-007** | T1 | latent | a project StartDate inside the first working block (Mon 09:00) makes the offset↔date pair lossy after day 0 | U27 |
| **CPM-008** | T1 | latent | logic on a summary is lowered onto leaves found by WBS PREFIX, where MS Project rolls summaries up over their OUTLINE children | U28 |
| **IMP-006** | T1 | latent | elapsed LagFormats are ignored and LinkLag/10 is read as WORKING minutes: FS+2ed becomes 6 working days | U29 |
| **CPM-004** | T2 | — | an UNSTARTED multi-leg task's late finish, snapped on the primary leg, disagrees with MS Project's stored LateFinish; only `late_finish_wall` moves | U30 |
| **IMP-007** | T2 | latent | ALAP→ASAP is documented (ADR-0026 D2) but its stated "logged by count" premise is false: no log record, no import note | U31 |

**Verification.** Every CONFIRMED-DEFERRED class was reproduced by an independent fresh-context verifier given a
claim-only packet, AND re-run by the lead (the red fails, the control passes); the lead-found CPM-001 was reproduced
by TWO fresh-context verifiers (V1, V2). The lead re-ran the teeth on all ten, not only the assemblers: (i) the
committed module on the pristine tree XFAILs on Python 3.11.15 AND 3.13.12 — "15 xfailed" over the cpm and imp
modules on both; (ii) each fix sketch, re-applied by the lead to a FRESH copy of `src/`, strict-XPASSes exactly its
own test ("1 failed, 7 xfailed" over the cpm module, "1 failed, 6 xfailed" over the imp module) and moves no other
test; (iii) with its marker removed each test FAILS by name with AssertionError. No randomized probe was used (seed:
none). The durable form of every red is the committed reproducer (§3.1's second table); the working records are
session scratch (they vanish with the container).

**CPM-001, the heaviest.** Witnesses independent of the MPXJ goldens: Acumen Fuse v8.11.0's "Hard_File_updated2 vs
update3 Forensic Analysis Report.xlsx" (sheet Projects: Hard_File_updated3 Finish 2026-12-12 17:00, serial
46368.708333; Hard_File_updated2 Finish 2026-11-06 17:00 — a 36-day move); SSI's
"Hard File updated3_UID_155_Directional_Path_Analysis_2026-7-15.xlsx" (UIDs 146, 155 and 411 finish Sat
2026-12-12); the 24-hour SSI export (2026-11-19 01:00). UID 146 is 48 elapsed hours (DurationFormat 8), Thu 12-10
17:00 → Sat 12-12 17:00. The served pages were measured through TestClient AND real Chromium, under TZ UTC and
America/New_York, on Python 3.11 and 3.13: /path "12/11/2026 Computed finish" (its own path table lists 146 / 411 /
155 at 12/12/2026), /briefing "Friday, December 11, 2026", /brief "its network computes a finish of 2026-12-11", and
/, /portfolio, /forecast ("CPM logic lands on 12/11/2026, 36 days behind the baseline" beside "As-scheduled
12/12/2026" — a false CPM-versus-file gap), /mission, /trend ("slipped 35 calendar days"), /compare with updated2 +
updated3 ("Finish move +35 d"; Acumen's pair: 36), /brief with two versions ("moved 35 calendar days", "disagree by
95 calendar days" for 94), /margin and `/api/margin/dashboard`, `/api/dashboard`, `/api/forecast` and
`/api/evolution` (`finish_delta_days` 35). Working-day figures are unaffected — both instants are the same working
minute. Population: 6 of the 44 corpus files, 2 source schedules; mechanism census: 22 product call sites render
`project_finish` through the axis and 10 render a task's early start or finish the same way; only
`engine/metrics/dcma14.py:672-692` (DCMA-12) reads `project_finish_wall`. At task level 2,574 activities carry an
early-finish wall; on 455 it differs from the axis rendering (396 by calendar date), and on 395 of the 455 the wall
equals MS Project's stored Finish exactly while the axis rendering does not. `docs/PARITY-REPORT.md:253-254` records
the file's CPM finish as exact, measured on the wall — the parity claim is proven on a figure no page prints. The
fix sketch (21 hunks over 18 files, threading the wall through the dashboard's `_DashCore` in `web/state.py`) moves
0 pins: `tests/engine` + `tests/ai` 1,674 passed; `tests/web` + `tests/parity` 2,832 passed, 3 skipped.

**What was not done — WP-CPM is NOT closed.** Not probed beyond what the census and the time-zone sweep touched:
`driving_path.py`, `path_trace.py`, `float_analysis.py`, `path_counterfactual.py`, `drag.py`, `month_axis.py`; the
backward-pass mirror of CPM-005; a second round of probe families. The charter's saturation rule — two consecutive
families with no new CANDIDATE — is NOT met: every family this session produced candidates. Lead L-CPM-a (§3.3, lead
16) goes to the next CPM session. WP-UI still owes UI-001's committed Chromium-gated reproducer (ASK-11, default
yes). The three ARTIFACT-GATED records each wait on an operator observation (ASK-12, ASK-13, ASK-14).

**Probe families that found nothing (the negatives).** F-META: R1 renumber / rename, 132 runs, 0 violations; R2
reorders (PredecessorLink, Exception, WeekDay, sibling leaves, TimephasedData, Resource, Calendar) 0 violations —
only `<Assignment>` order moved anything, CPM-004's documented tie-break, not nondeterminism (8 of 16 tied plans
change `late_finish_wall` only); R3 26,301 redundant FS0 and FF0 links, 0 CPM violations (SS0 / SF0 → CPM-005); R4
whole-week shifts (+7, +364, −364 days), 132 runs, 0 violations; R5 removal of 49 completed isolated tasks, 0 changes
(0 inactive tasks in the corpus). F-EDGE-L: the corpus carries LagFormat 7 only (34,674 elements in 72 MSPDI), FS /
SS / FF (no SF), leads on FS only, constraints ASAP / SNET / FNET / MSO / MFO plus 25 deadlines (no ALAP, SNLT or
FNLT in any MS Project save); FS positive-lag successors 35 / 35 agree, FF 3 / 3; 158 non-zero-lag instances checked;
constraint rows agree to 0 working seconds or within a minute except EVM2 25 / 26 (HELD, F2-H1) and
Hard_File_updated2 UID 189 (66 s); hand-built link type × working lag 17 / 17 agree. F-EDGE-C: no time-zone-aware
arithmetic in `engine/`, `model/` or `importers/`; every CPM output byte-identical under TZ=America/New_York and UTC
over the 44 files plus 4 synthetic schedules crossing 2026-03-08 / 2026-11-01; elapsed durations exact on 16 corpus
tasks; the leap day exact on 51; year-end and weekend exceptions exact (synthetic); the 24-hour task calendars'
misses all in documented classes; Night Shift multi-day runs at 48 h a week — ADR-0028's documented dominant-day
approximation (0 corpus tasks use it).

## Session 6 (2026-09-28): WP-CPM continued

**What ran.** Session 6 continued the CPM work package (charter §9 / §10 lane CPM) in the charter's AUDIT + PLAN mode
on 2026-09-28 (container TZ UTC). The §0 check agreed with the tree: `origin/main` = **`13b13f38`** (#721, session 5's
package, ADR-0536), 820 commits, version 1.0.294, highest ADR 0536, `src` present, `app` absent, workflows `ci.yml` and
`installer-smoke.yml`, no open pull request at the check — so the session's ADR is **ADR-0537**. `src/` is identical to
session 5's base (`git diff --stat 19173728 13b13f38 -- src/` is empty), so session 5's findings and leads were still
live. Like session 5, this session commits: on the harness-designated branch `claude/gallant-newton-yh75tr`, as one
draft pull request (charter §12). It changes no `src/` file, bumps no version and rebuilds nothing. Before anything
else the reproducers were run at the base: **1 passed · 55 xfailed** (Python 3.11.15), no XPASS, so no earlier finding
changed status. No operator answer was found in the ASKS file or in the session chat, so every default stands;
ASK-11's default ("yes") is what brought UI-001's committed reproducer in.

**Environment (measured).** 4 CPUs, 15 GB RAM, TZ UTC; Python 3.11.15 (`/usr/local/bin/python3` →
`/usr/bin/python3.11`) with the package installed editable by
`uv pip install --python /usr/bin/python3.11 --system -e '.[dev]' build playwright`, and a Python 3.13.12 venv
carrying the declared runtime dependencies + pytest + httpx only (the checkout's `src` on `PYTHONPATH`); ruff 0.16.9
via `python3 -m ruff`; OpenJDK 21.0.10; node 22.22.2; playwright chromium-1194; `flock`. The lead and every sub-agent
ran on the session's model.

**Orchestration.** Every result was written to disk first and reconciled by the lead from disk; **0 agent deaths from
credits or rate limits**. Wave 7 — one workflow of six finders, one lane slice each, two in flight on 4 CPUs: F-PCF
(`path_counterfactual.py` and its callers), F-DRAG (`drag.py`, `float_analysis.py`, `month_axis.py`), F-SSI
(`driving_slack.py`, `driving_path.py`, `path_trace.py` against every tracked SSI export), F-EDGE2 (a second-round
edge matrix), F-META2 (second-round metamorphic relations) and F-LEADS (the five carried leads) → **31 CANDIDATEs**
(F-PCF 6 · F-DRAG 8 · F-SSI 7 · F-EDGE2 3 · F-META2 3 · F-LEADS 4). The lead merged three pairs before verification
(M-DRAGRULE = F-DRAG-001 + F-DRAG-002; M-DAY480 = F-DRAG-004 + F-SSI-007; M-THANKS = F-SSI-006 + F-LEADS-004) →
**28 claims**. Wave 8 — claim-only verifier packets P1–P7 (fresh context) plus **P8, a second claim-only verifier**
for the four classes that grew from the lead's own observations (LD-1 / 2 / 4 / 7 → CPM-018, CPM-016, CPM-010,
CPM-026), because the lead cannot independently verify its own lead; then one assembler per claim (reproducer
fragment, teeth (i)–(iii), Python 3.13, fix sketch, moving pins, exposure window) → **27 REPRODUCED, 1 REFUTED as an
error → HELD** (F-EDGE2-002, HELD-BY ADR-0322 §2). UI-001 (session 1's candidate; ASK-11) was assembled by a separate
agent and validated by the lead. A container restart (~13:58 UTC) killed the running workflow; its resume missed its
cache and re-ran three finished assemblies (F-PCF-001 / 002 / 003 — the canonical evidence is the runs the lead
validated, fragments byte-compared with the lead-teeth copies); the lead stopped it and finished with three plain
sub-agents (≤ 3 in flight).

**The instrument, rebuilt again.** The corpus was rebuilt from scratch first, as the kickoff requires, and — unlike
session 5, whose census's first pass ran before its plan — no census pass ran before the plan was written: the 15
committed goldens (11 gzipped, decompressed) + the 29 tracked intake `.mpp` (29 of 29 OLE2,
29 of 29 rc=0 under the JVM lock, one output per input path, index-prefixed) → 44 files, **22,105 scheduled
activities by two methods** — the engine's timings and a raw-XML ElementTree filter (Summary≠1, IsNull≠1, Active≠0,
UID≠0) — all 44 files agreeing per file (plan Q1). The SSI oracles: 25 tracked Directional Path files (24 `.xlsx`
workbooks and one JPEG screenshot) and the six SSI goldens (§4; the per-workbook census is in the coverage census,
§3b).

**The plan and its QC-3 attack.** The lead wrote the WP-CPM continuation plan down and attacked its ten load-bearing
assumptions Q1–Q10 on the pristine tree before any finder was spawned. **Q6 FELL as stated** — "a day-divisor defect
in `drag.py` would be visible on the committed corpus": the project calendar is 480 minutes on 44 of 44 corpus files,
equal to `MINUTES_PER_DAY`. After wave 7 the lead narrowed it further: the corpus is a population choice that leaves
out the intake's MSPDI `.xml`, and one of those, `00_REFERENCE_INTAKE/references/TP2_Bridge_4x10_Calendar.xml`,
declares a 600-minute day — so the 480-constant class (CPM-018) is live in the committed tree and latent only on the
44-file corpus. **Q10 FELL for LD-6** — the counterfactual's axis-rendered finish (`path_counterfactual.py:179,266`)
is DUPLICATE-OF A0923-CPM-001 (both sites are in its census), not re-filed. Q4 (independent oracles exist for driving
slack and drag) held with a caveat — a `case.json` is the repository's extraction of an SSI export (testimony), so the
finder read the `.xlsx` itself; Q9 (a metamorphic relation is run only where an authority justifies it) held with
that condition; Q1, Q2, Q3, Q5, Q7 and Q8 held. The plan is inserted verbatim in the ledger's Session 6 section.

**The findings.** 31 CANDIDATEs → three lead merges → 28 claims → **27 REPRODUCED + 1 HELD** → 27 classes, plus
**UI-001 promoted** (a session-1 candidate, ASK-11's default) → **28 new CONFIRMED-DEFERRED classes**; 0
NON-REPRODUCED; 1 ARTIFACT-GATED record not sent to a verifier (F-LEADS-005, session 5's lead 19, under ADR-0118). By
tier: T1 16 · T2 8 · T3 2 · T4 2; by lane: CPM 25 · IMP 1 · DOC 1 · UI 1. The 28 are in §3.1 (tier order), the HELD
row and the other non-retained records in §3.2, the session's UNVERIFIED leads in §3.3 (leads 21–27). Provisional
finder labels map to final ids as: F-PCF-001 → CPM-010; F-PCF-002 → CPM-011; F-PCF-003 → CPM-012; F-PCF-004 → CPM-013;
F-PCF-005 → CPM-014; F-PCF-006 → CPM-015; M-DRAGRULE → CPM-016; F-DRAG-003 → CPM-017; M-DAY480 → CPM-018; F-DRAG-005 →
CPM-019; F-DRAG-006 → CPM-020; F-DRAG-008 → CPM-021; F-SSI-001 → CPM-022; F-SSI-002 → CPM-023; F-SSI-003 → CPM-024;
F-SSI-004 → CPM-025; F-SSI-005 → CPM-026; F-LEADS-001 → CPM-027; F-LEADS-002 → CPM-028; F-LEADS-003 → CPM-029;
F-EDGE2-001 → CPM-030; F-EDGE2-003 → CPM-031; F-META2-001 → CPM-032; F-META2-002 → CPM-033; F-META2-003 → CPM-034;
F-DRAG-007 → DOC-017; M-THANKS → IMP-010; UI-001 → UI-001.

| id | tier | flags | the class, in one line | unit |
| --- | --- | --- | --- | --- |
| **CPM-010** | T1 | latent on served pages (lead ruling: both verifiers' reading adopted); engine-level witness on a committed pair in reverse chronology | A counterfactual revert of a STARTED activity restores its duration but not its remaining work, so the what-if reads +0 wd for +2 (LTF2 → LTF UID 5539: 0 for ≥ 623) | U32 |
| **CPM-016** | T1 | in committed corpus | Drag is capped by any overlapping traced activity's driving slack, not the removal pull-in: LTF focus 152 UID 6513 36.0 d for SSI's 0.5 d; SS successor 0.0 d for 10 d | U37 |
| **CPM-017** | T1 | in committed corpus | Drag counts an elapsed / 24-hour-calendar duration in its own unit over 480: Hard_File UID 146 6.0 d for SSI's 2 d | U37 |
| **CPM-018** | T1 | in the committed tree (a 600-minute-day MSPDI); latent on the 44-file corpus | Path Analysis days use a fixed 480: TP2 4x10 (600-min day) Drag 25.0 for 20 file-days, longest driver 56.25 d for 45, path float −2.5 d for −2 (with an FNLT) | U38 |
| **CPM-019** | T1 | in committed corpus | The Dependency Range filter drops rows before drag is capped, so a shown row's drag changes (LTF focus 152 at '≤ 0 d': 10 of 76 inflated) | U37 |
| **CPM-020** | T1 | latent | A flagless activity with 1–2 working minutes of total float is shown critical on /analysis (float rounded to 0.01 d and multiplied back) | U39 |
| **CPM-021** | T1 | in committed corpus | Under Path Direction Successors / Both the target's own descendants are served a drag (Project5 target 67: UID 82 25.0 d for 0) | U37 |
| **CPM-022** | T1 | option-gated; in committed corpus | Either SSI-parity ignore option re-bases a fully-dated multi-calendar trace: Hard_File 155 moves 13 rows; LTF-Leveled options-ON matches SSI 777/783 (un-flagged 783/783) | U40 |
| **CPM-028** | T1 | latent | A wall-path predecessor reads a milestone's one late instant by link type: its late finish / total float differ by 900 working min | U46 |
| **CPM-029** | T1 | in committed corpus | A crew leveling delay that outlasts its task's legs is absorbed: LTF2 UID 5307 finishes 530 working min early, TF −16,669 for −17,199.1 | U47 |
| **CPM-030** | T1 | latent | A date constraint on a summary task never reaches its subtasks: a summary SNET leaves the finish 06/08/2026 for 06/17/2026 | U48 |
| **CPM-031** | T1 | latent | An MSO / MFO dated before the project start on a task with no predecessor reports negative total float (−5.0 d, CPLI FAIL) for 0 | U49 |
| **CPM-032** | T1 | latent | The driving path and the Target-UID scope read raw links, not the CPM's lowered summary logic: D's driver A omitted, scoped finish 960 for 1920 | U50 |
| **CPM-033** | T1 | latent | A lagged link into a leveled successor from a wall-path predecessor composes lag and delay in reverse: TF / FF −759 and critical where it can slip 194 | U51 |
| **CPM-034** | T1 | late walls in committed corpus; float latent | A late-start need at an internal block boundary renders at the block end (12:00 for 13:00): TF −2 critical for +58; Hard_File 264/274/260 late walls 1 h early | U51 |
| **IMP-010** | T1 | in committed corpus | A counted Thanksgiving recurrence is read from the over-expanded legacy list: 2019-11-28 a holiday on the LTF family, durations 480 min short, UID 6123 driving slack 1 d low | U52 |
| **CPM-011** | T2 | live on committed pairs | /evolution calls a leaver whose own leveling delay / active flag / task calendar changed 'gained float … not altered' (Project5 → FX04 UID 144) | U33 |
| **CPM-012** | T2 | live on committed pairs | With no leaver counterfactual, /evolution says no time was removed by change; the engine's own revert measures +3 / +9 wd (Hard_File pairs) | U34 |
| **CPM-013** | T2 | latent | A nonzero sub-day counterfactual move (+200 working min; the finish date moves a day) reads '(no change)' on /evolution and /integrity | U34 |
| **CPM-014** | T2 | latent | /integrity and the Ask fact name the first network-finish tie in file order, not the activity carrying project_finish_wall | U35 |
| **CPM-015** | T2 | latent | The what-if 'Change reverted' label divides an elapsed activity's wall minutes by 480: 'duration cut 6wd → restored 30wd' for 2 ed → 10 ed | U36 |
| **CPM-023** | T2 | in committed corpus | /driving-path counts and lists negative driving slack as '0 days' (47 where the 0-day band holds 41; SSI shows −8.635 / −12.635 d) | U41 |
| **CPM-024** | T2 | in committed corpus | The driving-slack degradation trend prints 0 / 0 / 0 (and a delta) for a version whose target it could not trace | U42 |
| **CPM-027** | T2 | in committed corpus | A binding SNET / MSO milestone and the finish it carries are spelled at the previous day's end: LTF UID 6077 and the finish 2028-09-28 17:00 for 09-29 08:00 | U45 |
| **CPM-026** | T3 | latent | driving_path_between's source_slack_days is int(driving slack) for a DRIVING source (−8, +1) against its contract '0 while it drives' | U44 |
| **DOC-017** | T3 | in the committed tree | Four records say 'the engine does not compute drag'; engine/drag.py has computed and served it since ADR-0155 (#292) | U53 |
| **CPM-025** | T4 | latent | /driving-path says 'Load a schedule' and names no refused file when every loaded schedule is refused (six sibling pages name it) | U43 |
| **UI-001** | T4 | in the committed tree | 11 of 140 page-states scroll sideways at 1440 px: /settings (4 themes), /compare (4), /trend (2), /mission (1) | U54 |

**Verification.** Each of the 27 was reproduced by an independent fresh-context verifier given a claim-only packet
(P1–P7) and assembled by a separate agent; the four that grew from the lead's own observations carry a second
claim-only verifier, P8 (CPM-010, CPM-016, CPM-018, CPM-026). UI-001 was reproduced by its session-6 assembler (fresh
context; 140 page-states = 35 served HTML routes × 4 themes at 1440 × 900, TP4 v1..v5 loaded), on top of session 1's
finder and session 2's refuter R08. **The lead re-ran the teeth on all 28** (27 in `$S/lead-rerun/teeth/SUMMARY.txt`,
UI-001's in `$S/audit/LEAD-VALIDATION.md`): (i) the reproducer XFAILs on the pristine tree (Python 3.11.15); (ii) its
fix sketch, applied to a FRESH copy of `src/`, strict-XPASSes (DOC-017's documentation fix re-run by the lead in a real
tests + docs copy: `[XPASS(strict)]`); (iii) with its marker removed it FAILS by AssertionError; and it XFAILs on
Python 3.13.12 — except UI-001, which cannot run under 3.13 here (no playwright under 3.13; CI's browser job is
3.11-only). No finding rests on a randomized probe (the finders' seeded batteries are named in the coverage census,
§3b). The durable form of every red is the committed reproducer (§3.1's second table); the working records are
session scratch (they vanish with the container).

**Drag, measured against every committed SSI Drag column (CPM-016 / 017 / 019 / 021, and CPM-018's day).** The Path
Analysis "Drag (d)" figure is not what `engine/drag.py:3-4` itself defines — the target-finish pull-in of removing an
activity's remaining work. Over the **263 SSI Drag rows** of the 8 committed schedule / focus pairs (13 SSI exports
carry a unit-bearing Drag column), the served figure equals SSI's on **163**, while the removal definition computed on
the engine's own `compute_cpm` equals SSI's on **259**; the 4 left are DISPUTED (SSI disagrees with both — Hard_File /
Hard_File_updated UID 141, Hard_File_updated3 UID 385, the 24-hour save's UID 389) and are not counted against the
engine. The 100 served misses split: 89 to CPM-016 (drag capped by any overlapping traced activity's driving slack —
Large_Test_File focus 152: UID 6513 36.0 d for SSI's 0.5 d), 7 to CPM-017 (an elapsed or 24-hour-calendar duration
counted in its own unit — Hard_File UID 146 6.0 d for SSI's 2 d), 4 DISPUTED. CPM-019 (the Dependency Range filter
runs before the cap: 10 of 76 rows inflated at SSI's own "≤ 0 d" on Large_Test_File focus 152; 124 of 1,013 displayed
drag rows on 13 of 44 files, one focus per file) and CPM-021 (the target's own descendants served a drag under
Successors / Both: Project5 target 67, UID 82 25.0 d for 0; 2,095 of 3,816 targets exposed on 44 of 44 files) are the
same surface's two other rules; CPM-018 divides every Path Analysis day figure by a fixed 480 (the committed TP2 4x10
file: Drag 25.0 for 20 file-days). All since 140aed3a (#292, v1.0.4, 2026-07-08, ADR-0155), where drag was born.
Until fixed, read drag from SSI's own Directional Path export (the disclosure line above).

**What was not done — WP-CPM is still NOT saturated.** Every one of session 6's six probe families produced
candidates again (F-PCF 6 · F-DRAG 8 · F-SSI 7 · F-EDGE2 3 · F-META2 3 · F-LEADS 4), as all four of session 5's did, so
the charter's saturation rule (two consecutive families with no new CANDIDATE) is still unmet and a third round of
probe families is owed. Not probed or not run: R8 duality on a reflection-symmetric non-continuous week (designed, not
run — budget); the wall-path variants of CPM-030 and CPM-031 (read from the code only); the lagged-SF role spelling into
a 24-hour task; the twin sites of CPM-034 (`cpm.py:2954`, `:3168`) and of CPM-032 (`path_evolution._predecessors`),
identified but not separately reddened; drag for any target but one focus per file; SSI's Successors-mode output (no
Successors export is tracked), its near-path semantics and the parallel-path decomposition; /driving-path family B; a
hand-built LD-3 case on a progressed file (no oracle); MS Project's own stored float for CPM-033's and CPM-034's float
shapes and CPM-028's case B (no committed save carries them); an out-of-sequence started revert on the served pages
(CPM-010's assembler found that branch bad at engine level from 85f0c6ce; the reproducer does not assert it); UI-001's first
bad commit (not bisected) and its Python 3.13 run. The F-SSI finder's four ARTIFACT-GATED items and F-LEADS-005 become
**ASK-15** (§5). WP-UI's UI-001 reproducer, owed since session 2, is now committed.

**Probe families that found nothing (the negatives).** F-PCF: constructed ground truth — revert(apply(X)) == X for
**214 / 214** unstarted duration cuts, **92 / 92** predecessor-link deletions and **29 / 29** hard-constraint drops on
the corpus (the started cuts: 4 of 5 wrong → CPM-010); honest progress never reported as reverted; LD-5 (half-to-even
day rounding) REFUTED as a candidate — ADR-0515 decisions 1-2 make it the tool-wide rule. F-DRAG: LD-3 (pure-CPM
concurrency windows) changes the drag on 0 of 263 rows; `float_analysis`'s day divisor HELD by ADR-0516 decision 3;
`month_axis` 25 / 25 checks pass; 0 stored finishes at 00:00. F-SSI: SUCCESSORS / PREDECESSORS slack semantics against
the CPM forward pass on seeded random DAGs — 722 + 985 checks, 0 failures (a mutant gives 319 by name); logic cycles 0 ×
500 over 12 driving URLs; `driving_path_between`'s corridor 1,224 checks, 0 violations; the six SSI goldens re-derived
from the tracked `.xlsx`. F-EDGE2: 16 hand-built edge cells agree with the hand arithmetic and each cell's stated oracle (SF lags, negative SS /
FF lags, long lags, an early deadline — and all 25 corpus deadline rows against MS Project's stored LateFinish /
TotalSlack — an inactive task between two active ones, out-of-sequence progress, Resume > Stop, a loud cycle, multiple
starts / ends, zero-duration flags, an MSO under HonorConstraints=1); a 68-route sweep per cell, 0 × 5xx. F-META2: R7
(predecessor / successor symmetry) 0 of 3,932 pairs; R12 (calendar-UID renumbering) 0 of 88 variants; the clean
corpus battery (88 runs, 44,210 activity-runs) 0 on REF, R6 undated, R8, R9, R10, R11 and R13; 4 hand-built families
× 1,500 seeds 0 on every relation, with four engine mutants turning each red by name. F-LEADS: ADR-0348's end-of-day
premise holds for link-driven and FNET / MFO-bound milestones (the filed class is the SNET / MSO one, CPM-027); the
session-5 mechanism for the −960 second day ("a skipped Thanksgiving") REFUTED — the real mechanism is IMP-010.

## Session 8 (2026-09-30): WP-CPM round 4 — the lane closes on the evidence

**Base `78e20308`** (#728, ADR-0541; v1.0.297; 827 commits; `engine/`, `importers/` and `model/` byte-identical to
sessions 5–7's bases, `src/` changed elsewhere by ADR-0539 / 0540 / 0541). AUDIT + PLAN ONLY; one draft pull request on
`claude/awesome-clarke-g4uy4s`; ADR-0542. The §0 check agreed with the tree on every point (main's CI #2029 read to
conclusion by its six jobs, all green); the 102 reproducers read session 7's line on both Pythons before anything (1
passed · 101 xfailed; 1 · 2 skipped · 99 on the 3.13 venv — no XPASS, so the three feature PRs fixed no retained class);
the 44-file corpus was rebuilt to 22,105 activities by two methods and the committed tree censused beside it (43 MSPDI —
40 at 480, TP2 ×2 at 600, one without the field; 1 XER; 3 Save-format JSON); the full suite ran on a clean worktree of
the base (6,620 passed, 9 skipped — all environment-gated or by design — 101 xfailed, exit 0 in 1 h 30 min).

**The round.** Three NEW probe families and one lead-settling family, planned and attacked on the pristine tree before
any finder ran (14 assumptions; R7 fell — a "task states" family was a re-pass of session 6's F-EDGE2 cells; R10 fell and
was replaced — Microsoft's documentation is egress-blocked over HTTPS and the Learn connector is the channel; R13 held
after an instrument fix — a "starts with ERMHDR" sniff missed the one committed XER): F-MODE (the 36 project-header
options and the task-level modes; the importer reads 8 elements and none of the scheduling options; every option at
its default on 44 / 44 corpus files) · F-ROLE (the wall-role spelling call-site census: 22 `_offset_to_wall` sites, 17
covered, 2 instances of CPM-034, 1 unreachable, 1 inert) · F-24X7 (a 7 × 24 project calendar and a shift ending at 24:00:
the engine exact on 74 hand rows, 113 served surfaces per file identical to the control) · F-LEADS2 (session 7's four
leads: one new class, three instances, one refuted). **6 candidates → 1 DUPLICATE (an instance of CPM-040) → 5 claims →
5 REPRODUCED** by fresh-context claim-only verifiers (a second verifier for the four grown from the lead's observation),
0 refuted; 6 instance extensions reproduced by a second party; the lead re-ran all 8 recorded reds (8 exit 1 on both
Pythons), one assembler per class produced the reproducer, teeth, fix sketch, blast radius and exposure window, and the
lead's own teeth on fresh trees are on record (below).

**Yield: 5 new classes — T1 × 2 · T2 × 2 · T4 × 1; retained 102 → 107** (106 open + DOC-014 fixed upstream). The T1s:
a file that declares "Split in-progress tasks" OFF has its out-of-sequence started work split and restarted anyway, and
its served project finish reads a working day past the file's own (CPM-048, option-gated, latent); a STARTED manually
scheduled task is re-spanned by logic and by the R-72 restart, against MS Project's definition of the mode and the
tool's own ADR-0034 contract (CPM-049, latent). The T2s: "Calculate multiple critical paths" unread — an independent
network's end gets the project finish as its late finish, 6 days of float and no critical flag on `/path` and the
DCMA-12 target set while `/analysis` prints "4 Critical" from the stored flag beside it (CPM-050); the file's critical
slack limit unread — `/path` and DCMA-12 hold 2 critical for the file's 4 with no page naming the limit (CPM-051). T4:
`/mission` shows the older version's briefing under a source chip naming the newer, refused file (WEB-005). **WP-CPM
closes on the evidence** under the rule set before the wave (two consecutive new families — F-ROLE and F-24X7 — with no
new class once the class-boundary rule is applied); the stricter reading is recorded beside it. Repairs: **U69–U71** (3
units; seven earlier units widen). Asks: **ASK-19** (MS Project runs of the four option shapes). The state documents,
ADR-0542 and this section were written by the lead; the register's §3.1 count line and the yield table gain a session-8
row; nothing else in this report was edited.

**Outside the campaign.** The operator asked mid-session for a more descriptive README with a how-to-use guide; it is
built as its own commit on the campaign branch, flagged in the pull request body (README.md is outside the charter's
allowlist; the operator outranks the charter; the conflict is recorded in the ledger).

## Session 7 (2026-09-29): WP-CPM round 3

**Base `0b45eb28`** (#723, session 6's documents; v1.0.294; 822 commits; `src/` byte-identical to sessions 5–6's
bases). AUDIT + PLAN ONLY; one draft pull request on `claude/modest-cori-iit4zh`; ADR-0538. The §0 check agreed with
the tree on every point; the 84 reproducers read session 6's line on both Pythons before anything (1 passed · 83
xfailed; 1 · 1 skipped · 82 on the 3.13 venv); the 44-file corpus was rebuilt to 22,105 activities by two methods and
the committed tree censused beside it (43 MSPDI documents — 40 at 480 minutes a day, TP2 ×2 at 600, one without the
field; 1 XER; 2 JSON schedules).

**The round.** Five NEW probe families (none a repeat of rounds 1–2's ten), planned and attacked on the pristine tree
before any finder ran (13 assumptions; R7 fell — a converter-default hunt was the wrong instrument, the day classes are
rendered-surface defects; R13 left UNVERIFIED on purpose so the finder stayed independent): F-FAMB (ADR-0251's family
B, the parallel-path decomposition, the two session-6 route leads) · F-DAY (the working day on every served surface:
281 URLs × four day lengths, token-diffed against the 480 control) · F-CALG (a 14-property seeded battery over the
calendar arithmetic) · F-TWIN (session 6's unrun designs: R8 duality, the wall-path variants and twin sites) · F-RT
(the Save `.json` round trip on 76 files). **19 candidates → 1 DUPLICATE (an instance of CPM-006) → 18 claims → 18
REPRODUCED** by fresh-context claim-only verifiers (a second verifier for the three grown from lead observations), 0
refuted; the one "HELD — premises contested" verdict (F-DAY-003) became a PREMISE finding after the lead's deep dive.
The lead re-ran all 19 recorded reds (19 exit 1), one assembler per class produced the reproducer, teeth, fix sketch,
blast radius and exposure window, and the lead's own teeth on fresh trees are on record for all 18 (Python 3.11.15 and
3.13.12; UI-002 on 3.11 + Chromium).

**Yield: 18 new classes — T1 × 8 · T2 × 6 · T3 × 1 · T4 × 3; retained 84 → 102** (101 open + DOC-014 fixed
upstream). The T1s: an elapsed activity's "Remaining duration" served at 3× on the committed Hard_File goldens against
two Fuse exports (CPM-042); the family-B counterfactual pages drawing the STORED critical path under the re-solve
banner and "Ignore constraints" alone a no-op on any fully-dated file (CPM-036 / 038, option-gated, in the corpus);
four latent wall-path classes — the fast day-walkers' week jump from a non-working weekday (CPM-043) and three
link-bound role spellings (CPM-044 / 046 / 047), which the F-TWIN R8 duality battery shows are the whole residual on its
population once CPM-034's sketch is added (97 → 0, 15 → 0 violations); and the tool's own JSON format accepting a
self-contradictory calendar silently (IMP-011). The T2s: the stability band un-optioned (CPM-037); "Separate parallel
paths" splitting a serial chain (CPM-039); the tiers / path exports ignoring the session filter (CPM-040); every day
figure on the derived, never the declared, day — a premise finding on ADR-0516 D3 / ADR-0355 (CPM-041); summary logic
unseen by the evolution reasons and the focus path (CPM-045); the Task Information dialog's custom durations at a
hard-coded 8 h (UI-002). T3: the exhibits' provenance footer flooring the float threshold (EXP-001). T4: an inactive
trace target 500s (CPM-035); `/evm` hides a refused version (WEB-003); Save `.json` 500s on a non-Latin-1 file name
(WEB-004). Two families are saturation evidence for their questions — the round trip is lossless on every committed
schedule, and the calendar algebra passes its battery outside three reduced hand cases — but every family produced a
candidate, so **WP-CPM is still not closed** (charter §8).

**Incident.** Ten of the eighteen assemblers died on a provider weekly limit; the harness resumed the session on a
different model; the operator directed "Try again" and the workflow was resumed (the eight finished assemblies
replayed from cache, the ten re-ran). Charter §7.4 / §12 would have stopped spawning; the operator outranks the
charter (§2), and the conflict is recorded in the ledger. Repairs: **U55–U68** (14 units). Asks: **ASK-16 / 17 / 18**
(SSI's parallel-path output; MS Project's displayed day on a declared / derived mismatch; MS Project runs of the four
wall-path shapes). The state documents, ADR-0538 and this section were written by the lead; the register's §3.1 count
line and the yield table gain a session-7 row; nothing else in this report was edited.

## 0. How to read this

**Status vocabulary (charter §5):** **CONFIRMED-DEFERRED** — this campaign's terminal state for a real defect:
reproduced by two parties other than the finder, validated by the lead, a committed-style reproducer with its
three-part teeth proof, and a priced fix · **HELD-BY** an ADR — measured and deliberately left by a decision in
force (new evidence is stated) · **REFUTED** — the refuting probe is cited · **NOT-A-FINDING** — the hypothesis as
posed is documented design · **DUPLICATE-OF** a row · **UNVERIFIED** — a verification is missing, so it is
re-queued, never counted · **UNPROBED** — a lead carried to the plan with no check yet run.

**Session-2 vocabulary (the falsification pass, §2):** each finding carries a refuter verdict — **NOT-REFUTED**
(all eight attacks run, none broke it) · **NARROWED** (a stated part is false; the part that survives is restated) ·
**REFUTED** (an executed observation contradicts the claim; none was) — and a state at `f1b691f3`: **STILL-PRESENT**
· **FIXED-UPSTREAM** (the closing commit is cited; the class is retained in the register, out of the plan) ·
**CHANGED** (none was). **WITHDRAWN** marks a class removed from the count because the pass showed it to be a
documented deliberate decision (charter §4: not an error). Inherited register rows closed by `main` between the two
bases are **CLOSED UPSTREAM**.

**Testimony-risk tiers — quoted verbatim from `docs/STATE/AUDIT-2026-08-27-REPORT.md` §0:**

| tier | what a wrong item costs on the stand |
| --- | --- |
| **T1** | a FIGURE the analyst would cite is, or could be, WRONG — the engine, a metric basis, a CPM rule, a parity leg |
| **T2** | the figure is right but could be MISREAD — mislabelled, misattributed, a wrong unit, an unstated basis, a defaulted value that looks measured |
| **T3** | the RECORD — Law 1's transaction log, what the tool discloses about itself, the documents that describe it |
| **T4** | CONTROLS and RENDERING that could hide evidence or mislead a reader — a dead control, a race, an overflow, a stale header |
| **T5** | PROCESS — CI, instruments, tests that could not fail, figures of unknown provenance |
| **T6** | ORGANIZATIONAL — decisions that are not engineering's to make |

A Law-1 bypass additionally carries the flag **LAW-1** and is disclosed like a T1 (charter §5). Ids are
`A0923-<LANE>-<NNN>`; the tables below drop the `A0923-` prefix. Units `U01`–`U21` are the repair units of the
plan (session 5 adds `U22`–`U31`; session 6 adds `U32`–`U54`). Refuter packets are `R01`–`R11`, one verdict JSON per finding; those JSONs are
the session-2 working record held with the lead's session material and are not part of this package — everything
this report cites from them is restated here.

**Basis.** Every retained finding is **ENGINE≠ORACLE**: it is settled in this environment against an oracle
independent of the code under test — a hand-computed expectation, MPXJ, the file's own stored values, a public
specification, a committed Fuse or SSI export, or the tree itself — and each refuter was required to reproduce it
by a DIFFERENT method from the reproducer's before it could stand. None is ARTIFACT-GATED (session 5: still none
of the retained classes; its three ARTIFACT-GATED records are not counted, §3.2; session 6: still none — its
ARTIFACT-GATED record F-LEADS-005 and the F-SSI finder's four ARTIFACT-GATED items are not counted, §3.2 and §6). Two are **data-gated** (IMP-002,
IMP-003): the defect is proven on inline inputs; for IMP-002 one committed synthetic fixture now has the shape but
no shipped number moves (§2), for IMP-003 no committed file exercises it. (Session 5's refuter step is its
fresh-context verifier plus the lead's re-run — see "Session 5" above; session 6's is the same, with a second
claim-only verifier (P8) for the four classes that grew from the lead's own observations — see "Session 6" above.)

**Reproducers.** Each open finding's test asserts the CORRECT behaviour and carries `@pytest.mark.xfail(strict=True,
raises=<the exception observed red-first>, reason="A0923-…")` — `AssertionError` for 43 findings (session 5: 53, with
its ten; session 6: 81, with its 28), `ValueError` for IMP-005 and WEB-002 — so the suite stays green today and the fixing pull request is forced
to remove the marker (a strict XPASS fails the run). DOC-014's test carries no marker: its defect was fixed upstream,
so it is kept as a passing pin that re-derives the kickoff's ADR and version line from the tree on every run
(negative control: it fails by name on the `8c71c639` tree). TST-003's test was removed with its class. Inputs are
built inline or taken from committed fixtures; the modules import only the package, the standard library, `pytest`
and `httpx`; none launches a browser (session 6: UI-001's does — `tests/audit/test_audit_20260923_ui.py` imports
playwright through `pytest.importorskip`, serves the app over loopback and measures it in Chromium, gated exactly like
`tests/web/test_no_horizontal_overflow.py`; it is in CI's browser census).

## 1. Verdict

Session 1's paced waves — scouts and a documentation finder, three lane finders, twelve fresh-context verifier
packets, then two assemblers and a bisector, at most three sub-agents in flight, every result written to disk before
it was reported — confirmed 47 defect classes at `8c71c639`. Session 2 assumed every one of them false and tried to
break it (§2): **0 were refuted outright, 44 were not refuted, 3 were narrowed, 1 was found fixed upstream, and 1 was
withdrawn as a class.** After the pass **46 classes are retained** — 45 open and CONFIRMED-DEFERRED, all 45 STILL
PRESENT at `f1b691f3` and still XFAIL at `6bc3138b`, plus DOC-014, valid at the base and FIXED UPSTREAM by #715 — six
at T1 (three in the AI figure gates, the margin dashboard, and two data-gated importer calendar defects), six at T2,
nineteen at T3 (two carrying the LAW-1 flag; one of the nineteen is the fixed-upstream DOC-014), three at T4 and
twelve at T5. The heaviest findings are not in the CPM engine, the most-audited lane (session 5: WP-CPM has since
retained seven T1 classes in the CPM lane — see below), but in the layers that carry engine figures to the analyst:
the AI figure gates admit unsourced numbers in forms their tokenizer cannot see, the margin dashboard mixes two
measurement bases without saying so, and the Law-1 locality check trusts a host name the operating system resolves —
and each of those three survived a dedicated attempt to refute it by a different method. Three further hypotheses
stay HELD by decisions in force, each with new evidence for the operator; two are refuted as posed; session 1's one
local test failure was a DUPLICATE of R-32, which `main` has since CLOSED (ADR-0530) — the fix verified locally in
session 2; one candidate (UI-001) is now observed by two parties and waits for a committed reproducer (session 6: it has one,
and is CONFIRMED-DEFERRED — §3.1); thirteen leads
plus two new refuter leads are carried to the plan unprobed (lead 13 has since been resolved upstream by #718).
Nothing was fixed by this campaign. Every open class has a reproducer that flips only when fixed.

**After session 5 (2026-09-26, base `19173728`).** WP-CPM (see "Session 5" above) raised 13 CANDIDATEs and
retained **10 new classes as CONFIRMED-DEFERRED** — 3 were ARTIFACT-GATED, 0 were refuted — so the register now
holds **56 retained classes: 55 open and CONFIRMED-DEFERRED plus the FIXED-UPSTREAM DOC-014**. By tier: **T1 14** (6 →
14), **T2 8** (6 → 8), T3 19, T4 3, T5 12. By lane: AI 5 · CUI 4 · WEB 2 · **IMP 7** (5 → 7) · MET 2 · DOC 16 · TST
12 · **CPM 8** (new). Seven of the eight new T1 classes are in the CPM lane: CPM-001 at the boundary where an engine
instant becomes a displayed date, CPM-002 at the importer's booking read, and CPM-003 / 005 / 006 / 007 / 008 in the
CPM engine and its calendar model; the eighth, IMP-006, is an importer defect. Only CPM-001, CPM-002, CPM-003 and
CPM-004 have instances in the committed corpus; the other six are latent (no committed file exercises them). The
session-1 and session-2 statements above are dated and stand as written; nothing in session 5 moved one of them.

**Counts by tier and lane (the 56 retained classes after session 5; the one FIXED-UPSTREAM class, DOC-014, is a T3
DOC row — the open count is 55):**

| tier | AI | CPM | CUI | IMP | MET | WEB | DOC | TST | total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| T1 | 3 | 7 | 0 | 3 | 1 | 0 | 0 | 0 | 14 |
| T2 | 2 | 1 | 0 | 3 | 1 | 0 | 1 | 0 | 8 |
| T3 | 0 | 0 | 4 | 0 | 0 | 0 | 15 | 0 | 19 |
| T4 | 0 | 0 | 0 | 1 | 0 | 2 | 0 | 0 | 3 |
| T5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 12 | 12 |
| T6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **total** | **5** | **8** | **4** | **7** | **2** | **2** | **16** | **12** | **56** |
| of which OPEN | 5 | 8 | 4 | 7 | 2 | 2 | 15 | 12 | 55 |

Before session 5 the table read 46 (45 open): T1 6 · T2 6, IMP 5 and no CPM column. LAW-1 flags: 2 (CUI-001;
CUI-002, transport only); session 5 added none. Session 1 counted 47 (T5 13, TST 13); TST-003 is withdrawn (§2), so
T5 and TST read 12. Lanes with no retained class: **UI** (one candidate, UI-001, observed by two parties, not yet
counted — session 6: counted, UI-001), and **FOR, SEC, EXP, PKG, PERF** (not probed in any session; see §6 and §7). Until session 5 the CPM lane
had none (three hypotheses probed in session 1: two HELD — EVM2 UID 25's, F2-H1, carries the record defect TST-011 —
and one REFUTED).

**Rows that are not retained defects:** WITHDRAWN 1 · HELD 3 · REFUTED / NOT-A-FINDING 2 · DUPLICATE 1 (its row
now CLOSED UPSTREAM) · CANDIDATE 1 · **ARTIFACT-GATED 3 (session 5)** · UNPROBED leads 13 + 2 (§3.2, §3.3; lead 13
resolved upstream at `6bc3138b`) · **UNVERIFIED leads 5 (session 5; §3.3, leads 16–20)**.

**After session 6 (2026-09-28, base `13b13f38`).** WP-CPM continued (see "Session 6" above) raised 31 CANDIDATEs (28
claims after three lead merges) and retained **27 new classes as CONFIRMED-DEFERRED**, 1 claim was REFUTED as an error
and is HELD (F-EDGE2-002, HELD-BY ADR-0322 §2), 0 were NON-REPRODUCED; and **UI-001**, the session-1 candidate, was
promoted with its committed Chromium-gated reproducer (ASK-11's default) — **28 new classes**, so the register now
holds **84 retained classes: 83 open and CONFIRMED-DEFERRED plus the FIXED-UPSTREAM DOC-014**. By tier: **T1 30**
(14 → 30), **T2 16** (8 → 16), **T3 21** (19 → 21), **T4 5** (3 → 5), T5 12. By lane: AI 5 · CUI 4 · WEB 2 · **IMP 8**
(7 → 8) · MET 2 · **DOC 17** (16 → 17) · TST 12 · **CPM 33** (8 → 33) · **UI 1** (new). Fifteen of the sixteen new T1
classes are in the CPM lane — Path Analysis drag and its day (CPM-016 / 017 / 018 / 019 / 021), the what-if
counterfactual (CPM-010), the SSI-parity options (CPM-022), the flagless critical flag (CPM-020), and the CPM engine's
wall path, summary and constraint handling (CPM-028 / 029 / 030 / 031 / 032 / 033 / 034); the sixteenth, IMP-010, is an
importer calendar defect. Of the 28, fifteen have an instance in the committed tree or corpus (CPM-011, 012, 016, 017,
018, 019, 021, 022, 023, 024, 027, 029, IMP-010, DOC-017, UI-001), CPM-034's late walls are in the corpus while its
float leg is latent, CPM-010 is latent on the served pages (its committed witness is engine-level, in reverse
chronology), and eleven are latent (CPM-013, 014, 015, 020, 025, 026, 028, 030, 031, 032, 033). The session-1, session-2
and session-5 statements above are dated and stand as written; session 6 moved none of them except UI-001's CANDIDATE
row, now a class.

**Counts by tier and lane (the 84 retained classes after session 6; the one FIXED-UPSTREAM class, DOC-014, is a T3
DOC row — the open count is 83):**

| tier | AI | CPM | CUI | IMP | MET | WEB | DOC | TST | UI | total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| T1 | 3 | 22 | 0 | 4 | 1 | 0 | 0 | 0 | 0 | 30 |
| T2 | 2 | 9 | 0 | 3 | 1 | 0 | 1 | 0 | 0 | 16 |
| T3 | 0 | 1 | 4 | 0 | 0 | 0 | 16 | 0 | 0 | 21 |
| T4 | 0 | 1 | 0 | 1 | 0 | 2 | 0 | 0 | 1 | 5 |
| T5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 12 | 0 | 12 |
| T6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **total** | **5** | **33** | **4** | **8** | **2** | **2** | **17** | **12** | **1** | **84** |
| of which OPEN | 5 | 33 | 4 | 8 | 2 | 2 | 16 | 12 | 1 | 83 |

The session-5 table above is left as it was measured (56). LAW-1 flags: still 2 — session 6 added none. Lanes with no
retained class after session 6: **FOR, SEC, EXP, PKG, PERF** (not probed in any session; see §6 and §7).

**Rows that are not retained defects, after session 6:** WITHDRAWN 1 · HELD 3 + **1 (session 6: F-EDGE2-002)** ·
REFUTED / NOT-A-FINDING 2 · DUPLICATE 1 (its row now CLOSED UPSTREAM) · CANDIDATE **0** (UI-001 is now a class) ·
ARTIFACT-GATED 3 (session 5) + **1 record not sent (session 6: F-LEADS-005)** + the F-SSI finder's four ARTIFACT-GATED
items (all five in ASK-15) · UNPROBED leads 13 + 2 (§3.2, §3.3; lead 13 resolved upstream at `6bc3138b`) · UNVERIFIED leads 5
(session 5; §3.3, leads 16–20 — four settled in session 6, one still ARTIFACT-GATED) + **7 (session 6; §3.3, leads
21–27)**.

## 2. The falsification pass (session 2, 2026-09-25)

**The directive.** "rerun the audit and assume all your findings were are false and prove that they are in fact
valid and if valid keep them and if you find they are not omit them and then give me the reports again." Still
READ-ONLY: nothing committed; the checkout under audit untouched at `8c71c639` with a clean `git status` throughout;
every probe in scratch clones or private network namespaces.

**What moved under the package.** `git fetch --prune origin` showed `origin/main` had advanced from `8c71c639` to
`f1b691f3` (#717, v1.0.292, 816 commits) by three commits: a65e1b21 (#715, ADR-0527, v1.0.290), d3d1034d (#716,
ADR-0528, v1.0.291; R-13 CLOSED) and f1b691f3 (#717, ADR-0529 / 0530 / 0531, v1.0.292; R-18, R-39, R-22, R-32 and R-71
CLOSED, R-21 re-priced). ADR numbers 0527–0531 are therefore taken; session 2 renumbered the campaign ADR 0527 → 0532
and changed every package file that said 0527 (session 3 renumbered it again after #718 took 0532 and 0533; it is
now **0535**). The register at `f1b691f3` reads 80 rows: CLOSED 48 · CLOSED-WP8 6 · HELD
18 · ORG 4 · OPEN 3 (R-48, R-51, R-21) · ASK 1 (R-68) — 26 still open, against session 1's 32.

**Method.** Eleven REFUTER packets (R01–R11), each a fresh-context general-purpose agent, each given ONLY the
finding's id, tier, lane, claim (as narrowed in session 1), authority, sha and reproducer path, and told that every
finding in its packet is FALSE and that its job is to prove it so. **Context isolation:** the refuters were barred
from the session-1 reasoning (`audit/wave-0` … `wave4`, except the rules file) and from the ledger, report and
plan; they could read the one reproducer named per finding, as the prosecution's instrument to attack, and had to
build their own probe by a DIFFERENT method (a direct call where the test uses TestClient, the document read by eye
where the test uses a regex, a committed fixture or differently-built input where the test uses a synthetic one).
Two trees: BASE `8c71c639` (the checkout, read-only) and CURRENT MAIN `f1b691f3` (a shared clone; the clone's `src/`
first on `PYTHONPATH`, `schedule_forensics.__file__` printed once to prove it). **Eight mandatory attacks per
finding:** A1 the authority re-read at its path:line — present tense? independent of the code under test? readable
another way? · A2 a search of the ADRs, the 2026-08-27 HELD rows, the kickoff's 'do NOT re-chase' list and every
'Deliberately NOT done' section for a decision that makes the behaviour intended · A3 an independent reproduction by
a different method on BASE · A4 the environment (TZ, Python 3.11 against the 3.13 venv, fastapi 0.141 / starlette 1.0
against the declared floors, the hosts file, the vendored Chromium, Java) · A5 does the evidence measure the stated
thing (served, not source; the whole population, recounted) · A6 an alternative witness · A7 the re-run on `f1b691f3`
(STILL-PRESENT / FIXED-UPSTREAM / CHANGED, with the commit) · A8 the steelman of the maintainer's defence, and whether
it holds. Verdicts REFUTED / NARROWED / NOT-REFUTED, one JSON per finding, written to disk as each was settled;
REFUTED needed an executed observation, not an argument. **The lead's own pass:** all 47 reproducers re-run in a fresh
clone at `8c71c639` (**47 xfailed**, exit 0) and at `f1b691f3` (**1 failed — DOC-014's strict XPASS — and 46
xfailed**); every refuter verdict read by the lead; the module edits below made by the lead. Waves were paced at
most three packets in flight, results to disk first.

**Counts.** 47 in → **0 REFUTED · 44 NOT-REFUTED · 3 NARROWED (IMP-002, DOC-004, TST-003) · 1 FIXED-UPSTREAM
(DOC-014) · 1 WITHDRAWN (TST-003)** → 46 retained (45 open + 1 fixed upstream). Every refuter's confidence was high;
every tier as filed was upheld (R03 reads IMP-001 as T2 or T4, R09 reads the surviving TST-003 sentence as T6); no
LAW-1 flag was added or removed. All 45 open findings are STILL-PRESENT at `f1b691f3` by the refuters' A7 and the
lead's re-run.

**What changed, and why — per changed finding:**

| finding | before the pass | verdict | after the pass | what changed in the package |
| --- | --- | --- | --- | --- |
| **TST-003** (T5, U18) | `CLAUDE.md:366-367` and `.claude/skills/README.md:45` describe a throttled SessionStart QC trigger that `.claude/settings.json` does not register | **NARROWED → WITHDRAWN as a class** (R09) | The non-registration of `.claude/hooks/qc_session_start.sh` is a documented deliberate decision: `.claude/agents/README.md:40-41` ("registering it must be done by a human — the assistant is deliberately barred from editing its own startup/hook config"), ADR-0344:84-86 ("the `qc_session_start.sh` hook is still unregistered and still needs a human"); `git log -S'qc_session_start' -- .claude/settings.json` is empty since the hook landed (ed7af32b, #167); the hook itself works when invoked (prints the due directive, writes its stamp, throttles). `CLAUDE.md:367`'s "on demand or via a throttled SessionStart trigger" lists routes by which the agent CAN run — an availability statement. Under charter §4 ("disagreement with a documented deliberate decision" is not an error) that is not a finding. What survives is ONE sentence, `.claude/skills/README.md:45` ("runs the gate *autonomously* on a throttle"), which describes a run no committed configuration performs | Omitted from the register count; the surviving sentence recorded as a doc-precision note inside U18's scope, not counted, no reproducer; `test_a0923_tst_003_…` REMOVED from the tst module; ASK-04 WITHDRAWN |
| **DOC-014** (T3, was U16) | `docs/STATE/NEXT-SESSION-PROMPT.md:185` says 'Highest ADR 0525. Version 1.0.288.' against its own line 32, and its R-71 note cites `cpm.py:3205` for the read at `cpm.py:3251` | **NOT-REFUTED at `8c71c639`; FIXED-UPSTREAM at `f1b691f3`** (R08) | Valid at the base (`git blame`: line 32 was refreshed by 8c71c639 and line 185 was not; the pointer was measured on e0daccc4 and stale from the commit that wrote it). Closed by a65e1b21 (#715, ADR-0527): the closing line now reads in step with the tree ("Highest ADR 0527. Version 1.0.290." then; "0531 / 1.0.292" at `f1b691f3`) and the stale `cpm.py:3205` paragraph was deleted; no `cpm.py` pointer remains in the file | Kept in the register with status FIXED-UPSTREAM; EXCLUDED from the repair plan and queue (U16 = DOC-001 + DOC-013); its test is now a PASSING PIN with no xfail marker (its docstring says why); negative control measured by the lead: on the `8c71c639` clone the doc + tst modules read `1 failed, 27 xfailed` (the pin fails by name), at `f1b691f3` `1 passed, 27 xfailed`; the DOC-014 marker-removal diff deleted from the package |
| **DOC-004** (T3, U15) | Six present-tense statements call the committed reference intake absent, uncommitted or CUI | **NARROWED 6 → 5** (R05) | `docs/FUSE-VALIDATION.md:17` sits under the dated heading '## Large Test File — direct validation against Acumen's own reports (2026-06-18)' in a past-tense narrative and was true when written — on the verifier's own exclusion rule (the one that dropped `PARITY-REPORT.md:26-27` / `:39`) it is a dated record, not a present-tense claim. The five undated present-tense statements stand: `FUSE-VALIDATION.md:7-9`, `USER-GUIDE.md:290-291`, `DESIGN-SYSTEM.md:5-6` (the very prototype file it calls 'not committed' is tracked at the named path), `TEST-PROJECTS.md:36-37`, `risks.md:10` (R-03); the tree tracks 29 `.mpp`, 91 `.xlsx`, the `.pbix` and four copies of the prototype under `00_REFERENCE_INTAKE/` (recounted from the commit tree; magic bytes checked on disk) | The reproducer's `:17` check removed and its docstring updated to the five; the register row restated |
| **IMP-002** (T1, U07) | … no committed MSPDI declares a single non-24 h block ('0 committed files') | **NARROWED — the claim holds IN FULL; the population qualifier corrected** (R03) | The defect reproduced by a different method (an MSPDI built with ElementTree, written to disk, read through `parse_mspdi(path)`): 540/0/60/480 for windows worth 720/120/480/240, the material-booked task finishing Tue 08:00 against the file's own Tue 11:00; MPXJ 16.2.0 on the same file gives 720/120/480/240 and `getDate(Mon 07:00 + 540 min) = Tue 08:00` — exactly the engine's wrong finish; the MSPDI schema calls a one-block day legal. Population recounted: `tests/fixtures/mspdi/NEGFLOAT_SubDay_Probe.xml` DOES declare a single 08:00-16:00 block and imports with `day_segments=()` (its ruler reads 0 minutes for Mon 09:00-12:00), but it has no resources, assignments or splits and none of its 13 pinned floats or finishes move when the block is declared twice; 0 of 1,473 calendars in the 29 committed `.mpp` (MPXJ census under the JVM lock) and 0 real-intake MSPDI calendars are single non-24 h blocks. So 'no shipped NUMBER is affected' stands and '0 committed files' does not. Session 1's own census instrument read only the first 4,096 bytes of each file for the MSPDI namespace and missed that fixture's long comment header (§4) | The register row and U07's population restated; U07's blast radius gains the fixture's 13 pins; the reproducer unchanged |

**Refuter-confirmed facts carried into the record (findings whose claim did not change):**

- **CUI-001** (R02): no code path resolves the hostname and validates the address before sending (`net_guard.py:226` is a string / literal-IP check; the transport is urllib → http.client → `socket.create_connection` on the unresolved name); the Debian/Ubuntu default hosts file maps `ip6-localhost` to ::1 (Debian Reference §5.1.1; cloud-init `hosts.debian.tmpl:19`), the Windows 10 default hosts file (Microsoft support, 'How to reset the Hosts file') is comments-only, so on the operator's platform the name falls to network resolution by default (Windows execution UNVERIFIED); glibc 2.39 does not special-case `localhost` either.
- **CUI-002** (R02): `_loaded_models` follows 301 / 302 / 303 / 307 / 308; `unload_loaded_models` follows 301 / 302 / 303 as a body-less GET (307 / 308 refused); `launcher.py:100`'s `_LOOPBACK_OPENER` follows too, despite its comment 'no redirect can move it'.
- **AI-002** (R01): 9 of 9 dash code points pass; 'ADR-0108' also seeds a −108 derivation operand.
- **AI-004** (R01): census: 20 of 20 glued facts across 16 fixtures are exactly the two completion averages.
- **AI-005** (R01): 27 of 28 listed terms escape as plurals or hyphenated compounds; translation has no guard at all (the translation half stays a `CLAUDE.md`-versus-code inconsistency — the operator's ruling).
- **WEB-001** (R03): the 1,000-part cap exists at the DECLARED FLOOR (fastapi 0.110.2 → starlette 0.37.2; the limit landed in Starlette 0.25.0, 2023-02-14) and `home.js` sends ONE fetch, no chunking.
- **IMP-001** (R03): corpus census: 9,858,810 of 16,988,019 cells are `r`-less across the 91 committed `.xlsx`; 4,008 first-cell-only rows; 596,068 fully `r`-less rows (the Acumen Fuse writer shape).
- **IMP-003** (R04): Oracle's XER data map maps `TASK.clndr_id` → 'Calendar' and `PROJECT.clndr_id` → 'Default Calendar' ('only used for new activities') (docs.oracle.com, retrieved 2026-09-25).
- **IMP-004** (R04): a UTF-8-declared file carrying cp1252 bytes also loads silently (a sibling).
- **MET-001** (R04): the rendered `/margin` lede 'Measured to Milestone K across 3 dated versions' is affirmatively false on a mixed set; NEW-2 was logged VALID-AND-OPEN on 2026-07-14.
- **MET-002** (R04): `scatter.js` plots the recomputed float, so the panel's own chart and table disagree too.
- **TST-002** (R09): the qc scope misses 8 `.py` (`tools/`, `packaging/`) plus `pyproject.toml`; at f1b691f3 the gap is 726 against 716.
- **TST-004** (R09): `HANDOFF.md:3` and steward `:35-42` already say eight / six.
- **TST-008** (R10): `#2a7` paints rgb(34,170,119) and `#888` rgb(136,136,136) in all four themes.
- **TST-013** (R11): the trigger was EXECUTED in the harness: a Read of a non-CLAUDE.md file under `00_REFERENCE_INTAKE/` injected the 19 KB intake `CLAUDE.md`, one level deeper the 27 KB 'standing contract'; Bash reads injected nothing; the repo has no `claudeMdExcludes` and no Read deny rule.

**New leads surfaced by the refuters (one party each; NOT counted; carried to the plan — WP-INH, WP-UI):** (1) the
served `/ribbon` still prints "Float Ratio™ is omitted pending its exact definition" (`web/ribbon.py:313`) while
Float Ratio™ has been computed since ADR-0103 / ADR-0519 — a T4-shaped stale rendered statement, UNVERIFIED; (2)
`docs/ACUMEN-PARITY-MODE.md:23` "182 → 173" — refuter R07 reads it as stale, the session-1 finder withdrew it as
holding for activity rows: conflicting readings, UNVERIFIED; (3) **A0923-UI-001** is now OBSERVED BY TWO parties in
Chromium — session-1 verifier P09 and refuter R08 (`/settings` scrolls to 1877 px at a 1440-px viewport in the console,
apollo and jarvis themes, 1641 in daylight, from a 1598-px `<select name=qa_mode>` carrying a 264-character option; the route is not
in `test_no_horizontal_overflow`'s ROUTES) — status CANDIDATE: reproduced twice, no committed reproducer yet (ASK-11).

**R-32, session 1's one local red.** `tests/web/test_driving_path_whole_schedule_browser.py` had reproduced 3 of 3
at `8c71c639`; at `f1b691f3`, run by the session-2 lead under the JVM lock with the vendored chromium-1194, it reads
**2 passed, twice** — ADR-0530's fix (the oracle reads both pages settled) verified locally. Recorded as CLOSED
UPSTREAM, verified here.

**Model.** Session 2's lead ran on model B after the operator's `/model` switch, and every refuter and
drafter inherited it — verified by reading the harness's own transcript records: every session-2 message record
(the lead's and thirteen sub-agents', 2026-09-25) carries that model id, every session-1 record model A.
ADR-0240 names "Fable 5 Ultracode" and "Fable 5 Max"; the substitution is recorded, and no verification was
downgraded (no haiku `worker`, no `qc-checker`).

## 3. The register — every row, its verdict, what it carries forward

### 3.1 The 56 retained classes (tier order; session 6: 84; session 7: 102; session 8: 107)

Each row's full evidence — the verbatim authority, the red command and its output, the control, the class census,
both session-1 verifications, every refutation attempt and the teeth proof — is the finding's block in the ledger
(`docs/STATE/AUDIT-2026-09-23.md`); the session-2 attack record is the finding's verdict JSON (its refuter packet is
named in the 'session 2' column; the JSONs sit with the lead's session material, not in this package). The 'at
f1b691f3' column is the refuter's A7 evidence in one line. Session 3 re-ran every reproducer at `6bc3138b`: the
45 open ones XFAIL and DOC-014's pin passes, so every STILL-PRESENT below also holds at `6bc3138b` by its reproducer.
**Session 5's ten rows** (CPM-001 … CPM-008, IMP-006, IMP-007) were found at `19173728` and were not in session 2's
pass: their 'session 2' column names the session-5 verification instead (a fresh-context verifier given a claim-only
packet — two, V1 and V2, for the lead-found CPM-001 — plus the lead's own re-run), and their evidence blocks are in
the ledger (`docs/STATE/AUDIT-2026-09-23.md`). Session 5 re-ran the 45 earlier reproducers at `19173728` first: 1 passed · 45
xfailed, no XPASS, so every STILL-PRESENT below also holds there.

**Session 6's twenty-eight rows** (CPM-010 … CPM-034, IMP-010, DOC-017, UI-001) were found at `13b13f38` and were
not in session 2's pass: their 'session 2' column names the session-6 verification instead (a fresh-context
verifier given a claim-only packet — two, P1–P7 and P8, for the four classes that grew from the lead's own
observations — plus the lead's own teeth re-run; for UI-001, its session-6 assembler and the lead's re-run on top
of sessions 1–2's two parties). Session 6 re-ran the 56 earlier reproducers at `13b13f38` first: 1 passed · 55
xfailed, no XPASS, so every STILL-PRESENT below also holds there. Each session-6 row sits at the end of its tier's
rows; its evidence block is in the ledger.

| id | lane | tier | flag | verdict | session 2 | at `f1b691f3` | claim (the reproducer's scope) | unit |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **AI-001** | AI | T1 | — | CONFIRMED-DEFERRED | NOT-REFUTED (R01) | STILL-PRESENT — `ai/qa.py` and `ai/citations.py` byte-identical to 8c71c639 (the three newer commits touch `ai/txlog.py` only); the word-count probe re-run on the clone's `src` gives the same ACCEPTED-versus-DISCARDED contrast on every pair | An Ask answer that spells an unsourced count as a word ('Thirteen activities are behind baseline.') is accepted by strict mode and carries no annotate footer on both Ask routes, where the digit form is discarded or flagged: `ai/qa.py:804` and `:852` tokenize with the raw `_TOKEN_RE`, not the number-word-aware `citations.figure_tokens`. | U03 |
| **AI-002** | AI | T1 | — | CONFIRMED-DEFERRED | NOT-REFUTED (R01) | STILL-PRESENT — the same two files and `app.py`'s `_ai_translate` unchanged; 9 of 9 dash code points accepted in strict and annotate, `/api/translate` serves U+2212 / U+2013 flips, '-14' accepted from 'DCMA-14' | A sign flip written with U+2212, U+2013 or seven other dash code points passes strict Ask and `/api/translate` where the ASCII '-' flip is discarded, and the engine text 'DCMA-14' seeds '-14' as a citable value (`ai/citations.py:38` reads only an unanchored ASCII '-' as a sign). | U03 |
| **AI-003** | AI | T1 | — | CONFIRMED-DEFERRED | NOT-REFUTED (R01) | STILL-PRESENT — the same two files unchanged; every non-decimal form ACCEPTED in strict and annotate, the briefing serves the superscript-25 appendix, zero-width splits accepted when the fragments are sourced | A figure written as a vulgar fraction, superscript, circled or Roman numeral yields no figure token (1,212 such code points on CPython 3.11), and a zero-width split of '25' tokenizes as its two sourced parts, so unsourced figures pass strict Ask and the narrative and briefing reattach gate. | U03 |
| **IMP-002** | IMP | T1 | data-gated | CONFIRMED-DEFERRED | NARROWED (R03) | STILL-PRESENT — `importers/mspdi.py:601` and `model/calendar.py:96-97` unchanged (`cpm.py`'s +69/−11 is ADR-0531's late-date work); 540/0/60/480 and the Tue 08:00 finish on the clone's `src`; population corrected (see the narrowing) | A single contiguous working block (07:00-15:00) imports with `day_segments=()` (`importers/mspdi.py:601`); the recorded-window ruler then anchors the day at midnight (`model/calendar.py:96-97`), reading 540/0/60/480 working minutes for windows worth 720/120/480/240, and a material-booked task finishes Tue 08:00 instead of Tue 11:00 (hand arithmetic and MPXJ 16.2.0 agree). Population, corrected in session 2: one committed synthetic MSPDI (`tests/fixtures/mspdi/NEGFLOAT_SubDay_Probe.xml`) DOES declare a single 08:00-16:00 block and imports with `day_segments=()` (its ruler reads 0 minutes for a 180-minute in-block window), but it carries no bookings and none of its 13 pinned floats or finishes move; 0 of the 1,473 calendars in the 29 committed `.mpp` and 0 real-intake MSPDI calendars are single non-24 h blocks — 'no shipped NUMBER is affected' stands, '0 committed files' does not. | U07 |
| **IMP-003** | IMP | T1 | data-gated; T2 disclosure | CONFIRMED-DEFERRED | NOT-REFUTED (R04) | STILL-PRESENT — `importers/xer.py` untouched by #715–#717; `Schedule.calendars` (), no import note, the 6-day-crew activity finishes 04-07 against the file's own 04-06 | The XER importer never reads `TASK.clndr_id` (`importers/xer.py:641`: per-task calendars 'stay deferred'), so an activity on a 7-day P6 calendar is scheduled on the 5-day project calendar (Tue 03-10 / Wed 03-11 instead of the file's own Sun 03-08 / Mon 03-09) while `/analysis` states 'Every computed date and float rides 5-Day' (`web/analysis.py:873`). | U08 |
| **MET-001** | MET | T1 | latent in the committed corpus | CONFIRMED-DEFERRED | NOT-REFUTED (R04) | STILL-PRESENT — `engine/margin_dashboard.py` and `web/margin.py` untouched; the refuter's mixed-basis input reads the same erosion rate, zero-margin date, `mixed_basis=()` and a fired corrective-action trigger on the clone's `src` | When the target milestone is absent from some versions, the margin dashboard fits one erosion slope across versions measured to the target and to the project finish, and carries a plan measured on one basis into a version measured on the other (`engine/margin_dashboard.py:310`, `:328`): 39.13 wd/month and a zero-margin date before the as-of date against 1.09 wd/month and 2026-11-09 on one basis, and an 88.75 % 'consumed' that fires the corrective-action trigger; `/margin` discloses nothing. | U06 |
| **CPM-001** | CPM | T1 | in the committed corpus | CONFIRMED-DEFERRED | — (session 5: fresh-context verifiers V1 and V2 + the lead's re-run) | n/a — found at `19173728` (session 5); XFAIL there on Python 3.11.15 and 3.13.12 | Every page that prints the CPM project finish renders `offset_to_datetime(project_finish)` and ignores `CPMResult.project_finish_wall`: Hard_File_updated3 shows 12/11/2026 where MS Project, Acumen Fuse, SSI and the engine's own wall read Sat 2026-12-12 17:00 (24-hour save: 11/18 for 2026-11-19 01:00); 22 product call sites render `project_finish` through the axis and 10 render a task's early start or finish the same way; only DCMA-12 (`engine/metrics/dcma14.py:672-692`) reads the wall. | U22 |
| **CPM-002** | CPM | T1 | in the committed corpus | CONFIRMED-DEFERRED | — (session 5: verifier P1 + the lead's re-run) | n/a — found at `19173728` (session 5); XFAIL there on Python 3.11.15 and 3.13.12 | The importer drops MS Project's unassigned-work placeholder booking (ResourceUID −65535, `importers/mspdi.py:1224`), so the split it records is never applied: LTF UID 7262 finishes 2025-04-03 17:00 / TF 313,680 min for the stored 2025-04-08 17:00 / 311,760. | U23 |
| **CPM-003** | CPM | T1 | narrow (FF only) | CONFIRMED-DEFERRED | — (session 5: verifier P1 + the lead's re-run) | n/a — found at `19173728` (session 5); XFAIL there on Python 3.11.15 and 3.13.12 | An FF need into a successor carrying a task LevelingDelay ignores the delay in the backward pass and the free float (`cpm.py` wall path): LTF UID 5314 reads LF 2028-06-14 11:54 / TF 227,757 / FF 9,361 for the stored 2028-05-30 11:53 / 222,475.3 / 4,080 — falsifies the premise of ADR-0522's documented rejection. | U24 |
| **CPM-005** | CPM | T1 | latent (0 committed instances) | CONFIRMED-DEFERRED | — (session 5: verifier P2 + the lead's re-run) | n/a — found at `19173728` (session 5); XFAIL there on Python 3.11.15 and 3.13.12 | A transitively redundant lag-0 SS/SF link from an un-carried zero-duration predecessor into a wall-path successor moves the successor and the project finish (`_pred_start_wall`, `cpm.py:2469-2474`): +240 working minutes on Hard_File_updated, +960 on the 24-hour save. | U25 |
| **CPM-006** | CPM | T1 | latent; + a T3 sibling | CONFIRMED-DEFERRED | — (session 5: verifier P2 + the lead's re-run) | n/a — found at `19173728` (session 5); XFAIL there on Python 3.11.15 and 3.13.12 | A DayWorking=1 exception on the PROJECT calendar is ignored by the integer fast path and honoured by the wall path: a 2-day task finishes Mon 17:00 (schema + hand arithmetic: Sat 17:00) while the same task with a 1-minute delay finishes Mon 08:01 — a delay moves a finish EARLIER; the stated premise (`calendar.py:117-118`, ADR-0118:55-57, ADR-0028:22-23 'logged count', `calendar.py:3-7`) is false. | U26 |
| **CPM-007** | CPM | T1 | latent | CONFIRMED-DEFERRED | — (session 5: verifier P4 + the lead's re-run) | n/a — found at `19173728` (session 5); XFAIL there on Python 3.11.15 and 3.13.12 | A project StartDate inside the first working block (Mon 09:00 on 08-12/13-17, kept by ADR-0312) makes the offset↔date pair lossy after day 0: `offset_to_datetime(ps, 480)` = Mon 17:00 (hand: Tue 09:00), `datetime_to_offset(ps, Tue 08:30)` = 480 (hand: 450), and an elapsed successor starts before its FS predecessor's finish. | U27 |
| **CPM-008** | CPM | T1 | latent | CONFIRMED-DEFERRED | — (session 5: verifier P4 + the lead's re-run) | n/a — found at `19173728` (session 5); XFAIL there on Python 3.11.15 and 3.13.12 | Logic on a summary is lowered onto leaves found by WBS PREFIX (ADR-0043), but MS Project rolls summaries up over their OUTLINE children (stored summary Start/Finish match the outline leaves 836/836 and the WBS-prefix leaves 419/836 in the LTF family); with LTF-shaped custom WBS the successor loses its predecessor silently; 0 of 5,139 committed summaries carry logic today. | U28 |
| **IMP-006** | IMP | T1 | latent | CONFIRMED-DEFERRED | — (session 5: verifier P3 + the lead's re-run) | n/a — found at `19173728` (session 5); XFAIL there on Python 3.11.15 and 3.13.12 | The MSPDI importer ignores elapsed LagFormats (4/6/8/10/12, …) and reads LinkLag/10 as WORKING minutes, and the Relationship model has no elapsed flag: FS+2ed becomes 6 working days (B finishes 2026-06-24 for Microsoft's 2026-06-16); 0 elapsed LagFormats in the 72 committed MSPDI documents (finder: 34,674 LagFormat elements; verifier: 34,678 links). | U29 |
| **CPM-010** | CPM | T1 | latent on served pages (lead ruling: both verifiers' reading adopted); engine-level witness on a committed pair in reverse chronology | CONFIRMED-DEFERRED | — (session 6: verifiers P1 and P8 + the lead's re-run) | n/a — found at `13b13f38` (session 6); XFAIL there on Python 3.11.15 and 3.13.12 | A counterfactual revert of a STARTED activity restores its duration but not its remaining work, so the what-if reads +0 wd for +2 (LTF2 → LTF UID 5539: 0 for ≥ 623) | U32 |
| **CPM-016** | CPM | T1 | in committed corpus | CONFIRMED-DEFERRED | — (session 6: verifiers P2 and P8 + the lead's re-run) | n/a — found at `13b13f38` (session 6); XFAIL there on Python 3.11.15 and 3.13.12 | Drag is capped by any overlapping traced activity's driving slack, not the removal pull-in: LTF focus 152 UID 6513 36.0 d for SSI's 0.5 d; SS successor 0.0 d for 10 d | U37 |
| **CPM-017** | CPM | T1 | in committed corpus | CONFIRMED-DEFERRED | — (session 6: verifier P2 + the lead's re-run) | n/a — found at `13b13f38` (session 6); XFAIL there on Python 3.11.15 and 3.13.12 | Drag counts an elapsed / 24-hour-calendar duration in its own unit over 480: Hard_File UID 146 6.0 d for SSI's 2 d | U37 |
| **CPM-018** | CPM | T1 | in the committed tree (a 600-minute-day MSPDI); latent on the 44-file corpus | CONFIRMED-DEFERRED | — (session 6: verifiers P2 and P8 + the lead's re-run) | n/a — found at `13b13f38` (session 6); XFAIL there on Python 3.11.15 and 3.13.12 | Path Analysis days use a fixed 480: TP2 4x10 (600-min day) Drag 25.0 for 20 file-days, longest driver 56.25 d for 45, path float −2.5 d for −2 (with an FNLT) | U38 |
| **CPM-019** | CPM | T1 | in committed corpus | CONFIRMED-DEFERRED | — (session 6: verifier P2 + the lead's re-run) | n/a — found at `13b13f38` (session 6); XFAIL there on Python 3.11.15 and 3.13.12 | The Dependency Range filter drops rows before drag is capped, so a shown row's drag changes (LTF focus 152 at '≤ 0 d': 10 of 76 inflated) | U37 |
| **CPM-020** | CPM | T1 | latent | CONFIRMED-DEFERRED | — (session 6: verifier P3 + the lead's re-run) | n/a — found at `13b13f38` (session 6); XFAIL there on Python 3.11.15 and 3.13.12 | A flagless activity with 1–2 working minutes of total float is shown critical on /analysis (float rounded to 0.01 d and multiplied back) | U39 |
| **CPM-021** | CPM | T1 | in committed corpus | CONFIRMED-DEFERRED | — (session 6: verifier P3 + the lead's re-run) | n/a — found at `13b13f38` (session 6); XFAIL there on Python 3.11.15 and 3.13.12 | Under Path Direction Successors / Both the target's own descendants are served a drag (Project5 target 67: UID 82 25.0 d for 0) | U37 |
| **CPM-022** | CPM | T1 | option-gated; in committed corpus | CONFIRMED-DEFERRED | — (session 6: verifier P4 + the lead's re-run) | n/a — found at `13b13f38` (session 6); XFAIL there on Python 3.11.15 and 3.13.12 | Either SSI-parity ignore option re-bases a fully-dated multi-calendar trace: Hard_File 155 moves 13 rows; LTF-Leveled options-ON matches SSI 777/783 (un-flagged 783/783) | U40 |
| **CPM-028** | CPM | T1 | latent | CONFIRMED-DEFERRED | — (session 6: verifier P5 + the lead's re-run) | n/a — found at `13b13f38` (session 6); XFAIL there on Python 3.11.15 and 3.13.12 | A wall-path predecessor reads a milestone's one late instant by link type: its late finish / total float differ by 900 working min | U46 |
| **CPM-029** | CPM | T1 | in committed corpus | CONFIRMED-DEFERRED | — (session 6: verifier P5 + the lead's re-run) | n/a — found at `13b13f38` (session 6); XFAIL there on Python 3.11.15 and 3.13.12 | A crew leveling delay that outlasts its task's legs is absorbed: LTF2 UID 5307 finishes 530 working min early, TF −16,669 for −17,199.1 | U47 |
| **CPM-030** | CPM | T1 | latent | CONFIRMED-DEFERRED | — (session 6: verifier P6 + the lead's re-run) | n/a — found at `13b13f38` (session 6); XFAIL there on Python 3.11.15 and 3.13.12 | A date constraint on a summary task never reaches its subtasks: a summary SNET leaves the finish 06/08/2026 for 06/17/2026 | U48 |
| **CPM-031** | CPM | T1 | latent | CONFIRMED-DEFERRED | — (session 6: verifier P6 + the lead's re-run) | n/a — found at `13b13f38` (session 6); XFAIL there on Python 3.11.15 and 3.13.12 | An MSO / MFO dated before the project start on a task with no predecessor reports negative total float (−5.0 d, CPLI FAIL) for 0 | U49 |
| **CPM-032** | CPM | T1 | latent | CONFIRMED-DEFERRED | — (session 6: verifier P7 + the lead's re-run) | n/a — found at `13b13f38` (session 6); XFAIL there on Python 3.11.15 and 3.13.12 | The driving path and the Target-UID scope read raw links, not the CPM's lowered summary logic: D's driver A omitted, scoped finish 960 for 1920 | U50 |
| **CPM-033** | CPM | T1 | latent | CONFIRMED-DEFERRED | — (session 6: verifier P7 + the lead's re-run) | n/a — found at `13b13f38` (session 6); XFAIL there on Python 3.11.15 and 3.13.12 | A lagged link into a leveled successor from a wall-path predecessor composes lag and delay in reverse: TF / FF −759 and critical where it can slip 194 | U51 |
| **CPM-034** | CPM | T1 | late walls in committed corpus; float latent | CONFIRMED-DEFERRED | — (session 6: verifier P7 + the lead's re-run) | n/a — found at `13b13f38` (session 6); XFAIL there on Python 3.11.15 and 3.13.12 | A late-start need at an internal block boundary renders at the block end (12:00 for 13:00): TF −2 critical for +58; Hard_File 264/274/260 late walls 1 h early | U51 |
| **IMP-010** | IMP | T1 | in committed corpus | CONFIRMED-DEFERRED | — (session 6: verifier P5 + the lead's re-run) | n/a — found at `13b13f38` (session 6); XFAIL there on Python 3.11.15 and 3.13.12 | A counted Thanksgiving recurrence is read from the over-expanded legacy list: 2019-11-28 a holiday on the LTF family, durations 480 min short, UID 6123 driving slack 1 d low | U52 |
| **AI-004** | AI | T2 | — | CONFIRMED-DEFERRED | NOT-REFUTED (R01) | STILL-PRESENT — `ai/qa.py` unchanged; '5.0% late' and '39.2% late' pass strict and annotate unflagged while the spaced control is discarded | The fact sheet glues units to values ('Average Days Late: 5.0days'); `ai/qa.py:760-763` requires a space before the unit word, so a days-only figure re-used as a percentage passes strict and annotate unflagged. | U04 |
| **AI-005** | AI | T2 | — | CONFIRMED-DEFERRED | NOT-REFUTED (R01) | STILL-PRESENT — `citations.py`, `_ai_translate` and `CLAUDE.md:229-233` unchanged; 27 of 28 terms escape as plurals or compounds, translation serves '— fraud.' | `introduces_loaded_terms` matches whole words and `ai/citations.py:137` keeps 'fraud-like' as one word, so plural and hyphenated forms of 27 of the 28 listed accusation terms are served in the polished narrative and briefing; `/api/translate` applies no accusation guard although `CLAUDE.md:229-233` says the translation path does. | U05 |
| **IMP-001** | IMP | T2 | — | CONFIRMED-DEFERRED | NOT-REFUTED (R03) | STILL-PRESENT — `reports/xlsx_read.py` unchanged and the three register routes untouched in `app.py`'s diff; the mixed-`r` workbook reads [last, first], 'Imported 0 risk(s); skipped 2 incomplete row(s)' as a non-error, register emptied, use flag False | `read_xlsx` places every cell without an `r=` reference in column A (`reports/xlsx_read.py:197`), so a legal mixed-reference risk register (Acumen Fuse's first-cell-only shape) replaces the session register with an empty one and switches it off under a non-error 'Imported 0 risk(s)' banner. | U10 |
| **IMP-004** | IMP | T2 | — | CONFIRMED-DEFERRED | NOT-REFUTED (R04) | STILL-PRESENT — `mspdi.py:135` unchanged; the upload's decode line moved to `web/app.py:8252` (was :8166); U+FFFD × 5 in the task name, no import note, 'loaded 1 schedule(s); 0 rejected' | An MSPDI declared and encoded as windows-1252 (or ISO-8859-1) is decoded as UTF-8 with `errors="replace"` (`importers/mspdi.py:135`, `web/app.py:8166`), so task names load with U+FFFD and no import note while the upload reports '1 loaded, 0 rejected'. | U11 |
| **MET-002** | MET | T2 | — | CONFIRMED-DEFERRED | NOT-REFUTED (R04) | STILL-PRESENT — `web/analysis.py` and `static/app.js` untouched; −33 / −31.81, −33 / −31.81, −34 / −32.73 under the one label 'Total float (d)'; 189 of 998 unchanged; `scatter.js` plots the recomputed value, so the panel's own chart and table also disagree | One `/analysis` render of Large_Test_File2 shows UIDs 6444/6445/5855 at −33/−33/−34 working days in 'Top pressure points' (the stored Total Slack, which Acumen reproduces) and −31.81/−31.81/−32.73 in the activity grid the panel calls its data table (recomputed CPM), neither labelled with its basis; 189 of 998 incomplete activities differ at whole-day resolution. | U09 |
| **DOC-011** | DOC | T2 | — | CONFIRMED-DEFERRED | NOT-REFUTED (R07) | STILL-PRESENT — `docs/ACUMEN-PARITY-MODE.md` byte-identical; `dcma14.py`'s diff touches the DCMA-12 target filter only (ADR-0527); parity mode reports DCMA09 count 322 over 170 activities | `docs/ACUMEN-PARITY-MODE.md:61-62` says check 9 reports 'one row per activity … not the ribbon's field tally'; parity mode reports the field tally (322 fields over 170 activities on Large_Test_File2, ADR-0520). | U12 |
| **CPM-004** | CPM | T2 | — | CONFIRMED-DEFERRED | — (session 5: verifier P2 + the lead's re-run) | n/a — found at `19173728` (session 5); XFAIL there on Python 3.11.15 and 3.13.12 | For UNSTARTED multi-leg tasks the late finish snapped on the primary leg (ADR-0474 decision 3, `cpm.py:3078`) disagrees with MS Project's stored LateFinish: Hard_File / Hard_File_updated UID 398, Hard_File_updated3 UIDs 188 and 385; only `late_finish_wall` moves (no reader in `src/` outside `cpm.py`). | U30 |
| **IMP-007** | IMP | T2 | latent | CONFIRMED-DEFERRED | — (session 5: verifier P3 + the lead's re-run) | n/a — found at `19173728` (session 5); XFAIL there on Python 3.11.15 and 3.13.12 | ALAP→ASAP is a documented decision (ADR-0026 D2, pinned by `test_mspdi.py::test_alap_constraint_is_normalized_to_asap`), but its stated premise — `mspdi.py:19-25` 'logged by count — never silently changing a parity-relevant value' — is false: no log record, no import note, and the ALAP task's dates and float change; the engine's documented CPMError refusal (`cpm.py:143-146`) is unreachable from MSPDI / .mpp / XER. | U31 |
| **CPM-011** | CPM | T2 | live on committed pairs | CONFIRMED-DEFERRED | — (session 6: verifier P1 + the lead's re-run) | n/a — found at `13b13f38` (session 6); XFAIL there on Python 3.11.15 and 3.13.12 | /evolution calls a leaver whose own leveling delay / active flag / task calendar changed 'gained float … not altered' (Project5 → FX04 UID 144) | U33 |
| **CPM-012** | CPM | T2 | live on committed pairs | CONFIRMED-DEFERRED | — (session 6: verifier P1 + the lead's re-run) | n/a — found at `13b13f38` (session 6); XFAIL there on Python 3.11.15 and 3.13.12 | With no leaver counterfactual, /evolution says no time was removed by change; the engine's own revert measures +3 / +9 wd (Hard_File pairs) | U34 |
| **CPM-013** | CPM | T2 | latent | CONFIRMED-DEFERRED | — (session 6: verifier P1 + the lead's re-run) | n/a — found at `13b13f38` (session 6); XFAIL there on Python 3.11.15 and 3.13.12 | A nonzero sub-day counterfactual move (+200 working min; the finish date moves a day) reads '(no change)' on /evolution and /integrity | U34 |
| **CPM-014** | CPM | T2 | latent | CONFIRMED-DEFERRED | — (session 6: verifier P1 + the lead's re-run) | n/a — found at `13b13f38` (session 6); XFAIL there on Python 3.11.15 and 3.13.12 | /integrity and the Ask fact name the first network-finish tie in file order, not the activity carrying project_finish_wall | U35 |
| **CPM-015** | CPM | T2 | latent | CONFIRMED-DEFERRED | — (session 6: verifier P3 + the lead's re-run) | n/a — found at `13b13f38` (session 6); XFAIL there on Python 3.11.15 and 3.13.12 | The what-if 'Change reverted' label divides an elapsed activity's wall minutes by 480: 'duration cut 6wd → restored 30wd' for 2 ed → 10 ed | U36 |
| **CPM-023** | CPM | T2 | in committed corpus | CONFIRMED-DEFERRED | — (session 6: verifier P4 + the lead's re-run) | n/a — found at `13b13f38` (session 6); XFAIL there on Python 3.11.15 and 3.13.12 | /driving-path counts and lists negative driving slack as '0 days' (47 where the 0-day band holds 41; SSI shows −8.635 / −12.635 d) | U41 |
| **CPM-024** | CPM | T2 | in committed corpus | CONFIRMED-DEFERRED | — (session 6: verifier P4 + the lead's re-run) | n/a — found at `13b13f38` (session 6); XFAIL there on Python 3.11.15 and 3.13.12 | The driving-slack degradation trend prints 0 / 0 / 0 (and a delta) for a version whose target it could not trace | U42 |
| **CPM-027** | CPM | T2 | in committed corpus | CONFIRMED-DEFERRED | — (session 6: verifier P5 + the lead's re-run) | n/a — found at `13b13f38` (session 6); XFAIL there on Python 3.11.15 and 3.13.12 | A binding SNET / MSO milestone and the finish it carries are spelled at the previous day's end: LTF UID 6077 and the finish 2028-09-28 17:00 for 09-29 08:00 | U45 |
| **CUI-001** | CUI | T3 | LAW-1 | CONFIRMED-DEFERRED | NOT-REFUTED (R02) | STILL-PRESENT — `net_guard.py`, `ai/ollama.py`, `ai/openai_compat.py` and `README.md` unchanged; in the namespace `is_local_http_endpoint('http://ip6-localhost:11434')` is True, `getaddrinfo` answers 192.0.2.10 and both backends DELIVER the Ask prompt there with 0 transaction-log records | An endpoint given by host name ('http://ip6-localhost:11434', or the userinfo form 'http://example.org@127.0.0.1:11434') passes the loopback validator (`net_guard.py:127`, `:246`), and the transport connects wherever the OS resolver points: reproduced delivering a CUI Ask prompt to a non-loopback address under the 'Local-only' banner with no transaction-log record. | U01 |
| **CUI-002** | CUI | T3 | LAW-1 (transport only) | CONFIRMED-DEFERRED | NOT-REFUTED (R02) | STILL-PRESENT — `ai/ollama_process.py` and `launcher.py` unchanged; a 302 moves `/api/ps` to 192.0.2.10, the unload POST is followed as a body-less GET and counted `unloaded=1`, the shutdown declares itself clean after the redirected drain | `ai/ollama_process.py:200` builds the cleanup opener without `_NoRedirect`, so a 3xx from the loopback Ollama moves the cleanup GETs to the redirect target and an off-box follow counts as a successful unload; siblings: the launcher's identity-probe opener (`launcher.py:100`) and the startup reconcile's marker endpoint. | U02 |
| **CUI-003** | CUI | T3 | — | CONFIRMED-DEFERRED | NOT-REFUTED (R02) | STILL-PRESENT — the six documents byte-identical; the option label now at `web/settings.py:769` (was :768); an armed CLASSIFIED session's Ask, narrative and translate prompts TLS-delivered off the box with the task name, UID and ISO date in the body | With the approved gateway armed (ADR-0402), a CLASSIFIED session's Ask prompt (task names, UIDs, ISO dates) leaves the machine, yet 12 statements in six documents say no schedule content ever leaves or that CLASSIFIED reaches only a loopback server, and `/settings` labels the option 'CLASSIFIED (CUI — local only)' (`web/settings.py:768`). | U13 |
| **CUI-004** | CUI | T3 | — | CONFIRMED-DEFERRED | NOT-REFUTED (R02) | STILL-PRESENT — `web/launch.py:215` unchanged; 'NOTHING LEAVES THIS MACHINE' served beside the drawer's 'schedule content sent to the AI leaves this machine' in both armed classifications | `/launch` renders the static 'NOTHING LEAVES THIS MACHINE' (`web/launch.py:215`) in all 8 AI states measured, including an armed gateway, against ADR-0396's rule that every absolute locality claim rides the observed banner. | U13 |
| **DOC-001** | DOC | T3 | — | CONFIRMED-DEFERRED | NOT-REFUTED (R05) | STILL-PRESENT and wider — `CLAUDE.md:275` unchanged while `wc -l` reads 9,672 at f1b691f3 (9,586 at 8c71c639; #715 and #717 grew `app.py` again) | `CLAUDE.md:275` says `app.py` is 'down from 17,197 lines to 8,037'; `wc -l` reads 9,586. | U16 |
| **DOC-002** | DOC | T3 | — | CONFIRMED-DEFERRED | NOT-REFUTED (R05) | STILL-PRESENT — `README.md:67-68` and `docs/USER-GUIDE.md:70` unchanged; a direct call of the route accepts 101 of 101 in the JSON and the XML families; `app.py` still documents 'No file count cap' | `README.md:68` and `docs/USER-GUIDE.md:70` say the dropzone takes files 'up to 100 at once'; POST `/upload` loads 101 (the cap was removed deliberately, ADR-0225). | U15 |
| **DOC-003** | DOC | T3 | — | CONFIRMED-DEFERRED | NOT-REFUTED (R05) | STILL-PRESENT — the three documents byte-identical at the cited lines; the rendered nav still puts Metric Workbench and One-Pager Compare on LIBRARY | `README.md:105-107` and `docs/USER-GUIDE.md:25-26` put the Metric Workbench on the Setup rail and `docs/DESIGN-SYSTEM.md:61-65` omits One-Pager Compare from Library; `chrome._SPINE` puts both on LIBRARY. | U15 |
| **DOC-004** | DOC | T3 | — | CONFIRMED-DEFERRED | NARROWED (R05) | STILL-PRESENT — the five documents byte-identical at the cited lines; the commit tree tracks 29 `.mpp`, 91 `.xlsx`, the `.pbix` and the prototype copies (recounted with `git ls-tree`, magic bytes checked on disk) | Five undated present-tense statements — `docs/FUSE-VALIDATION.md:7-9`, `docs/USER-GUIDE.md:290-291`, `docs/DESIGN-SYSTEM.md:5-6`, `docs/TEST-PROJECTS.md:36-37` and `docs/risks.md:10` (R-03) — call the committed reference intake absent, uncommitted or CUI; git tracks 29 `.mpp`, 91 `.xlsx`, the `.pbix` and the Mission Ops prototype under `00_REFERENCE_INTAKE/` (the finder counted nine, the verifier six; session 2 dropped `FUSE-VALIDATION.md:17`, which sits under the dated '(2026-06-18)' heading and was true when written). | U15 |
| **DOC-005** | DOC | T3 | — | CONFIRMED-DEFERRED | NOT-REFUTED (R06) | STILL-PRESENT — the five statements unchanged, now at `PARITY-REPORT.md` L159 / 174 / 176 / 430 / 433 (the file gained ADR-0529's Tolerance-accepted section); the engine on the clone's `src` gives −134.0 and an empty symmetric difference | `docs/PARITY-REPORT.md` §E (line 157, its table and 'What remains') reports the engine at −148 with a 96↔99 SN04 swap as a live residual; on the committed goldens the engine gives −134 and SN04's set equals Fuse's. | U14 |
| **DOC-006** | DOC | T3 | — | CONFIRMED-DEFERRED | NOT-REFUTED (R06) | STILL-PRESENT — the nine table cells at L250-257 unchanged; ADR-0531's oracle change re-scoped the Critical column only; the slack pins and finish floors read exactly as at 8c71c639 (110/110, 103/103, 74/76, 63/68, 17/19, 106/106, 99/99, 922/1024, 760/998) | `docs/PARITY-REPORT.md:246-255`'s stored-dates table no longer states what its named pin, the oracle's own `_census`, measures (for example 110/110 stored slack exact where the table prints 108/110). | U14 |
| **DOC-007** | DOC | T3 | — | CONFIRMED-DEFERRED | NOT-REFUTED (R06) | STILL-PRESENT — `TEST-PROJECTS.md:177`, `:200` and `PARITY-REPORT.md:457` unchanged (210/210/120); the engine gives 300 / 300 / 180 | `docs/TEST-PROJECTS.md` ('pinned truth') and `docs/PARITY-REPORT.md` give TP1 UIDs 11/12/13 the retired single-block driving slack (210/210/120 minutes) as live; the engine gives 300/300/180 (SSI's 0.63/0.63/0.38 d). | U14 |
| **DOC-008** | DOC | T3 | — | CONFIRMED-DEFERRED | NOT-REFUTED (R06) | STILL-PRESENT — `TEST-PROJECTS.md:232-242` and `PARITY-REPORT.md:465` unchanged; the engine: Leads 1, negative float 4 {24, 28, 29, 41}, invalid dates 4 + 1, Resources 11 of 11, BEI 0.58, CPLI 0.93 FAIL | `docs/TEST-PROJECTS.md`'s TP3 table, declared 'engine-measured and pinned', disagrees with `audit_schedule(TP3)` on six rows: Leads 2 (engine 1), Negative Float 3 (4), invalid dates {31,25,26,32} (forecast {14,25,26,32} plus actual {31}), Resources 10 of 10 (11 of 11), BEI 0.62 (0.58), CPLI 0.97 PASS (0.93 FAIL). | U14 |
| **DOC-009** | DOC | T3 | — | CONFIRMED-DEFERRED | NOT-REFUTED (R07) | STILL-PRESENT — `docs/TEST-PROJECTS.md` and the nine `TP*.xml` byte-identical (md5) to 8c71c639 | `docs/TEST-PROJECTS.md`'s prose task counts ('26 working tasks + 3 milestones', …) match no counting convention of the committed TP files (TP1 20+3, TP2 14+2, TP3 19+2, TP4 13+2). | U14 |
| **DOC-010** | DOC | T3 | — | CONFIRMED-DEFERRED | NOT-REFUTED (R07) | STILL-PRESENT — `docs/CONNECT-A-BIGGER-AI-MODEL.md` byte-identical (md5); `AIConfig()` on the clone's `src` reads qwen2.5:7b-instruct and 3600.0 s | `docs/CONNECT-A-BIGGER-AI-MODEL.md` says the default timeout is 900 s, that 900 is 'a bigger number', and that llama3.1:8b is 'the tool's standard brain'; `AIConfig()` defaults to 3600 s and qwen2.5:7b-instruct. | U15 |
| **DOC-012** | DOC | T3 | — | CONFIRMED-DEFERRED | NOT-REFUTED (R07) | STILL-PRESENT — `docs/FUSE-VALIDATION.md` byte-identical; Float Ratio computed (Project2 14.01), the schedule-quality keys present, `/ribbon` registered | `docs/FUSE-VALIDATION.md` calls Float Ratio 'still-uncomputed' and lists shipped ribbon metrics and the Ribbon view as next-PR work. | U14 |
| **DOC-013** | DOC | T3 | — | CONFIRMED-DEFERRED | NOT-REFUTED (R08) | STILL-PRESENT — `docs/risks.md` untouched by #715–#717; §E reads 34/9/9/1 UID-exact and SN06 9, `tools/intake_manifest.py --check` is current at 143 (the 'R-13 CLOSED' in #716's title is the 2026-08-27 register's R-13, not `risks.md`'s) | `docs/risks.md` R-13 says §E is 'not yet reproduced' and R-14 says 99 extension mismatches; the engine reproduces every §E count and the manifest reads 143. | U16 |
| **DOC-014** | DOC | T3 | — | FIXED-UPSTREAM (valid at the base) | NOT-REFUTED (R08) | FIXED-UPSTREAM by a65e1b21 (#715, ADR-0527, v1.0.290): the closing line was rewritten in step with the tree ('Highest ADR 0527. Version 1.0.290.' then) and the R-71 paragraph carrying `cpm.py:3205` deleted; f1b691f3 reads 0531 / 1.0.292 at :124 = the tree and no `cpm.py` pointer remains. Verified by the session-2 lead: the un-marked test passes at f1b691f3 and fails by name on the 8c71c639 tree | At 8c71c639 `docs/STATE/NEXT-SESSION-PROMPT.md:185` said 'Highest ADR 0525. Version 1.0.288.' against its own line 32, and its R-71 note cited `cpm.py:3205` for the read at `cpm.py:3251` — valid at the base, closed upstream by a65e1b21 (#715); the test is now a passing pin that re-derives both facts from the tree on every run. | — (was U16; fixed upstream) |
| **DOC-015** | DOC | T3 | — | CONFIRMED-DEFERRED | NOT-REFUTED (R08) | STILL-PRESENT — `docs/FUSE-VALIDATION.md` byte-identical (:73 'EVM2 2012-10-02'); the clone's engine serves EVM2 finish 2012-10-03 (ADR-0531's late-date work did not move it) | `docs/FUSE-VALIDATION.md:71-74` lists EVM2's finish as an unchanged 2012-10-02; the engine computes 2012-10-03 (stored 2012-10-04). | U14 |
| **DOC-016** | DOC | T3 | — | CONFIRMED-DEFERRED | NOT-REFUTED (R08) | STILL-PRESENT — `DESIGN-SYSTEM.md:373-378` and `hud.css` unchanged; rendered at 1440 px, eight pages read 1440 in all four themes; only `/settings` scrolls (1877 / 1641 daylight), from the 1598-px `qa_mode` select (that is UI-001, not this finding) | `docs/DESIGN-SYSTEM.md:373-378` says every page scrolls sideways at 1440 px and that the fix is priced, not made; `hud.css:57-58` ships it (ADR-0477). | U15 |
| **CPM-026** | CPM | T3 | latent | CONFIRMED-DEFERRED | — (session 6: verifiers P4 and P8 + the lead's re-run) | n/a — found at `13b13f38` (session 6); XFAIL there on Python 3.11.15 and 3.13.12 | driving_path_between's source_slack_days is int(driving slack) for a DRIVING source (−8, +1) against its contract '0 while it drives' | U44 |
| **DOC-017** | DOC | T3 | in the committed tree | CONFIRMED-DEFERRED | — (session 6: verifier P3 + the lead's re-run) | n/a — found at `13b13f38` (session 6); XFAIL there on Python 3.11.15 and 3.13.12 | Four records say 'the engine does not compute drag'; engine/drag.py has computed and served it since ADR-0155 (#292) | U53 |
| **IMP-005** | IMP | T4 | — | CONFIRMED-DEFERRED | NOT-REFUTED (R04) | STILL-PRESENT — `reports/xlsx_read.py:229` unchanged; both One-Pager upload routes answer 500 'Internal Server Error' for '②' and '³' | `xlsx_read._row_number` gates `int()` with `str.isdigit()` (`reports/xlsx_read.py:229`), so a worksheet row numbered '²' or '①' raises a bare ValueError that both One-Pager upload routes answer with HTTP 500 and no message (the class ADR-0423 closed elsewhere). | U17 |
| **WEB-001** | WEB | T4 | — | CONFIRMED-DEFERRED | NOT-REFUTED (R03) | STILL-PRESENT — `home.js` byte-identical; parts=1001 → 400 'Too many files. Maximum number of files is 1000.' with nothing loaded, parts=1000 → 200; the clone's `home.js` on that 400 navigates to '/' with the notice hidden; the cap exists at the declared floor (Starlette 0.37.2) | POST `/upload` with more than 1,000 file parts answers 400 'Too many files. Maximum number of files is 1000.' with nothing loaded, and `web/static/home.js:364-368` navigates home without reading the response status, so the refusal is silent (ADR-0225: no file-count cap). | U17 |
| **WEB-002** | WEB | T4 | — | CONFIRMED-DEFERRED | NOT-REFUTED (R03) | STILL-PRESENT — `net_guard.py`, `ai/config_store.py`, `launcher.py` and `__main__.py` unchanged; `main()` raises `ValueError: Invalid IPv6 URL` on a settings file carrying 'http://['; POST `/settings` and GET `/api/ai/models` answer 500 for all four strings; the `/language` sibling moved to `web/app.py:8027` (was :7941) | An endpoint `urllib.parse` cannot split ('http://[', a full-width '@', the typo 'http://[::1:11434') makes `is_local_http_endpoint` raise ValueError (`net_guard.py:246`): POST `/settings` and GET `/api/ai/models` answer 500, and a settings file carrying it makes `create_app()` raise; sibling: POST `/language` on a malformed Referer (`web/app.py:7941`). | U17 |
| **CPM-025** | CPM | T4 | latent | CONFIRMED-DEFERRED | — (session 6: verifier P4 + the lead's re-run) | n/a — found at `13b13f38` (session 6); XFAIL there on Python 3.11.15 and 3.13.12 | /driving-path says 'Load a schedule' and names no refused file when every loaded schedule is refused (six sibling pages name it) | U43 |
| **UI-001** | UI | T4 | in the committed tree | CONFIRMED-DEFERRED | — (session 6: its assembler + the lead's re-run; sessions 1–2: the finder and refuter R08) | n/a — observed at `8c71c639` and `f1b691f3` (sessions 1–2); reproduced at `13b13f38` (session 6); XFAIL there on Python 3.11.15 (3.13: not runnable here — no playwright) | 11 of 140 page-states scroll sideways at 1440 px: /settings (4 themes), /compare (4), /trend (2), /mission (1) | U54 |
| **TST-001** | TST | T5 | — | CONFIRMED-DEFERRED | NOT-REFUTED (R09) | STILL-PRESENT — `CLAUDE.md:189` and steward `SKILL.md:98` byte-identical; with `workbench.js` broken in a shared clone the documented glob exits 0 over 64 files | The documented gate step `node --check src/schedule_forensics/web/static/*.js` (`CLAUDE.md:189`; steward `SKILL.md:98`) checks only its first argument and exits 0 on a tree whose later file is broken. | U18 |
| **TST-002** | TST | T5 | — | CONFIRMED-DEFERRED | NOT-REFUTED (R09) | STILL-PRESENT and widening — `qc-checker.md:25` and `ci.yml:51` unchanged; 726 whole-tree against 716 `src/ tests/` files at f1b691f3 (gap 10; `tools/analysis_scroll_probe.py` joined the unseen set) | The qc-checker's 'full gate' lints `src/ tests/` (`.claude/agents/qc-checker.md:25`) where CI lints the whole tree: 710 against 719 files; an error planted in `tools/` passes one and fails the other. | U18 |
| **TST-004** | TST | T5 | — | CONFIRMED-DEFERRED | NOT-REFUTED (R09) | STILL-PRESENT — session-close `SKILL.md:126` ('seven') and `:131` ('four') unchanged, no cui-guard; the tree's own `HANDOFF.md:3` records PR #716's EIGHT checks including cui-guard | The session-close skill (§8) says SEVEN checks on an installer PR (no cui-guard) and FOUR elsewhere; the workflows post 8 and 6. | U18 |
| **TST-005** | TST | T5 | — | CONFIRMED-DEFERRED | NOT-REFUTED (R10) | STILL-PRESENT — full-gate `SKILL.md` and `ci.yml` byte-identical; the browser census now reads 56 modules / 502 tests (`test_wbs_row_drill_browser.py` joined at ADR-0530), parity collects 249, pyproject bounds ruff to >=0.16.1,<0.17 | The full-gate skill's model of CI is stale: the browser job runs 'only' the r11 module (it runs 55), parity has '49 tests' (249), and CI resolves 'ruff>=0.6' (pyproject bounds it to >=0.16.1,<0.17). | U18 |
| **TST-006** | TST | T5 | — | CONFIRMED-DEFERRED | NOT-REFUTED (R10) | STILL-PRESENT — `qc-checker.md` and full-gate `SKILL.md` byte-identical; `Project2.mpp` and `Project5.mpp` still tracked; no openpyxl skip in `tests/` or `src/` | The qc-checker and full-gate triage lists treat skips for 'missing CUI intake files (Project2.mpp, Project5.mpp)' — tracked, non-CUI files — and an 'openpyxl not installed' skip that no test has as expected. | U18 |
| **TST-007** | TST | T5 | — | CONFIRMED-DEFERRED | NOT-REFUTED (R10) | STILL-PRESENT — the two skills, `base.css` and `chrome.py` byte-identical; the overlay at `base.css:675`, `chartframe.js` in `chrome.py:77`'s head group | The render-verify and ui-change skills teach the pre-ADR-0305 `.is-big` and the pre-ADR-0461 chartframe.js load order. | U18 |
| **TST-008** | TST | T5 | — | CONFIRMED-DEFERRED | NOT-REFUTED (R10) | STILL-PRESENT — `analysis.py:1289`, `sra.py:221` / `:228`, the rule text and every static CSS file byte-identical; `--sf-accent` and `--sf-border` still undefined; `#2a7` paints rgb(34,170,119) and `#888` rgb(136,136,136) in all four themes | 'A hex value in page markup is a build failure' (`docs/DESIGN-SYSTEM.md:14-15`, ui-change `SKILL.md:14-15`), yet `/analysis` and `/sra` serve `var(--sf-accent,#2a7)` and `var(--sf-border,#888)` (`web/analysis.py:1289`, `web/sra.py:221`, `:228`), neither token is defined, and nothing fails. | U19 |
| **TST-009** | TST | T5 | — | CONFIRMED-DEFERRED | NOT-REFUTED (R10) | STILL-PRESENT — the three skill files byte-identical; the archive header is 3 lines; no 'ASK FIRST' (0 hits; the operator question now sits under 'Operator question from ADR-0531:'); `LESSONS-LEARNED.md` 8,760 lines against the README's '3,000' | The session-close, steward and skills-README pointers into the state docs are stale: a '4-line header' (it is 3), an 'ASK FIRST' list (absent) and '3,000 lines' (8,733). | U18 |
| **TST-010** | TST | T5 | — | CONFIRMED-DEFERRED | NOT-REFUTED (R11) | STILL-PRESENT — `.githooks/pre-commit`, the cui-guard `SKILL.md`, `README.md:133` and `CLAUDE.md` byte-identical (sha256 equal in both trees) | The cui-guard skill (§1) and `README.md:133` describe the pre-ADR-0347 guard; a copy of the real hook run in a scratch repository disagrees with that model on 6 of 10 staged names. | U18 |
| **TST-011** | TST | T5 | — | CONFIRMED-DEFERRED | NOT-REFUTED (R11) | STILL-PRESENT — the docstring at :120-122 byte-identical; `cpm.py` changed (+69/−11, ADR-0527 / ADR-0531) and the gate moved to `cpm.py:907`, but `booking_span_driven == (23,)`, UID 25 09-21 against the stored 09-24 and 6 of 11 exact are unchanged | The EVM2 residual pin's docstring (`tests/engine/test_evm_acumen_reference.py:120-121`) says UID 25's material window is read; `booking_span_driven == (23,)` because `engine/cpm.py:903` builds legs only for tasks with a positive duration. The pinned figures are right. | U20 |
| **TST-012** | TST | T5 | — | CONFIRMED-DEFERRED | NOT-REFUTED (R11) | STILL-PRESENT (latent) — `test_audit_report_wp8.py:108` unchanged; the register still has 80 rows, highest R-80 (the three newer commits changed row states and added none) | The living register's guard (`tests/guards/test_audit_report_wp8.py:108`, `R-\d{2}`) rejects a well-formed row R-100, and `ROW_ID` (`:37`) silently skips three-digit ledger ids. | U20 |
| **TST-013** | TST | T5 | — | CONFIRMED-DEFERRED | NOT-REFUTED (R11) | STILL-PRESENT — the three tracked `CLAUDE.md` files and `.claude/settings.json` unchanged; no `claudeMdExcludes`, no `settings.local.json`; the trigger was EXECUTED in the harness: a Read of a non-CLAUDE.md file under `00_REFERENCE_INTAKE/` injected the 19 KB intake `CLAUDE.md`, one level deeper the 27 KB 'standing contract' | Two nested intake `CLAUDE.md` files load on demand and carry seven directives that contradict the root rules (CDN icons, Google Fonts, a bundler, …); `.claude/settings.json` has no `claudeMdExcludes`. | U21 |

**Reproducers and exposure windows.** The exposure window is the first bad commit on `main`, found in session 1 by
bisecting a pass/fail script built from the reproducer (charter §6.6); it is given for every T1, T2 and LAW-1
finding. The reproducers were re-run at `f1b691f3` under Python 3.11.15 and 3.13.13 (§4): 45 XFAIL, DOC-014 PASS;
session 3 re-ran them at `6bc3138b` under Python 3.11.15 with the same result. Session 5's ten were bisected in
session 5 (a separate worktree per assembler; where no good commit exists the row says so and gives the first
decidable commit and the mechanism's first commit instead); at `19173728` the eight modules read 1 passed · 55
xfailed (§4). Session 6's twenty-eight were bisected by their assemblers in session 6 (separate worktrees; the T3 / T4
rows give the recorded window too, where one was measured); the run of the nine modules after session 6 is in §4.

| id | reproducer (`path::test`) | `raises=` | first bad commit on `main` |
| --- | --- | --- | --- |
| AI-001 | `tests/audit/test_audit_20260923_ai.py::test_a0923_ai_001_spelled_out_count_is_gated_like_its_digits` | `AssertionError` | 74bf3abe (#79, 2026-06-11, v1.0.0) |
| AI-002 | `tests/audit/test_audit_20260923_ai.py::test_a0923_ai_002_a_sign_flip_is_caught_whatever_dash_writes_it` | `AssertionError` | f74a0c5d (#69, 2026-06-11, v1.0.0) |
| AI-003 | `tests/audit/test_audit_20260923_ai.py::test_a0923_ai_003_non_decimal_and_split_figures_are_gated` | `AssertionError` | f74a0c5d (#69, 2026-06-11, v1.0.0) |
| IMP-002 | `tests/audit/test_audit_20260923_imp.py::test_a0923_imp_002_a_single_block_day_is_measured_where_the_file_puts_it` | `AssertionError` | 6708cbff (#671, 2026-09-12, v1.0.257) |
| IMP-003 | `tests/audit/test_audit_20260923_imp.py::test_a0923_imp_003_an_xer_activity_runs_on_its_own_p6_calendar` | `AssertionError` | c18dcd24 (#55, 2026-06-09, v0.0.0) |
| MET-001 | `tests/audit/test_audit_20260923_met.py::test_a0923_met_001_margin_trend_and_plan_never_span_two_measurement_bases` | `AssertionError` | 526831dc (#356, 2026-07-13, v1.0.33); carry-forward 869a8d0d (#357, v1.0.34) |
| CPM-001 | `tests/audit/test_audit_20260923_cpm.py::test_a0923_cpm_001_the_displayed_cpm_finish_is_the_engines_true_finish` | `AssertionError` | afb8e729 (#497, ADR-0322, 2026-07-31, v1.0.140) — the commit that added the wall and left every view on the axis (probe exit 125 before it); first visible on the committed corpus at cacd769d (#578, ADR-0391, 2026-08-12, v1.0.198), `git bisect run` over afb8e729..5f34c2a8 in a separate worktree |
| CPM-002 | `tests/audit/test_audit_20260923_cpm.py::test_a0923_cpm_002_a_split_recorded_on_the_unassigned_placeholder_delays_the_task` | `AssertionError` | no good commit (not bisectable): BAD at every decidable code state from afb8e729 (2026-07-31, v1.0.140) to the base; the placeholder-specific exclusion — work-booking splits honoured, the placeholder's dropped — from 163d1942 (ADR-0491, 2026-09-14, v1.0.259); before it no split was honoured at all |
| CPM-003 | `tests/audit/test_audit_20260923_cpm.py::test_a0923_cpm_003_an_ff_predecessor_of_a_leveled_task_owns_none_of_its_delay` | `AssertionError` | no good commit (not bisectable): the mechanism from 5f34c2a8 (ADR-0474, 2026-09-07, v1.0.245), when leveling delay entered the base CPM; the golden witness decidable from e0daccc4 (2026-09-22, v1.0.287) and BAD there; ADR-0522 (d942832d, v1.0.286) re-affirmed the free-float half |
| CPM-005 | `tests/audit/test_audit_20260923_cpm.py::test_a0923_cpm_005_a_redundant_lag0_start_link_from_a_milestone_moves_nothing` | `AssertionError` | afb8e729 (2026-07-31, v1.0.140) — mechanism, synthetic task-calendar witness, `git bisect run`; the committed golden's shape from 5f34c2a8 (2026-09-07, v1.0.245); the stored-oracle reproducer runnable from 778da99c (2026-09-17, v1.0.271) and BAD there and at every later commit |
| CPM-006 | `tests/audit/test_audit_20260923_cpm.py::test_a0923_cpm_006_a_worked_exception_day_is_worked_by_every_task_on_its_calendar` | `AssertionError` | no good commit (not bisectable): the fast path ignores a worked exception at every sampled runnable commit since 40ac6976 (2026-06-17, v1.0.0); the delay-moves-a-finish-earlier reading expressible from 5f34c2a8 (2026-09-07, v1.0.245) and BAD on all 72 commits through the base |
| CPM-007 | `tests/audit/test_audit_20260923_cpm.py::test_a0923_cpm_007_a_mid_block_project_start_keeps_a_lossless_working_minute_axis` | `AssertionError` | the reproducer as written: e0daccc4 (ADR-0523, 2026-09-22, v1.0.287; no good commit — the probe exits 125 before it); mechanism halves by `git bisect run`: the lossy round trip e0daccc4, the FS inversion afb8e729 (ADR-0322, 2026-07-31, v1.0.140) |
| CPM-008 | `tests/audit/test_audit_20260923_cpm.py::test_a0923_cpm_008_summary_logic_follows_the_outline_children_not_the_wbs_code` | `AssertionError` | no good commit (not bisectable): 12acd0ec (2026-06-16, v1.0.0), the first commit where the reproducer can be judged, BAD there and at every sampled commit; the outline-keyed fix possible since 1d1150e2 (ADR-0234, 2026-07-16, v1.0.46) |
| IMP-006 | `tests/audit/test_audit_20260923_imp.py::test_a0923_imp_006_an_elapsed_link_lag_counts_non_working_time` | `AssertionError` | c18dcd24 (#55, 2026-06-09, v0.0.0) — the commit that added the MSPDI importer and the CPM engine; no good commit exists, every shipped version |
| CPM-010 | `tests/audit/test_audit_20260923_cpm.py::test_a0923_cpm_010_a_started_activitys_restored_duration_reaches_the_counterfactual` | `AssertionError` | 601be5d3 (#706, ADR-0517, 2026-09-20, v1.0.281) for the reproducer's in-sequence shape; the out-of-sequence branch from 85f0c6ce (#702, ADR-0513, 2026-09-19, v1.0.278) — the assembler's `exposure.txt`, which refines its record's single transition |
| CPM-016 | `tests/audit/test_audit_20260923_cpm.py::test_a0923_cpm_016_drag_is_the_finish_pull_in_of_removing_the_activity` | `AssertionError` | 140aed3a (#292, ADR-0155, 2026-07-08, v1.0.4) — `drag.py`'s only commit |
| CPM-017 | `tests/audit/test_audit_20260923_cpm.py::test_a0923_cpm_017_drag_counts_project_working_time_not_the_tasks_own_duration_unit` | `AssertionError` | 140aed3a (#292, ADR-0155, 2026-07-08, v1.0.4) for the elapsed leg; the 24-hour-calendar leg from afb8e729 (#497, v1.0.140) |
| CPM-018 | `tests/audit/test_audit_20260923_cpm.py::test_a0923_cpm_018_path_analysis_days_are_the_schedules_own_days` | `AssertionError` | 140aed3a (#292, ADR-0155, 2026-07-08, v1.0.4); the /path header since 6d71f813 (#329, v1.0.9) |
| CPM-019 | `tests/audit/test_audit_20260923_cpm.py::test_a0923_cpm_019_the_dependency_range_filter_does_not_change_a_shown_rows_drag` | `AssertionError` | 140aed3a (#292, ADR-0155, 2026-07-08, v1.0.4) — born with the range filter |
| CPM-020 | `tests/audit/test_audit_20260923_cpm.py::test_a0923_cpm_020_a_flagless_activity_with_positive_float_is_not_shown_critical` | `AssertionError` | 1937a279 (#287, ADR-0150, 2026-07-07, v1.0.3); parent a831bbb6 good |
| CPM-021 | `tests/audit/test_audit_20260923_cpm.py::test_a0923_cpm_021_a_descendant_of_the_target_carries_no_drag` | `AssertionError` | 140aed3a (#292, ADR-0155, 2026-07-08, v1.0.4); parent 69bf720d good |
| CPM-022 | `tests/audit/test_audit_20260923_cpm.py::test_a0923_cpm_022_an_ssi_parity_ignore_option_leaves_a_fully_dated_trace_unchanged` | `AssertionError` | the tooltip's promise d1980d31 (#390, ADR-0251, 2026-07-17, v1.0.60); the mechanism since 140aed3a (#292, v1.0.4) |
| CPM-028 | `tests/audit/test_audit_20260923_cpm.py::test_a0923_cpm_028_a_wall_path_predecessor_reads_a_milestones_one_late_instant` | `AssertionError` | afb8e729 (#497, ADR-0322, 2026-07-31, v1.0.140); parent 9ec72654 exits 125 |
| CPM-029 | `tests/audit/test_audit_20260923_cpm.py::test_a0923_cpm_029_a_booking_delay_that_outlasts_the_task_duration_pushes_its_finish` | `AssertionError` | no good commit: bad at every src-touching commit since c18dcd24 (#55, 2026-06-09, v0.0.0); codified as a documented decision at 2c549d8d (#691, ADR-0502, v1.0.268) |
| CPM-030 | `tests/audit/test_audit_20260923_cpm.py::test_a0923_cpm_030_a_start_no_earlier_than_on_a_summary_holds_back_its_subtasks` | `AssertionError` | c18dcd24 (#55, 2026-06-09, v0.0.0) — born with the engine |
| CPM-031 | `tests/audit/test_audit_20260923_cpm.py::test_a0923_cpm_031_an_unviolated_pin_before_the_project_start_has_zero_float` | `AssertionError` | afb8e729 (#497, ADR-0322, 2026-07-31, v1.0.140); parent 9ec72654 good |
| CPM-032 | `tests/audit/test_audit_20260923_cpm.py::test_a0923_cpm_032_logic_on_a_summary_drives_the_trace_and_the_target_scope` | `AssertionError` | 12acd0ec (#99, ADR-0043, 2026-06-16, v1.0.0); the Target-UID scope leg from a3f51b48 (#176, ADR-0105) |
| CPM-033 | `tests/audit/test_audit_20260923_cpm.py::test_a0923_cpm_033_a_lagged_link_into_a_leveled_successor_mirrors_the_forward_order` | `AssertionError` | 5f34c2a8 (#649, ADR-0474, 2026-09-07, v1.0.245); the free-float leg from d942832d (#711, ADR-0522, v1.0.286) |
| CPM-034 | `tests/audit/test_audit_20260923_cpm.py::test_a0923_cpm_034_a_late_start_need_at_a_block_boundary_is_the_next_block_start` | `AssertionError` | e0daccc4 (#712, ADR-0523, 2026-09-22, v1.0.287) |
| IMP-010 | `tests/audit/test_audit_20260923_imp.py::test_a0923_imp_010_a_recurring_holiday_ends_at_its_occurrence_count` | `AssertionError` | e5a67518 (#70, ADR-0028, 2026-06-11, v1.0.0); the current shape since e709862a (#72) |
| AI-004 | `tests/audit/test_audit_20260923_ai.py::test_a0923_ai_004_a_days_figure_re_used_as_a_percentage_is_caught` | `AssertionError` | 17fa7d05 (#282, 2026-07-03, v1.0.0) |
| AI-005 | `tests/audit/test_audit_20260923_ai.py::test_a0923_ai_005_polish_and_translation_never_add_an_accusation` | `AssertionError` | 85e75a6a (#273, 2026-06-26, v1.0.0); hyphenated half regressed at e71d56b5 (#378, v1.0.51) |
| IMP-001 | `tests/audit/test_audit_20260923_imp.py::test_a0923_imp_001_a_mixed_r_risk_register_imports_whole` | `AssertionError` | b4658b17 (#338, 2026-07-11, v1.0.17) |
| IMP-004 | `tests/audit/test_audit_20260923_imp.py::test_a0923_imp_004_a_windows_1252_mspdi_keeps_its_names_or_is_refused` | `AssertionError` | c18dcd24 (#55); upload path from 64a869ab (#68) |
| MET-002 | `tests/audit/test_audit_20260923_met.py::test_a0923_met_002_one_activity_shows_one_total_float_or_both_are_labelled` | `AssertionError` | 1937a279 (#287, 2026-07-07, v1.0.3) |
| DOC-011 | `tests/audit/test_audit_20260923_doc.py::test_a0923_doc_011_parity_mode_check9_count_is_what_the_doc_says` | `AssertionError` | accd2df1 (#709, 2026-09-21, v1.0.284) |
| CPM-004 | `tests/audit/test_audit_20260923_cpm.py::test_a0923_cpm_004_an_unstarted_multi_leg_late_finish_is_ms_projects_stored_instant` | `AssertionError` | not bisectable to one transition for the whole reproducer (full scan 5f34c2a8^..19173728, 73 commits): the primary-leg snap line from 5f34c2a8 (2026-09-07, v1.0.245); UID 398 exact from 5f34c2a8 through 66d98c33 and first BAD at 163d1942 (2026-09-14, v1.0.259); UIDs 188 and 385 never exact at any scanned commit |
| IMP-007 | `tests/audit/test_audit_20260923_imp.py::test_a0923_imp_007_an_alap_constraint_is_honored_or_its_collapse_is_disclosed` | `AssertionError` | 292e9202 (#64, 2026-06-11, v1.0.0), `git bisect run` — the same commit wrote both the collapse and the 'logged by count' promise; before it ALAP reached the engine and raised CPMError by name |
| CPM-011 | `tests/audit/test_audit_20260923_cpm.py::test_a0923_cpm_011_a_leaver_whose_own_scheduling_input_changed_is_not_called_unchanged` | `AssertionError` | 02dbe501 (#267, 2026-06-26, v1.0.0) — the deactivation leg; task-calendar leg afb8e729 (#497, v1.0.140); leveling-delay leg 5f34c2a8 (#649, v1.0.245); the mechanism since 9ddb9cd6 (#104) / 2c51265f (#119); no good commit for the mechanism |
| CPM-012 | `tests/audit/test_audit_20260923_cpm.py::test_a0923_cpm_012_the_what_if_takeaway_never_denies_a_change_the_engine_measures` | `AssertionError` | aef25f6d (#476, ADR-0305, 2026-07-28, v1.0.121); parent 6b8d1447 good |
| CPM-013 | `tests/audit/test_audit_20260923_cpm.py::test_a0923_cpm_013_a_sub_day_counterfactual_move_never_reads_no_change` | `AssertionError` | c89e9c3b (#635, ADR-0462, 2026-09-04, v1.0.236) for the date-crossing witness; the same-date sub-day move since 2c51265f (#119, ADR-0062, 2026-06-17, v1.0.0) |
| CPM-014 | `tests/audit/test_audit_20260923_cpm.py::test_a0923_cpm_014_the_network_last_activity_is_the_one_carrying_the_engines_finish` | `AssertionError` | c89e9c3b (#635, ADR-0462, 2026-09-04, v1.0.236); parent exits 125 (label absent) |
| CPM-015 | `tests/audit/test_audit_20260923_cpm.py::test_a0923_cpm_015_an_elapsed_duration_cut_is_labelled_in_elapsed_days` | `AssertionError` | 2c51265f (#119, ADR-0062, 2026-06-17, v1.0.0) — born with the module |
| CPM-023 | `tests/audit/test_audit_20260923_cpm.py::test_a0923_cpm_023_negative_driving_slack_is_never_counted_at_0_days` | `AssertionError` | c5f15e7a (#216, 2026-06-22, v1.0.0) — the first '0 days' count surface; parent aaba4a25 good |
| CPM-024 | `tests/audit/test_audit_20260923_cpm.py::test_a0923_cpm_024_an_untraceable_target_is_never_shown_as_zero_tier_counts` | `AssertionError` | the behaviour 259cce9e (#220, 2026-06-22, v1.0.0); the reproducer first runs at aef25f6d (#476, v1.0.121); the inactive-target leg from 65e06e38 (#389, v1.0.59) |
| CPM-027 | `tests/audit/test_audit_20260923_cpm.py::test_a0923_cpm_027_a_start_constraint_bound_milestone_sits_at_its_constraint_start` | `AssertionError` | c18dcd24 (#55, 2026-06-09, v0.0.0); `project_finish_wall` born wrong at afb8e729 (#497, v1.0.140) |
| CUI-001 | `tests/audit/test_audit_20260923_cui.py::test_a0923_cui_001_an_accepted_local_endpoint_only_ever_connects_to_loopback` | `AssertionError` | db285ae2 (#92, 2026-06-13, v1.0.0); mechanism latent since c18dcd24 (#55) |
| CUI-002 | `tests/audit/test_audit_20260923_cui.py::test_a0923_cui_002_the_cleanup_transport_never_follows_a_redirect_off_the_box` | `AssertionError` | 6b61ad30 (#235, 2026-06-24, v1.0.0) |
| CUI-003 | `tests/audit/test_audit_20260923_cui.py::test_a0923_cui_003_no_document_or_label_denies_the_armed_gateway_egress` | `AssertionError` | — (T3 / T4 / T5) |
| CUI-004 | `tests/audit/test_audit_20260923_cui.py::test_a0923_cui_004_launch_withdraws_its_absolute_assurance_when_armed` | `AssertionError` | — (T3 / T4 / T5) |
| DOC-001 | `tests/audit/test_audit_20260923_doc.py::test_a0923_doc_001_claude_md_app_py_line_count_is_the_files` | `AssertionError` | — (T3 / T4 / T5) |
| DOC-002 | `tests/audit/test_audit_20260923_doc.py::test_a0923_doc_002_documented_upload_limit_is_the_routes_behaviour` | `AssertionError` | — (T3 / T4 / T5) |
| DOC-003 | `tests/audit/test_audit_20260923_doc.py::test_a0923_doc_003_documented_rail_membership_is_the_navs` | `AssertionError` | — (T3 / T4 / T5) |
| DOC-004 | `tests/audit/test_audit_20260923_doc.py::test_a0923_doc_004_docs_do_not_call_the_committed_intake_absent_or_cui` | `AssertionError` | — (T3 / T4 / T5) |
| DOC-005 | `tests/audit/test_audit_20260923_doc.py::test_a0923_doc_005_parity_report_section_e_states_the_engines_figures` | `AssertionError` | — (T3 / T4 / T5) |
| DOC-006 | `tests/audit/test_audit_20260923_doc.py::test_a0923_doc_006_stored_dates_table_is_the_oracles_census` | `AssertionError` | — (T3 / T4 / T5) |
| DOC-007 | `tests/audit/test_audit_20260923_doc.py::test_a0923_doc_007_tp1_ragged_slack_statements_are_the_engines` | `AssertionError` | — (T3 / T4 / T5) |
| DOC-008 | `tests/audit/test_audit_20260923_doc.py::test_a0923_doc_008_tp3_expected_values_are_the_engines` | `AssertionError` | — (T3 / T4 / T5) |
| DOC-009 | `tests/audit/test_audit_20260923_doc.py::test_a0923_doc_009_tp_prose_task_counts_are_the_files` | `AssertionError` | — (T3 / T4 / T5) |
| DOC-010 | `tests/audit/test_audit_20260923_doc.py::test_a0923_doc_010_connect_ai_guide_states_the_shipped_defaults` | `AssertionError` | — (T3 / T4 / T5) |
| DOC-012 | `tests/audit/test_audit_20260923_doc.py::test_a0923_doc_012_fuse_validation_open_work_is_not_already_shipped` | `AssertionError` | — (T3 / T4 / T5) |
| DOC-013 | `tests/audit/test_audit_20260923_doc.py::test_a0923_doc_013_risk_register_rows_state_the_measured_facts` | `AssertionError` | — (T3 / T4 / T5) |
| DOC-014 | `tests/audit/test_audit_20260923_doc.py::test_a0923_doc_014_next_session_prompt_version_and_pointers_are_the_trees` | `— (passing pin, no marker)` | — (T3 / T4 / T5) |
| DOC-015 | `tests/audit/test_audit_20260923_doc.py::test_a0923_doc_015_fuse_validation_finish_list_is_the_engines` | `AssertionError` | — (T3 / T4 / T5) |
| DOC-016 | `tests/audit/test_audit_20260923_doc.py::test_a0923_doc_016_design_system_does_not_call_the_shipped_ui03_fix_unmade` | `AssertionError` | — (T3 / T4 / T5) |
| CPM-026 | `tests/audit/test_audit_20260923_cpm.py::test_a0923_cpm_026_a_driving_source_reports_zero_whole_days_of_slack` | `AssertionError` | 401c1d20 (#152, ADR-0091, 2026-06-18, v1.0.0); the reproducer first runs at bbb850de (#230, v1.0.0) — recorded, not required for T3 |
| DOC-017 | `tests/audit/test_audit_20260923_doc.py::test_a0923_doc_017_no_record_says_the_engine_does_not_compute_drag` | `AssertionError` | 140aed3a (#292, ADR-0155, 2026-07-08, v1.0.4); the other three records false from afa91a94 (#303) — recorded, not required for T3 |
| IMP-005 | `tests/audit/test_audit_20260923_imp.py::test_a0923_imp_005_a_superscript_row_number_is_refused_by_name` | `ValueError` | — (T3 / T4 / T5) |
| WEB-001 | `tests/audit/test_audit_20260923_web.py::test_a0923_web_001_a_large_folder_upload_loads_or_fails_loudly` | `AssertionError` | — (T3 / T4 / T5) |
| WEB-002 | `tests/audit/test_audit_20260923_web.py::test_a0923_web_002_a_malformed_endpoint_falls_back_instead_of_raising` | `ValueError` | — (T3 / T4 / T5) |
| CPM-025 | `tests/audit/test_audit_20260923_cpm.py::test_a0923_cpm_025_a_refused_population_is_named_not_reported_as_nothing_loaded` | `AssertionError` | the behaviour 401c1d20 (#152, ADR-0091, 2026-06-18, v1.0.0); the reproducer first runs at dee28ab3 (v1.0.241, ADR-0467) — recorded, not required for T4 |
| UI-001 | `tests/audit/test_audit_20260923_ui.py::test_a0923_ui_001_no_page_scrolls_sideways_at_1440_in_any_theme` | `AssertionError` | not bisected (UNVERIFIED); all 11 states already at `8c71c639` (the assembler's record) — T4 |
| TST-001 | `tests/audit/test_audit_20260923_tst.py::test_a0923_tst_001_documented_node_check_catches_a_broken_later_file` | `AssertionError` | — (T3 / T4 / T5) |
| TST-002 | `tests/audit/test_audit_20260923_tst.py::test_a0923_tst_002_qc_checker_lints_at_least_what_ci_lints` | `AssertionError` | — (T3 / T4 / T5) |
| TST-004 | `tests/audit/test_audit_20260923_tst.py::test_a0923_tst_004_session_close_check_set_is_the_workflows` | `AssertionError` | — (T3 / T4 / T5) |
| TST-005 | `tests/audit/test_audit_20260923_tst.py::test_a0923_tst_005_full_gate_ci_model_is_the_workflows` | `AssertionError` | — (T3 / T4 / T5) |
| TST-006 | `tests/audit/test_audit_20260923_tst.py::test_a0923_tst_006_triage_lists_name_only_real_env_gated_skips` | `AssertionError` | — (T3 / T4 / T5) |
| TST-007 | `tests/audit/test_audit_20260923_tst.py::test_a0923_tst_007_skills_describe_the_shipped_ui_mechanisms` | `AssertionError` | — (T3 / T4 / T5) |
| TST-008 | `tests/audit/test_audit_20260923_tst.py::test_a0923_tst_008_page_markup_carries_no_hex_when_that_is_a_build_failure` | `AssertionError` | — (T3 / T4 / T5) |
| TST-009 | `tests/audit/test_audit_20260923_tst.py::test_a0923_tst_009_skill_pointers_into_state_docs_hold` | `AssertionError` | — (T3 / T4 / T5) |
| TST-010 | `tests/audit/test_audit_20260923_tst.py::test_a0923_tst_010_cui_guard_docs_predict_what_the_hook_does` | `AssertionError` | — (T3 / T4 / T5) |
| TST-011 | `tests/audit/test_audit_20260923_tst.py::test_a0923_tst_011_evm2_residual_docstring_names_the_windows_the_engine_reads` | `AssertionError` | — (T3 / T4 / T5) |
| TST-012 | `tests/audit/test_audit_20260923_tst.py::test_a0923_tst_012_register_guard_accepts_the_next_three_digit_row` | `AssertionError` | — (T3 / T4 / T5) |
| TST-013 | `tests/audit/test_audit_20260923_tst.py::test_a0923_tst_013_no_loadable_nested_claude_md_contradicts_the_air_gap_rule` | `AssertionError` | — (T3 / T4 / T5) |

The version string stayed `1.0.0` from about #58 to #282, so past deliverables are scoped by date and pull request,
not by version.

### 3.2 Rows that are not retained defects

**Withdrawn in session 2:**

| row | lane | verdict | what was measured | carried forward |
| --- | --- | --- | --- | --- |
| **A0923-TST-003** — `CLAUDE.md:366-367` and `.claude/skills/README.md:45` describe a throttled SessionStart QC trigger that `.claude/settings.json` does not register | TST | **WITHDRAWN** (NARROWED by R09, then withdrawn by the lead under charter §4) | WITHDRAWN as a class — the non-registration of `.claude/hooks/qc_session_start.sh` is a documented deliberate decision (`.claude/agents/README.md:40-41`, ADR-0344:84-86) and `CLAUDE.md:366-367` is an availability statement; the one surviving sentence, `.claude/skills/README.md:45`, is U18's scope note; the hook works when invoked and no gate depends on it (every skill requires the lead to run the gate before a commit) | one conditional clause at `.claude/skills/README.md:45`, as U18's scope note; no reproducer, not counted; ASK-04 withdrawn |

**Session 1's other rows, with their state at `f1b691f3`:**

| row (finder label) | lane | verdict | what was measured | carried forward |
| --- | --- | --- | --- | --- |
| F2-H1 — EVM2 UID 25, a zero-duration milestone whose MATERIAL booking window is never read | CPM | **HELD-BY ADR-0505:202-203** ("its finish untouched, not this row's") | the engine's finish is 2012-10-03 and Net Finish Impact −21 where the stored finish and Acumen read 2012-10-04 and −22; **new evidence:** lifting the `t.duration_minutes > 0` gate at `engine/cpm.py:903` (`:907` at `f1b691f3`) in memory gives 2012-10-04 and −22 exactly and moves nothing in the other 28 files measured (finder and verifier); refuter R11 re-measured `booking_span_driven == (23,)` and UID 25 09-21 against the stored 09-24 at `f1b691f3` | ASK-06; a candidate row in the merged queue; TST-011 is its record defect |
| F2-H3 — a task's LevelingDelay truncated (`// 10`) where a booking's is rounded | CPM | **HELD-BY ADR-0502:64-66** ("registered, not measured here") | first measurement, mixed: rounding lands nearer MS Project's stored start on 8 of 11 isolated witnesses and farther on 2; project finishes unmoved | WP-CPM |
| F1-IMP-H3 — a working exception's own hours (a half-day Saturday credited 8 h) | IMP | **HELD-BY ADR-0503:159-160** ("Not this row's") | Sat 17:00 where the declared hours give Mon 12:00; no import note or log line discloses the dropped hours; 0 of the 191 working exceptions in the corpus are partial days (finder census) | WP-IMP; candidate row |
| F2-H4 — the negative sub-day driving-slack floor (`driving_slack._whole_days`) | CPM | **REFUTED** | inert: both consumers test `<= 0`, so floor and truncation agree on every negative; 0 differing results over an inline witness and 5 SSI golden targets. SSI's display for −1 < slack < 0 stays UNVERIFIED (no intake cell) | — |
| F2-H2 — the `/analysis` grid shows recomputed rather than stored float | MET | **NOT-A-FINDING** as posed (documented design, ADR-0080 / ADR-0141) | the grid differs from the stored slack on 484 of 5,073 incomplete rows in the 29 committed files measured, by design | the narrower double-value defect is **MET-002** (U09), NOT-REFUTED in session 2 |
| local red: `tests/web/test_driving_path_whole_schedule_browser.py::test_whole_schedule_default_any_loaded_schedule_and_path_column_parity` | TST | **DUPLICATE-OF R-32** (CI-04) — **R-32 CLOSED UPSTREAM (ADR-0530, #717), verified locally in session 2** | at `8c71c639` the /path and /driving-path first header rows differed in timescale ticks, 3 of 3 alone (vendored chromium-1194, playwright 1.56.0, viewport 1360×900) while green in CI; ADR-0530 measured the race as a frame chain and made the oracle read both pages settled; at `f1b691f3` the module reads **2 passed, twice** (session-2 lead, under the JVM lock) | nothing — the row is closed; ASK-09 no longer waits on it |
| A0923-UI-001 — /settings, /compare, /trend and /mission scroll horizontally at 1440 px in Chromium | UI | **CANDIDATE** (was UNVERIFIED, one party; now observed by two) | session-1 verifier P09: hidden boxes under selectors ADR-0477's rule does not cover (`#mh-critical.mtip`, `table.sr-only`) and a 1598 px select on /settings; refuter R08 (DOC-016's A7, at `f1b691f3`): `/settings` 1877 px in the console, apollo and jarvis themes, 1641 daylight, from the `qa_mode` select's 264-character option, while eight other pages read 1440; none of the pages is in the repository's overflow test | WP-UI turns it into a committed Chromium-gated reproducer in the browser census before it is counted (ASK-11) (session 6: done — CONFIRMED-DEFERRED as **A0923-UI-001**, §3.1; 11 of 140 page-states on 4 routes, 4 mechanisms) |

**Session 5's ARTIFACT-GATED records** (the mechanism reproduced by a fresh-context verifier and re-run by the lead;
MS Project's own behaviour cannot be observed in this environment; NOT counted among the retained classes; no
committed reproducer):

| row (finder label) | lane | verdict | what was measured | carried forward |
| --- | --- | --- | --- | --- |
| **A0923-CPM-009** (F-EDGE-L-002) — with HonorConstraints=1 an SNLT / FNLT that logic violates keeps its logic dates while MSO / MFO are held | CPM | **ARTIFACT-GATED** (verifier P3: mechanism REPRODUCED) | on a hand-built chain (Standard calendar, start Mon 2026-06-01; Z 5d → A 5d → B 2d → C 1d, B carrying SNLT 2026-06-10 08:00 or FNLT 2026-06-11 17:00) the engine keeps B at its logic dates 06-15 08:00..06-16 17:00 (TF −1440), C finishing 06-17 17:00, project finish offset 6240, while MSO / MFO siblings are held (finish 4800); HonorConstraints=0 and =1 give byte-identical output — the flag is never read. Microsoft's "constraints take precedence over dependencies" wording supports the claim; Microsoft's own KB formulas (SNLT "LS=CD (if Date<LS)", FNLT "LF=CD (if Date<LF)") match the engine, so no independent oracle pins the value; 0 conflicted SNLT / FNLT in any committed MS Project save | **ASK-12** — one MS Project run on the four-task file; default: the engine's behaviour is kept and the record stays ARTIFACT-GATED |
| **A0923-IMP-008** (F-EDGE-L-003) — the percent-lag unit | IMP | **ARTIFACT-GATED** (verifier P5: mechanism REPRODUCED) | the vendored MPXJ 16.2.0 writer writes a 25 % lag as `<LinkLag>25</LinkLag><LagFormat>19</LagFormat>` (MPXJ reads it back as 25.0 %); the importer reads a LagFormat 19 / 20 LinkLag as TENTHS of a percent, so a 25 % lag on a 2,400-minute predecessor becomes 60 minutes for 600 (successor start Mon 2026-06-08 09:00 against the hand-computed Tue 2026-06-09 10:00). Whether a real MS Project percent lag reaches MPXJ as whole percent, and what MS Project writes in its own XML (25 or 250), is not established; 0 percent lags in the 21,609 links of the 29 tracked `.mpp` (verifier's census) | **ASK-13** — one operator `.mpp` with a percent lag plus MS Project's own XML export of it; default: no unit is built, the record stays ARTIFACT-GATED |
| **A0923-IMP-009** (F-EDGE-C-004) — `LevelingDelayFormat` is never read | IMP | **ARTIFACT-GATED** (verifier P5: mechanism REPRODUCED) | a task delay stored in working-day format 7 (9600 tenths = 2 working days) is applied as 960 CLOCK minutes: start Tue 2026-03-03 08:00 for the working reading's Wed 2026-03-04 08:00 (a 1-day task on the Standard calendar starting Mon 2026-03-02). Corpus: every task delay is format 8 and the 75 booking delays are all format 7 (the verifier's two populations: 24 committed + 51 in the `.mpp` conversions); the finder's "389 task delays" is **UNVERIFIED** as a number — the verifier counts 276 over the 29 `.mpp` conversions and 173 over the committed MS-Project-derived XML, and reproduces only the class statement | **ASK-14** — an MS Project save with a "2d" task Leveling Delay, exported as XML; default: no unit is built, the record stays ARTIFACT-GATED |

**Session 6's records that are not retained defects** (none counted; none has a committed reproducer; the evidence is
in the ledger's Session 6 section and its "HELD (1) — session 6" / "UNVERIFIED leads — session 6" blocks):

| row (finder label) | lane | verdict | what was measured | carried forward |
| --- | --- | --- | --- | --- |
| **F-EDGE2-002** — `HonorConstraints=0` is read as 1 | CPM | **HELD-BY ADR-0322 §2** (verifier P6: REFUTED as an error — every observation reproduces) | a hand-built MSPDI declaring `<HonorConstraints>0</HonorConstraints>` gives the same dates as 1 (B held at its Must Start On, finish offset 2400, where Microsoft's "dependencies take precedence over constraints" gives 3840); `docs/adr/0322-the-base-cpm-honors-per-task-calendars.md:79-80` and `engine/cpm.py:59-65` declare such a project out of scope (on ADR-0010 Decision 2); 3 of 44 corpus files and 3 tracked MSPDI documents declare 0, none with a pin that logic violates — no committed figure moves | not counted, no reproducer, no unit; overlaps ARTIFACT-GATED CPM-009 ("the flag is never read"); the most it supports is a T3 disclosure candidate (the verifier) |
| **F-LEADS-005** — L-R3, session 5's lead 19 (redundant lag-0 links move driving slack) | CPM | **ARTIFACT-GATED** under ADR-0118 (not sent to a verifier) | on Hard_File_updated the redundant link 95 -FS0-> 157 moves UID 95's driving slack to focus 146 from 14,880 to 8,580 min (9,060 with FF0); the re-open condition fails: of the 11 naturally redundant lag-0 links with a wall-path endpoint in SSI-covered schedules, none moves anything when removed | **ASK-15 (E)**: an SSI Directional Path "get all dependencies" export of `Hard_File_updated.mpp` (focus 146) with and without the one added link, plus an FF0 twin; default: unchanged, stays ARTIFACT-GATED |
| the F-SSI finder's four ARTIFACT-GATED items — SSI's Successors output; the SSI options of the all-dependencies runs; near-path mode's multi-route rows; a driving slack strictly between −1 and 0 days | CPM | **ARTIFACT-GATED** (finder observations, not records) | no tracked SSI export exercises any of the four (the finder's census, coverage §3b) | **ASK-15 (A)–(D)** (§5) |
| LD-5 — `_working_days` rounds half-to-even | CPM | **REFUTED as a candidate** | ADR-0515 decisions 1-2 make half-to-even the tool-wide whole-day rule; `tests/guards/round_site_ledger.tsv:140` classifies this exact site | — |
| LD-6 — the counterfactual renders its finish through the axis (`path_counterfactual.py:179,266`) | CPM | **DUPLICATE-OF A0923-CPM-001** | both sites are in CPM-001's census | U22 |
| R6-dated — 523 driving-slack differences on the Large Test File family | CPM | **DUPLICATE-OF A0923-CPM-006** | the worked Sunday 2018-08-26 read by driving slack's `_stored_offset` and not by the CPM axis; 0 with that one exception removed | U26 (one more reader in its code population) |

**Narrowed sub-claims (refuted parts of retained findings, both sessions):** a UTF-16 MSPDI is refused loudly, not
silently (part of IMP-004's first claim); an all-`r`-less workbook is refused loudly and the register kept (part of
IMP-001's); a sign-free word flip ('… EARLIER') passes the gates by documented design and is not counted (part of
AI-002's); `FUSE-VALIDATION.md:17` is a dated record (part of DOC-004's, session 2); '0 committed files' (part of
IMP-002's population statement, session 2 — one synthetic fixture has the shape, no shipped number moves).

### 3.3 Leads carried to the plan unprobed (WP-INH unless stated)

1. cost-rate tables B–E are ignored: ADR-0511 replaces a recorded ActualCost with work × the table-A rate (Scout C's data census found no assignment on another table in the committed goldens).
2. the Ask export gives no reason, or a false one, for an unanswered ask (OR-11d; Scout A lead SA-L08).
3. Word and Excel exports always stamp CUI whatever the classification (WP-EXP).
4. a tooltip near the right edge widens the document while it is open (ADR-0477:101-104, a stated residual; WP-UI).
5. closing one tab while another is a throttled background tab can stop the tool (ADR-0482:77-85, a stated residual; WP-WEB).
6. PO-04 / PO-05 (CEI and bow-wave, HMI) have no reference oracle and no register row (WP-MET).
7. chart hover call-outs are asserted by source substrings only (AUDIT-2026-07-13 M7; WP-UI).
8. the workbench sort was never executed (AUDIT-2026-07-13 M8; WP-UI).
9. two committed SSI artifacts disagree on the Best-Case rule (ADR-0307; WP-MET).
10. three round-3 claims of the 2026-08-16 audit were filed without ids.
11. the vendored MPXJ jars were never audited for known vulnerabilities (WP-PKG).
12. `makeup.total or 1` divisors at `web/analysis.py:1029`, `web/card.py:90` and `web/performance.py:184` (the falsy-zero class; WP-MET).
13. `docs/STATE/NEXT-SESSION-PROMPT.md`'s "§3 in order" queue omits OPEN R-48 (T1) and R-51 (T2) without saying why — UNVERIFIED whether deliberate; R-76's closure text (ADR-0518) records the `.aft`'s IncludeComplete for the High Duration tile as FALSE, which R-48's premise contradicts (at `f1b691f3` the kickoff names R-68 and 'the register's remaining OPEN rows by tier', still without naming R-48 or R-51). **Resolved upstream at `6bc3138b` (#718; recorded in session 3):** R-48 is CLOSED with its premise REFUTED (ADR-0532: both library entries carry `IncludeComplete=false`, as R-76's closure text had recorded) and R-51 is CLOSED (ADR-0533); nothing is left to probe.
14. **(session 2, refuter lead)** the served `/ribbon` still prints "Float Ratio™ is omitted pending its exact definition" (`web/ribbon.py:313`) while Float Ratio™ is computed since ADR-0103 / ADR-0519 — a T4-shaped stale rendered statement, UNVERIFIED (one party).
15. **(session 2, refuter lead)** `docs/ACUMEN-PARITY-MODE.md:23` "182 → 173" — refuter R07 reads it as stale, the session-1 finder withdrew it as holding for activity rows: conflicting readings, UNVERIFIED.
16. **(session 5, WP-CPM — lead L-CPM-a)** the Large_Test_File family's CPM project finish renders 2028-09-28 (17:00) where MS Project stores and prints 2028-09-29 08:00 — the same working minute, carried by the SNET milestone UID 6077 that MS Project spells at start of day; ADR-0348's finish-role end-of-day rule is the documented decision, and the stored value contradicts its premise for constraint-dated milestones (also LTF 7550 / 7132, Hard_File 147, Jacked 2 UID 30). One party each (the lead and two finders' notes); not verified as a finding this session — UNVERIFIED, to the next CPM session. (Session 6: settled — REPRODUCED and CONFIRMED-DEFERRED as **A0923-CPM-027**, narrowed to the engine instant, T2; the pages' printed date also needs CPM-001's fix; the named UIDs 7132 / 147 / 30 turned out to be FNET / MFO controls, exact 9 of 9.)
17. **(session 5, F-RES; WP-CPM)** R-77's residual head 5307 on Large_Test_File2 (a FIXED_WORK task whose booking on resource 76 carries its own LevelingDelay of 16082 tenths, absorbed under ADR-0502's "ratio 1.0 absorbs" rule; about 530 working minutes early) — the residual's mechanism may be ADR-0502's rule, not a calendar seam. UNTESTED — UNVERIFIED. (Session 6: settled — **A0923-CPM-029**: ADR-0502's ratio-1.0 absorb rule drops crew 76's delay, which outlasts the task's legs; the calendar-seam diagnosis refuted.)
18. **(session 5, F-RES; WP-IMP)** the second day of the −960-minute slack-only class may be a recurring "Thanksgiving" exception the importer skips (Occurrences 8) — needs a JVM probe. UNTESTED — UNVERIFIED. (Session 6: settled — **A0923-IMP-010**: the importer does apply the Thanksgivings; the second day is the NINTH, 2019-11-28, over-expanded from a recurrence limited to eight occurrences; the "importer skips a recurrence" mechanism was refuted.)
19. **(session 5, F-META R3; WP-CPM)** redundant FS0 / FF0 links changed no CPM output (26,301 per type) but moved driving slack on Hard_File_updated and the logic-reestablished conversion — ADR-0118's documented per-successor-calendar free float cannot satisfy the triangle inequality across calendars. ARTIFACT-GATED (an SSI export of such a file would settle it) — UNVERIFIED. (Session 6: still ARTIFACT-GATED under ADR-0118 as F-LEADS-005, not sent — §3.2; the SSI export that settles it is ASK-15 (E).)
20. **(session 5; WP-CPM)** CPM-005's backward-pass mirror was not probed — UNVERIFIED. (Session 6: settled — **A0923-CPM-028**, latent: a wall-path predecessor reads an un-carried milestone's one late instant by link type; CPM-005's fix does not reach it.)
21. **(session 6, SSI-lane assembler; WP-CPM)** `GET /api/driving/{file}?target=<inactive UID>` answers 500 (KeyError at `web/driving.py:209` — `_driving_data` refuses summaries, not inactive targets); a sibling of CPM-024's inactive-target leg. One party — UNVERIFIED.
22. **(session 6, SSI-lane assembler; WP-CPM)** `/evm` names no refused file when every schedule is refused — a weaker sibling of A0923-CPM-025 (its body says "Load an analyzable schedule …", truthful but naming no file). One party — UNVERIFIED.
23. **(session 6, CUI lane lead; WP-CUI)** while the existing `tests/web/test_ui_control_effect_census.py` ran its headless Chromium (orphaned after the container restart), the agent proxy reported two rejected CONNECTs to www.google.com:443 despite `--disable-background-networking`. No schedule content is implicated (the test harness's browser, not the product; the product ships no browser). Carried to the CUI lane's egress census — UNVERIFIED as a finding (no reproducer, no authority quoted yet).
24. **(session 6, leads-lane assembler; U45)** CPM-027's fix sketch also gives a single-calendar SNET milestone a wall, contrary to ADR-0505's stated invariant — a design tension for the repair unit (an ADR amending the invariant, or a sketch that keeps it).
25. **(session 6, SSI-lane assembler; U40)** under CPM-022's fix the options-ON trace matches SSI's options-ON export on 783 of 783 rows, so `test_ssi_leveled_uid152`'s 777 / 783 bound could tighten to 783 / 783 — an opportunity, not a defect.
26. **(session 6, F-PCF — routed; WP-MET)** DCMA-12 (`engine/metrics/dcma14.py:660`) injects its delay into `duration_minutes` only, so on 12 of 44 corpus files the lowest-UID critical target is started and the injection has no effect; with a remaining-aware injection in a shadow the verdict flips on 5 files (EVM1 and TP4 FX01 / 02 / 03 FAIL → PASS, Large_Test_File PASS → FAIL); the Project2 parity pin holds either way. Needs an Acumen per-file oracle — UNVERIFIED.
27. **(session 6, verifier P6's sibling; WP-MET / WP-UI)** the /analysis "Unsatisfied date constraints" panel reads "✓ clear" for a genuinely violated Must Start On (hand-built; B total float −1440) while its served description says it catches "no-later-than / must" dates the logic runs past; `engine/metrics/constraint_health.py:10-12` documents internally that pinned MSO / MFO cannot trip it. A possible T2 / T4 label mismatch, one party — UNVERIFIED as a finding.

## 4. Census — the figures this report states about the tree, re-derived at write time

Run on 2026-09-25 (08:15 UTC) from the root of a fresh `git clone --shared` of the checkout under audit, checked out at
`f1b691f3` (read-only commands; `origin` is the checkout under audit, whose `origin/main` the lead fetched to
`f1b691f3`), with this package's seven reproducer modules copied into `tests/audit/` and the clone's `src/` first on
`PYTHONPATH` (the printed `schedule_forensics.__file__` confirmed the clone's copy). Session 1's figures at
`8c71c639` are in the same table where they differ.

| figure | value at `f1b691f3` | command |
| --- | --- | --- |
| current `main` (= the checkout's `origin/main`) | `f1b691f3b3a285ab945308051a1f2eab6a1552b4` (session 1: `8c71c639f5ff6f3c74926d4b2abe5a3c00d736b4`) | `git rev-parse HEAD` in the clone · `git rev-parse origin/main` in the checkout under audit |
| commits on `main` | 816 (session 1: 813) | `git rev-list --count HEAD` in the clone · `git rev-list --count origin/main` in the checkout under audit |
| version | 1.0.292 (session 1: 1.0.289) | `grep -n '^version' pyproject.toml` |
| highest ADR on disk (before this package) | 0531 (session 1: 0526) — the campaign ADR was 0532 then (renumbered in session 3) | `ls docs/adr \| sort \| tail -1` |
| ADR files | 532 (0000–0531) | `ls docs/adr/[0-9][0-9][0-9][0-9]-*.md \| wc -l` |
| tracked files | 2,239 (session 1: 2,226) | `git ls-files \| wc -l` |
| of which under `00_REFERENCE_INTAKE/` (MANIFEST-COVERED) | 698 | `git ls-files 00_REFERENCE_INTAKE \| wc -l` |
| tracked `.mpp` / `.xlsx` | 29 / 91 | `git ls-files '*.mpp' \| wc -l` · `git ls-files '*.xlsx' \| wc -l` |
| `app.py` lines (CLAUDE.md:275 says 8,037 — DOC-001) | 9,672 (session 1: 9,586) | `wc -l < src/schedule_forensics/web/app.py` |
| routes of the running app | 158 — 156 APIRoute + 1 Route + 1 Mount; 111 GET · 46 POST · 1 HEAD (session 1: 156; 44 POST) | `PYTHONPATH=<clone>/src python3 -c "from collections import Counter; from schedule_forensics.web.app import create_app; from schedule_forensics.web.state import SessionState; a=create_app(SessionState()); print(len(a.routes), Counter(type(r).__name__ for r in a.routes), Counter(m for r in a.routes for m in (getattr(r,'methods',None) or [])))"` |
| vendored static JS files | 64 | `ls src/schedule_forensics/web/static/*.js \| wc -l` |
| modules in CI's browser job | 56 (unchanged with the 7 reproducer modules added) (session 1: 55; `test_wbs_row_drill_browser.py` joined at ADR-0530) | `python3 tools/browser_modules.py \| wc -w` (with and without the reproducer modules) |
| parity tests CI collects | 249 of 263 (14 deselected) | `PYTHONPATH=<clone>/src python3 -m pytest -m parity tests/parity tests/engine/test_ssi_leveled_uid152.py tests/importers/test_msp_views.py --collect-only -q -p no:cacheprovider` |
| reproducer tests | 46 in 7 modules (45 marked `xfail(strict=True)`; DOC-014's carries no marker) (session 1: 47, all marked) | `grep -c '^def test_a0923' tests/audit/test_audit_20260923_*.py` · `grep -c 'pytest.mark.xfail' tests/audit/test_audit_20260923_*.py` |
| reproducers at `f1b691f3`, Python 3.11.15 | **1 passed · 45 xfailed** in 41.80 s (session 1 at `8c71c639`: 47 xfailed in 67.74 s) | `PYTHONPATH=<clone>/src python3 -m pytest tests/audit/test_audit_20260923_*.py -q -p no:cacheprovider` |
| the same, Python 3.13.13 | **1 passed · 45 xfailed** in 34.03 s (session 1: 47 xfailed in 54.13 s) | the same command under the 3.13 interpreter (`schedule_forensics.__file__` printed in the clone) |
| the charter's fast guard set with this whole package applied on `f1b691f3` | **449 passed · 2 skipped · 45 xfailed** (92 s under Python 3.11.15; `tests/audit` alone: 22 passed — DOC-014's pin and the 21 pre-existing `test_audit_findings.py` tests — and 45 xfailed); `ruff check .` clean; `ruff format --check .` 1,346 files clean; the pre-commit guard accepted the commit and refused a probe `.mpp` in the same clone; the allowlist gate clean | validation clone with the package applied (README-APPLY's script verbatim): `python3 -m pytest tests/test_state_docs.py tests/test_standing_rules.py tests/guards tests/audit tests/web/test_docs.py -q -p no:cacheprovider` |
| 2026-08-27 register rows / still open | 80 / 26 — 3 OPEN (R-48, R-51, R-21) · 1 ASK (R-68) · 18 HELD · 4 ORG; CLOSED 48 · CLOSED-WP8 6 (session 1: 80 / 32 — 9 OPEN · 1 ASK · 18 HELD · 4 ORG) | `python3 -c "import collections;t=open('docs/STATE/AUDIT-2026-08-27-REPORT.md',encoding='utf-8').read().split('## 3.')[1].split('## 4.')[0];r=[l.strip().strip('\|').split('\|') for l in t.splitlines() if l.startswith('\| R-')];print(len(r),collections.Counter(x[3].strip() for x in r))"` |
| committed MSPDI documents / declared encodings | 43 / all `utf-8` — **session 1 said 42:** its filter looked for the MSPDI namespace in each file's first 4,096 bytes and missed `tests/fixtures/mspdi/NEGFLOAT_SubDay_Probe.xml`, whose comment header pushes the root element to byte 4,616 (control re-run: the 4,096-byte window reads 42, the whole-file filter 43) | `git ls-files -z '*.xml' '*.xml.gz' '*.mspdi*'`, each file (gunzipped where needed) tested for the namespace `http://schemas.microsoft.com/project` anywhere in its bytes, the XML declaration's `encoding` read (IMP-004's population) |
| committed XER files / with a CALENDAR table | 1 / 0 (`tests/fixtures/xer/commercial_construction.xer`) | `git ls-files '*.xer'`, then count the file's `%T CALENDAR` table headers (IMP-003's population) |
| segment-less calendars under 24 h in the committed MSPDI (product parser) | 2 of 156 — `tests/fixtures/mspdi/NEGFLOAT_SubDay_Probe.xml`'s declared single 08:00-16:00 block ('Standard', 480 min) and the parser's default for `tests/fixtures/mspdi/commercial_construction.xml`, which declares none — **session 1 said 1 of 196:** the missed file above holds the second, and session 1's 196 counted each file's project-calendar object beside its named calendars (155 named + 42 project + 1 default = 198 objects less the two the missed file adds); the 156 here are the parser's distinct calendars (155 named across 43 files + 1 default) | `parse_mspdi_text` over the 43 documents on the clone's `src`; count `Schedule.calendars` (or `Schedule.calendar` where none is declared) with `day_segments == ()` and `working_minutes_per_day < 1440` (IMP-002's population) |
| numeric code points that yield no figure token | 1,212 on CPython 3.11.15 (Unicode 14.0.0); 1,242 on 3.13.13 (Unicode 15.1.0) | `sum(1 for c in range(sys.maxunicode+1) if chr(c).isnumeric() and not citations._TOKEN_RE.search(chr(c)))` on the clone's `src`, `unicodedata.unidata_version` printed (AI-003's population) |
| hex fallbacks in page markup | 3 — `web/analysis.py:1289`, `web/sra.py:221`, `:228` | `git grep -nE 'var\(--sf-[a-z-]+,#[0-9a-fA-F]{3,6}\)' f1b691f3 -- 'src/*.py'` (TST-008) |
| `isdigit()`-gated `int()` in `src/` | 1 — `reports/xlsx_read.py:229` (13 textual hits, 3 in code) | `git grep -n 'isdigit()' f1b691f3 -- 'src/*.py'` (IMP-005) |
| files ruff lints, whole tree against the qc-checker's `src/ tests/` | 726 whole-tree against 716 `src/ tests/` on the bare tree (733 against 723 with the seven reproducer modules copied in) (session 1 at `8c71c639`: 719 against 710) | `python3 -m ruff check --no-cache --show-files . \| wc -l` · the same for `src/ tests/` (TST-002; ruff 0.16.8 via `python3 -m ruff`) |
| every unit's mechanism line at `f1b691f3` | all present; six moved with unrelated upstream edits: `web/app.py:8166` → `:8252`, `:7941` → `:8027`; `web/settings.py:768` → `:769`; `engine/cpm.py:903` → `:907`, `:1504` → `:1508`; `docs/PARITY-REPORT.md:157` → `:159`; `NEXT-SESSION-PROMPT.md:185`'s stale line is gone (DOC-014 fixed) | each unit's `git grep -n -F '<line>' f1b691f3 -- <path>` (the plan's mechanism checks, with `origin/main` replaced by the commit) |

**Re-derived in session 3 (2026-09-25) on a fresh `git clone --shared` checked out at `6bc3138b`** (the same
commands; the clone's `src/` first on `PYTHONPATH`, `schedule_forensics.__file__` printed). A figure not listed here was
either re-measured and found unchanged (`app.py` 9,672 lines; 698 files under `00_REFERENCE_INTAKE/`; 29 `.mpp` / 91
`.xlsx`; 64 static JS files; 13 `isdigit()` hits; the 3 hex fallbacks) or not re-measured because #718 changed no
fixture, importer or AI module (the MSPDI, XER, calendar and code-point populations).

| figure | value at `6bc3138b` | note |
| --- | --- | --- |
| current `main` | `6bc3138b3dd23dda4d1a090a6df65a5b159d9916` | one commit past `f1b691f3` (#718) |
| commits on `main` | 817 | |
| version | 1.0.293 | |
| highest ADR on disk (before this package) | 0533 | #718 took 0532 and 0533 |
| ADR files | 534 (0000–0533) | |
| tracked files | 2,243 | +4: two ADRs and two parity oracle modules |
| routes of the running app | 158 — 156 APIRoute + 1 Route + 1 Mount; 111 GET · 46 POST · 1 HEAD | unchanged |
| modules / tests in CI's browser job | 56 / 502 | unchanged (the 502 counted with `--collect-only` at both commits) |
| parity tests CI collects | 271 of 285 (14 deselected) | +22: #718's two oracle modules |
| reproducers at `6bc3138b`, Python 3.11.15 | **1 passed · 45 xfailed** in 47.04 s | no XPASS; Python 3.13 was not available with pytest in session 3's container |
| 2026-08-27 register rows / still open | 80 / 24 — 1 OPEN (R-21) · 1 ASK (R-68) · 18 HELD · 4 ORG; CLOSED 50 · CLOSED-WP8 6 | R-48 and R-51 closed by #718 |
| files ruff lints, whole tree against `src/ tests/` | 728 against 718 on the bare tree | the gap is still 10 (TST-002) |
| every unit's mechanism line | all present, at the same line numbers as at `f1b691f3` | only `docs/PARITY-REPORT.md` below its line 416 moved (+10) |
| the charter's fast guard set with this whole package applied on `6bc3138b` | **449 passed · 2 skipped · 45 xfailed** (about 100 s under Python 3.11.15; `tests/audit` alone: 22 passed — DOC-014's pin and the 21 pre-existing `test_audit_findings.py` tests — and 45 xfailed); `ruff check .` clean; `ruff format --check .` 1,350 files already formatted; the pre-commit guard accepted the commit and refused a probe `.mpp` in the same clone; the allowlist gate printed `allowlist clean` | a validation clone: `README-APPLY.md`'s script verbatim, then the charter §3 checks |

**Re-derived in session 5 (2026-09-26, 03:19–03:20 UTC) in the checkout itself**, on the campaign branch
`claude/busy-noether-5oizoe` at `da213bc3` (session 5's first checkpoint commit, one commit on top of `origin/main` =
`19173728`), with the session's documentation edits uncommitted in the working tree (`git status --short`, at the
run, listed only files under `docs/STATE/`), Python 3.11.15 with the package installed editable. A figure not listed
here was not re-measured in session 5.

| figure | value in session 5 | command |
| --- | --- | --- |
| `origin/main` / the branch head | `19173728c28cc45fc2eddf609d25661dc4fa168c` / `da213bc3c379cfc5c649d1a5926ff8a2116160d1` | `git rev-parse origin/main HEAD` |
| commits on `main` / on the branch | 819 / 820 | `git rev-list --count origin/main` · `git rev-list --count HEAD` |
| version | 1.0.294 | `grep -n '^version' pyproject.toml` |
| highest ADR on disk / ADR files | 0536 (session 5's own; 0535 at the base) / 537 (0000–0536) | `ls docs/adr \| sort \| tail -1` · `ls docs/adr/[0-9][0-9][0-9][0-9]-*.md \| wc -l` |
| tracked files · under `00_REFERENCE_INTAKE/` · `.mpp` / `.xlsx` | 2,260 · 698 · 29 / 91 | `git ls-files \| wc -l` · `git ls-files 00_REFERENCE_INTAKE \| wc -l` · `git ls-files '*.mpp' \| wc -l` · `git ls-files '*.xlsx' \| wc -l` |
| reproducer tests, per module | **56 in 8 modules** — ai 5 · **cpm 8** (new) · cui 4 · doc 16 · **imp 7** (was 5) · met 2 · tst 12 · web 2 | `grep -c "^def test_a0923" tests/audit/test_audit_20260923_*.py` |
| of which marked `xfail(strict=True)` | 55 (doc 15: DOC-014's pin carries no marker); by `raises=`: `AssertionError` 53, `ValueError` 2 | `grep -c 'pytest.mark.xfail' tests/audit/test_audit_20260923_*.py`; the `raises=` split read from each test's decorator with `ast` |
| reproducers, Python 3.11.15 | **1 passed · 55 xfailed** in 59.65 s (no XPASS, no failure) | `python3 -m pytest tests/audit/test_audit_20260923_*.py -q -p no:cacheprovider` |
| the same at the base, before anything (the lead's) | 1 passed · 45 xfailed (Python 3.11.15, 2026-09-25) | the same command at `19173728`, before session 5's modules existed |
| the cpm + imp modules on Python 3.11.15 and 3.13.12 (the lead's teeth run (i)) | "15 xfailed" on both | the lead's record; the full eight-module run on 3.13.12 was not re-run for this report — UNVERIFIED here |
| the stored-value corpus | **44 files: 15 committed goldens (11 gzipped) + 29 tracked intake `.mpp`** — re-derived at write time; **22,105 scheduled activities by two methods** (engine timings, and a raw-XML ElementTree filter Summary≠1, IsNull≠1, Active≠0, UID≠0) — the lead's count, session 5, 2026-09-25, not re-derived for this report; 24 distinct saves; 29 of 29 conversions exit 0 | `find tests/fixtures -name "*.mspdi.xml*" \| wc -l` (15) · `find tests/fixtures -name "*.mspdi.xml.gz" \| wc -l` (11) · `git ls-files '00_REFERENCE_INTAKE/*.mpp' \| wc -l` (29); conversion `java -cp "tools/mpxj/classes:tools/mpxj/lib/*" MpxjToMspdi <in> <out>` under a JVM flock, one output per input path |

**Re-derived in session 6 (2026-09-28) in the checkout itself** at `13b13f38` (read-only commands; when the counts below
were taken the working tree carried the lead's integrated reproducer modules, uncommitted — `git status --porcelain`
listed only `tests/audit/` files). A figure not listed here was not re-measured in session 6; "the lead's" marks a
figure taken from the lead's session record, not re-run for this report.

| figure | value in session 6 | command |
| --- | --- | --- |
| `origin/main` = the checkout's `HEAD` | `13b13f38e7d155c70f19268e3670001066e97ef7` (#721, session 5's package) | `git rev-parse HEAD` |
| commits on `main` | 820 | `git rev-list --count origin/main` |
| version | 1.0.294 | `grep -n '^version' pyproject.toml` |
| highest ADR on disk | 0536 (session 6's own is 0537) | `ls docs/adr \| sort \| tail -1` |
| tracked files at `13b13f38` | 2,260 | `git ls-tree -r --name-only 13b13f38 \| wc -l` |
| `src/` changed since session 5's base | no — empty diff (the lead's, plan Q2) | `git diff --stat 19173728 13b13f38 -- src/` |
| the stored-value corpus | **44 files: 15 committed goldens (11 gzipped) + 29 tracked intake `.mpp`** (the three file counts re-run for this report); **22,105 scheduled activities by two methods** — the engine's timings and a raw-XML ElementTree filter Summary≠1, IsNull≠1, Active≠0, UID≠0 — all 44 files agreeing per file; 29 of 29 OLE2 and rc=0 under the JVM lock (the lead's, plan Q1, rebuilt from scratch in session 6) | `find tests/fixtures -name "*.mspdi.xml*" \| wc -l` (15) · `find tests/fixtures -name "*.mspdi.xml.gz" \| wc -l` (11) · `git ls-files '00_REFERENCE_INTAKE/*.mpp' \| wc -l` (29); conversion `java -cp "tools/mpxj/classes:tools/mpxj/lib/*" MpxjToMspdi <in> <out>` under a JVM flock, one output per input path |
| the intake's MSPDI `.xml`, outside the corpus | 17 tracked `.xml` under `00_REFERENCE_INTAKE/` (re-run); 14 carry the MSPDI namespace in their first 4 KB (a lower bound — the first-4-KB filter under-counted once before, ADR-0536's trap); MinutesPerDay 480 on 13, **600 on 1** (`00_REFERENCE_INTAKE/references/TP2_Bridge_4x10_Calendar.xml`) — the lead's correction to plan Q6 | `git ls-files 00_REFERENCE_INTAKE \| grep -i '\.xml$' \| wc -l`; the namespace and MinutesPerDay census is the lead's |
| SSI Directional Path files | **25 tracked paths** — 14 at the intake root, 11 under `00_REFERENCE_INTAKE/ssi/`; 24 are `.xlsx` workbooks (ZIP magic `504b0304`) and 1 is a JPEG screenshot (`ffd8ffe0`: `ssi/Large Test File Leveled UID_152_Directional_Path_Analysis_2026-7-14.jpg`) — re-run for this report. Of the 24 workbooks, 2 are byte-identical copies of root ones and 3 (`UID_4_…`, "5 Task Test File") match no tracked schedule; the other 19 give 20 schedule comparisons (the F-SSI finder's census; coverage §3b) | `git ls-files \| grep -i Directional_Path \| wc -l` (25) · the same `\| grep -c '^00_REFERENCE_INTAKE/ssi/'` (11) · each file's first four bytes read with `open(f, 'rb').read(4)` |
| SSI goldens | 6 — `ssi_hardfile_24h_uid155`, `ssi_hardfile_uid155`, `ssi_uid145`, `ssi_uid152`, `ssi_uid152_leveled`, `ssi_uid67` | `ls -d tests/fixtures/golden/ssi_*` |
| SSI Drag rows compared | **263** over 8 committed schedule / focus pairs: the served figure equals SSI's on 163, the removal definition on `compute_cpm` on 259 (4 DISPUTED) | the F-DRAG finder's `probe_ssi_drag_diff.py`, re-counted by CPM-016's assembler (session scratch; coverage §3b) |
| reproducers at the base, before anything | 1 passed · 55 xfailed (Python 3.11.15) — the lead's | `python -m pytest tests/audit/test_audit_20260923_*.py -q -p no:cacheprovider` at `13b13f38` |
| reproducer tests after session 6 | **84 in 9 modules** — ai 5 · **cpm 33** (was 8) · cui 4 · **doc 17** (was 16) · **imp 8** (was 7) · met 2 · tst 12 · **ui 1** (new) · web 2; 83 marked `xfail(strict=True)` (doc 16: DOC-014's pin carries no marker); by `raises=`: `AssertionError` 81, `ValueError` 2 — counted in the checkout's working tree at drafting time | `grep -c '^def test_a0923' tests/audit/test_audit_20260923_*.py` · `grep -c 'pytest.mark.xfail' tests/audit/test_audit_20260923_*.py` |
| reproducers after session 6, Python 3.11.15 | **1 passed · 83 xfailed** — "1 passed, 83 xfailed, 1 warning in 217.32s (0:03:37)" (the lead's run on the campaign branch at 7d91926a) | `python3 -m pytest tests/audit/test_audit_20260923_*.py -q -p no:cacheprovider` |
| modules in CI's browser job | 57 with `tests/audit/test_audit_20260923_ui.py` (56 without) — the lead's re-run in a scratch tree | `python3 tools/browser_modules.py \| wc -w` |

**The gate at session 1's base, as the lead measured it in WP0** (not re-run for this report): `ruff check .` clean ·
`ruff format --check .` 1,320 files clean · `mypy src/` strict clean (165 files) · `bandit -q -r src` exit 0 ·
`node --check` per file 64 of 64 · full suite **5,942 passed · 1 failed · 5 skipped · 0 xfailed** in 71:59 (the
failure is the R-32 duplicate in §3.2, since closed upstream; the five skips mask nothing: two
`tests/guards/test_loopback_allowlist.py:309` host strings carrying a port, the empty PENDING parametrization at
`tests/web/test_axis_titles.py:247` and the two documented INCIDENTAL_SVG exemptions at `:268`) · `-m parity`,
CI-scoped: **249 passed · 14 deselected** in 15:51. **The full gate at `f1b691f3` and at `6bc3138b` was not re-run by this
campaign;** the tree's own handoff (`docs/STATE/HANDOFF.md` at `f1b691f3`, a record, not this campaign's measurement)
reports parity 249 of 249 and the full suite 5,979 passed · 1 failed · 5 skipped, the one failure a test helper fixed
in #717's follow-up commit, and #717's final head's eight CI checks read green; at `6bc3138b` the tree's handoff reports
the full suite 6,005 passed · 5 skipped · 0 failed and parity 271 / 271 (again a record, not a measurement here). Statics on the package itself (`ruff check`,
`ruff format --check`) were re-run at validation (the fast-guard row above).

## 5. Operator questions — do not build on an assumed answer

Eleven asks live in `docs/STATE/AUDIT-2026-09-23-OPERATOR-ASKS.md` — ten live, one withdrawn (session 5: fourteen —
thirteen live, one withdrawn; no answer was found in session 5, so every default stands; session 6: fifteen —
fourteen live, one withdrawn; again no answer was found, so every default stands, and ASK-11's was acted on) — each with exact steps,
the artifact expected and the default taken if it is never answered; answer by editing that file or by pasting
answers into the next session's chat.

| ask | question | default |
| --- | --- | --- |
| ASK-01 | keep literal-IP AI endpoints until U01 lands; optionally run `Resolve-DnsName ip6-localhost` on Windows | treat the name form as reachable; fix regardless |
| ASK-02 | the Law-1 policy wording for the approved gateway (CUI-003, CUI-004) | "content leaves only when the approved gateway is armed and acknowledged; classification does not change that"; /launch made conditional |
| ASK-03 | add `claudeMdExcludes` for the two intake `CLAUDE.md` files (TST-013; operator-only settings edit) | not added; CI's air-gap test still catches the CDN directives |
| ASK-04 | **WITHDRAWN (session 2)** — register `.claude/hooks/qc_session_start.sh` or reword `CLAUDE.md:366-367` (TST-003): the non-registration is a documented deliberate decision, so there is nothing to ask | — (U18 carries the one-sentence scope note) |
| ASK-05 | docs say "no count limit; one upload request carries at most 1,000 files" and the page reports a refusal (DOC-002, WEB-001) | yes |
| ASK-06 | reopen EVM2 UID 25 (HELD by ADR-0505) on the gate-lift evidence | keep HELD; a candidate row in the merged queue |
| ASK-07 | fold the campaign's units into the 2026-08-27 register, or keep a separate queue | separate queue citing R-numbers; no rows added |
| ASK-08 | commit these READ-ONLY deliverables (the package applies on `6bc3138b` or later) | not committed; if yes, one session commits them on `claude/polaris2-audit-20260923-s1` with a draft PR |
| ASK-09 | promote `browser` into `check`'s needs (56 modules / 502 tests at `f1b691f3` and at `6bc3138b`) | no change (R-32, the stated blocker, is now closed upstream; the ask stands on its own) |
| ASK-10 | the installed version on the Windows machine, and PowerPoint opening the two exported decks (R-52's residual) | both stay UNVERIFIED |
| ASK-11 | **new (session 2)** — promote A0923-UI-001 (observed by two parties) into the browser census as a committed Chromium-gated reproducer | yes, in the next audit session (WP-UI) — (session 6: acted on; UI-001 is CONFIRMED-DEFERRED with a committed Chromium-gated reproducer) |
| ASK-12 | **new (session 5)** — build a four-task chain in MS Project with "honor constraint dates" ON and a Start / Finish No Later Than date that logic violates; report B's and C's dates (A0923-CPM-009) | keep the engine's behaviour; CPM-009 stays ARTIFACT-GATED, uncounted; no unit |
| ASK-13 | **new (session 5)** — a synthetic project with a `FS+25%` lag, saved as `.mpp` and as XML; report the successor's Start and the XML's `LinkLag` / `LagFormat` (A0923-IMP-008) | keep the importer's reading; IMP-008 stays ARTIFACT-GATED, uncounted; no unit |
| ASK-14 | **new (session 5)** — a synthetic project with a `2d` task Leveling Delay, saved as XML; report the Start and the XML's `LevelingDelay` / `LevelingDelayFormat` (A0923-IMP-009) | keep the engine's behaviour; IMP-009 stays ARTIFACT-GATED, uncounted; no unit |
| ASK-15 | **new (session 6)** — five SSI Directional Path exports on committed non-CUI schedules or one synthetic file: Path Direction = Successors (`Project5_TAMPERED.mpp`, focus UID 67); an all-dependencies run with the two Ignore options OFF and then ON (`Hard_File.mpp`, focus 155; `Large Test File Leveled.mpp`, focus 152); the near-path run of UIDs 1248 / 5538; one driving slack strictly between −1 and 0 working days (a synthetic project); `Hard_File_updated.mpp`, focus 146, with and without the redundant link 95 → 157 (FS0 and FF0) — the F-SSI finder's four ARTIFACT-GATED items and F-LEADS-005 | keep the engine's current behaviour; the five items stay ARTIFACT-GATED, uncounted (F-LEADS-005 unchanged under ADR-0118); CPM-022 keeps its T1 tier as filed; no unit |

## 6. What this report does not claim

- **It is not a fix, and it is not committed.** All three sessions were READ-ONLY; no file in the repository changed, no CI run has seen these files, and the fast guard set in §4 was run in scratch clones only. Nothing here changes a figure the tool produces.
- **Lanes not audited in either session:** SEC, EXP, FOR, PKG and PERF were not probed; the UI time-zone census was not run; the CPM differential census against stored values was not run (session 5: run over the 44-file corpus — "Session 5" above); the CUI hook-bypass battery, the air-gap detector probes and the canary run were not run; IMP round trip and malformed-input fuzzing were not run; the MET four-way agreement table was not built; WEB cache invalidation and concurrency were not probed. Session 2 attacked the 47 session-1 findings; it did not look for new ones (its two leads are by-products). A lane with no retained finding is a statement about the probes that ran, never about the tree.
- **The 44-file stored-value corpus (22,105 activities at ADR-0523) was not rebuilt by this campaign** (JVM lock contention and budget); ADR-0531's own session rebuilt it upstream and reproduced 22,105. No finding here rests on it; rebuilding it is the first step of WP-CPM. (Session 5: rebuilt from scratch — 15 goldens + 29 intake `.mpp`, 22,105 activities by two methods — and the in-corpus classes CPM-001 to CPM-004 were found on it (their reproducers read the committed goldens); WP-CPM is not closed — see "Session 5" above and §7.)
- **Inherited rows were tabulated, not re-proven.** Scout A's 300 inherited rows read 59 still open by evidence, 62 unknown and 179 closed; the 24 rows of the 2026-08-27 register still open at `6bc3138b` are carried unchanged into the plan's merged queue and the eight closed upstream since session 1 are listed there by ADR (R-32's closure verified locally; the other seven read from the register, not re-proven). Their re-proof is WP-INH.
- **The falsification pass tested the 47 findings against eight attacks; it does not prove the tree has no other defect,** and a refuter that found nothing to refute is a statement about those attacks — which is why the three narrowings and the one fix found upstream are recorded as the pass's product.
- **Model substitution.** ADR-0240 names "Fable 5 Ultracode" and "Fable 5 Max"; session 1 ran the lead and every sub-agent on model A, session 2 on model B after the operator's `/model` switch — both verified from the harness's transcript records. Session 3 (the re-base; no finding was re-attacked) ran on model A, the model the operator selected for it. The haiku `worker` agent and the `qc-checker` agent were not used, and no verification was downgraded.
- **Observations only the operator can make stay UNVERIFIED:** CUI-001's reachability on Windows (ASK-01; the refuter established only that the Windows default hosts file is comments-only), PowerPoint and the installed version (ASK-10).
- **Exposure windows are first bad commits on `main`,** not a list of affected deliverables; mapping them to past work products is the operator's (§3.1's note on the version string). They were bisected in session 1 and not re-bisected.
- **No legal standard is asserted.** Authorities are the repository's own contract, public specifications and the reference tools' exports; this is not legal advice.
- **The token-budget ceiling was assumed, not measured** in both sessions (the guardian's readings stayed at or below about 55 % of an assumed 800,000-token wall; session 5: at or below about 60 % of the same assumed wall).
- **The census corrections in §4 (43 MSPDI documents, not 42; 2 segment-less calendars under 24 h, not 1) correct this report's own figures;** session 1's ledger and coverage census still carry the old figures and are not rewritten here — the correction is recorded in the report, the plan (U07, U11) and the ADR.

- **Session 6 (WP-CPM continued, 2026-09-28, base `13b13f38`) — what its additions do not claim:**
  - **The UNVERIFIED leads are not findings.** §3.3's leads 21–27 each rest on one party (an assembler's, a verifier's
    or the lead's observation) with no red, control and class census on record: the 500 on `/api/driving` for an
    inactive target; `/evm`'s unnamed refused file; the test harness's Chromium egress attempt (no schedule content
    implicated; carried to the CUI lane's egress census); ADR-0505's invariant against CPM-027's fix sketch; the
    777 → 783 tightening under CPM-022's fix; DCMA-12's duration-only injection (needs an Acumen per-file oracle); the
    "Unsatisfied date constraints" panel's "✓ clear" on a violated Must Start On. None is counted.
  - **The ARTIFACT-GATED items are not findings.** F-LEADS-005 (L-R3; an SSI export of `Hard_File_updated.mpp` with one
    added redundant link would settle it — ASK-15 (E)); the F-SSI finder's four — SSI's Path Direction = Successors output, the SSI
    options of the all-dependencies runs (which decides whether CPM-022 is a T1 engine-versus-SSI mismatch or a T2
    mislabel; it stays T1 as filed until then), near-path mode's Driving Slack for multi-route rows (LTF UIDs 1248 / 5538:
    472.60 / 270.46 d against 22.025 / 171.0 d in SSI's own all-dependencies run), and SSI's display of a driving slack
    strictly between −1 and 0 working days — ASK-15 (A)–(D); the F-META2 finder's two — whether SSI's add-on traces
    through summary-task links (CPM-032's SSI side) and MS Project's own stored float for CPM-033's and CPM-034's exact
    shapes (no committed save carries either; CPM-028's case B likewise rests on hand arithmetic and ADR-0510). F-EDGE2's
    cells with no sound oracle are UNVERIFIED, not filed, each with its settling MS Project run named in the ledger: a
    successor pulled before the project start by a lead or an SF link, an SNET before the project start, a Deadline on
    a summary, total slack under HonorConstraints=0, and the lagged-SF role spelling into a 24-hour task.
  - **Eleven of the 28 new classes are latent** — no served figure moves on a committed file today: CPM-013, CPM-014,
    CPM-015, CPM-020, CPM-025, CPM-026, CPM-028, CPM-030, CPM-031, CPM-032, CPM-033; each is proven by its reproducer on
    the inputs its ledger block names (CPM-026's engine field is wrong on 2,237 driving pairs of 14 committed files, but
    no served surface prints it while the source drives). CPM-010 is latent on the served pages (its committed witness is
    engine-level, on a pair served only in reverse chronology — the lead adopted both verifiers' reading over the
    finder's "live"); CPM-018 is latent on the 44-file corpus and live on a committed file (the TP2 4x10 MSPDI, tracked in
    `tests/fixtures/test_projects/` and in the intake); CPM-034's float leg
    is latent while its 24 late walls are in the corpus. A latent class says what an operator file of that shape would
    show; it says nothing about how often such files occur.
  - **WP-CPM is not closed.** The saturation rule is still unmet — every session-6 family produced candidates — and a
    third round of probe families is owed; the list of what was not probed is in "Session 6" above.
  - **The reproducer run after session 6** is the lead's measurement on the campaign branch at 7d91926a ("1 passed,
    83 xfailed", Python 3.11.15); UI-001's reproducer has no Python 3.13 run (no playwright under 3.13; CI's
    browser job is 3.11-only) and its first bad commit was not bisected.
  - **Exposure windows** for the session-6 classes are the assemblers' bisections on `main` (a separate worktree each),
    not re-bisected by the lead; the 24-hour, elapsed and per-leg windows are stated per row in §3.1.
  - **The corpus is a population choice** (the lead's correction to plan Q6): the 44 files leave out the intake's MSPDI
    `.xml`, and a class latent on the corpus can be live in the committed tree (CPM-018).
- **The session-6 blast runs were made in scratch roots.** `test_a0923_doc_013` fails identically on both sides in a
  scratch root without `.git` (environmental, not a fix effect — the lead's record); CPM-022's blast ran 87 Chromium
  tests under `suite.lock` only, not `jvm.lock` (nothing failed).

## 7. Yield per lane

Population = what the lane's probes covered; classes = retained classes after the falsification pass (session 1's
count in brackets where it differs); instances = the measured instance census of those classes (one finding per
class, never one per instance); session 2 = the refuter verdicts for the lane.
Session 5 adds its own CPM row below the session-1 one and extends the IMP row; in both, the 'session 2' column
carries session 5's verification instead (a fresh-context verifier plus the lead's re-run).
Session 6 adds its own CPM row below session 5's and a UI row below the session-1 one; again the 'session 2'
column carries the session's own verification. IMP-010 and DOC-017, found by the same CPM finders, are counted in
their home lanes (IMP 8, DOC 17 — §1) and named in the session-6 CPM row.

| lane | population | method | classes | session 2 | instances | not done, and why |
| --- | --- | --- | ---: | --- | --- | --- |
| INH | 300 inherited rows of the prior ledgers and the 2026-08-27 register (Scout A); 158 unique carried-forward items from HANDOFF, HANDOFF-ARCHIVE, NEXT-SESSION-PROMPT and 55 ADRs (Scout C); 14 leads SA-L01..L14; the charter's author-observed leads (a)–(e) | tabulation by grep and reading; each lead routed to its home lane | 0 of its own (its leads fed MET-001 via SA-L01, IMP-002 via SA-L02, IMP-004 via SA-L07, the AI gate probes via SA-L05, and DOC-001, TST-002, CUI-003, TST-013 and TST-012 via the charter's leads (a)–(e)) | — (six of the 32 open register rows closed upstream between the session-1 and session-2 bases; two more, R-48 and R-51, before session 3) | 59 still open by evidence, 62 unknown, 179 closed | per-row re-proof of the 59 + 62, of the 13 unprobed leads and of the two refuter leads — budget (WP-INH) |
| CPM | the CPM and MET finder's engine hypotheses F2-H1 (EVM2 UID 25), F2-H3 (LevelingDelay rounding) and F2-H4 (the driving-slack floor), and the record claim F2-H1b | inline and golden-file probes with in-memory patch controls | 0 (the record defect TST-011 sits in TST) | — | — | the 44-file corpus rebuild, the differential census against stored values, the metamorphic relations and the edge matrix — JVM lock contention and budget (WP-CPM) |
| CPM (session 5, WP-CPM) | the 44-file stored-value corpus rebuilt from scratch (15 committed goldens + 29 tracked intake `.mpp`; 22,105 scheduled activities by two methods; 24 distinct saves), field by field — Start, Finish, LateStart, LateFinish, TotalSlack, FreeSlack, Critical — and the project finish; the served pages and APIs that print the CPM finish; an AST census of the `offset_to_datetime` / `offset_to_start_datetime` / `span_start_datetime` call sites outside `cpm.py`; five metamorphic relations over the corpus (R1 and R4 132 runs each; R3 26,301 redundant links per type); the links / lags / constraints and the calendars / progress / special-task edge matrices | MS Project's stored values read from the raw MSPDI with ElementTree against `compute_cpm(parse_mspdi_text(...))`; every non-exact class mapped to its register row or ADR before it could be a candidate (F-RES; plan assumption P7 fell); metamorphic relations justified from an authority (F-META); hand-built inputs with hand arithmetic, MPXJ, the file's stored values, Microsoft's schema and Acumen Fuse / SSI exports as oracles (F-EDGE-L, F-EDGE-C); TestClient and real Chromium renders under TZ UTC and America/New_York on Python 3.11 and 3.13 | 8 (CPM-001 … CPM-008) | — (session 5: 8 CONFIRMED-DEFERRED, each by a fresh-context verifier — two for CPM-001 — and the lead's re-run; CPM-009 ARTIFACT-GATED; 0 REFUTED) | CPM-001: 6 of 44 corpus files (2 source schedules), 22 finish call sites plus 10 per-task sites, and 455 activities whose early-finish wall differs from the axis rendering (on 395 the wall is MS Project's stored Finish and the rendering is not); CPM-002: 10 of 44 corpus files, witnessing UIDs 7262, 7265 and 5376 on the Large_Test_File saves and 5376 on the LTF2 / SRA saves; CPM-003: UID 5314 in 9 files; CPM-004: 4 witnesses (UID 398 on Hard_File and Hard_File_updated, UIDs 188 and 385 on Hard_File_updated3); CPM-005, CPM-006 and CPM-007: 0 committed instances (latent); CPM-008: 0 of 5,139 committed summaries carry logic (latent) | `driving_path.py`, `path_trace.py`, `float_analysis.py`, `path_counterfactual.py`, `drag.py` and `month_axis.py` beyond what the census and the time-zone sweep touched; CPM-005's backward-pass mirror; a second round of probe families — the charter's saturation rule (two consecutive families with no new CANDIDATE) is NOT met, since every family produced candidates; lead L-CPM-a (§3.3, lead 16) — budget; WP-CPM continues in the next CPM session |
| CPM (session 6, WP-CPM continued) | the six modules session 5 left — `driving_path.py`, `path_trace.py`, `float_analysis.py`, `path_counterfactual.py`, `drag.py`, `month_axis.py` — and their shared base `driving_slack.py`; the 44-file corpus rebuilt again (22,105 activities, two methods); every tracked SSI Directional Path file (25 paths: 24 workbooks, 20 schedule comparisons) and the 6 SSI goldens; the 263 SSI Drag rows of 8 committed schedule / focus pairs; the 27 committed version pairs and constructed cuts on the corpus (214 unstarted duration cuts, 92 link deletions, 29 constraint drops, 5 started cuts); a second-round edge matrix (24 hand-built cells and a 68-route sweep per cell); second-round metamorphic relations R6–R14 and a TF ≥ 0 invariant (88 + 88 corpus runs; 4 hand-built families × 1,500 seeds, 119,541 activity-runs); the five carried leads | SSI's own exports read with the std-lib reader against `compute_driving_slack` / `compute_drag`; the removal definition on `compute_cpm` as drag's oracle; constructed ground truth (revert(apply(X)) == X); hand arithmetic, Microsoft's documentation and MS Project's stored values, MPXJ 16.2.0's scheduler as an alternative witness only; every relation quoted from an authority before it ran; TestClient renders; claim-only verifiers P1–P8, one assembler per claim, the lead's teeth on Python 3.11.15 and 3.13.12 | 25 (CPM-010 … CPM-034); the same finders also found IMP-010 (IMP) and DOC-017 (DOC) | — (session 6: 27 REPRODUCED by claim-only verifiers — a second, P8, for CPM-010 / 016 / 018 / 026 — and 1 REFUTED as an error → HELD, F-EDGE2-002; the lead's teeth on every class; F-LEADS-005 ARTIFACT-GATED, not sent) | CPM-016: 89 of the 263 SSI Drag rows; CPM-017: 7 of them (served ≠ SSI on 8 elapsed / 24-hour rows by its assembler's re-count, the 8th one of the 4 DISPUTED); CPM-019: 10 of 76 rows on LTF focus 152 at "≤ 0 d", 124 of 1,013 displayed drag rows on 13 of 44 files; CPM-021: 2,095 of 3,816 targets on 44 of 44 files (Project5 target 67 on the golden); CPM-018: 1 committed file (the TP2 4x10 MSPDI, in two tracked copies), latent on the corpus; CPM-022: 25 of 26 fully-dated multi-calendar files, 542 engine rows / 185 served rows; CPM-023: 81 (pair, row) instances on 4 of 44 files; CPM-024: 2 of 12 call sites, on Project2 and Project5 summary targets; CPM-011: 112 (leaver, pair) instances over 74 of 268 pairs; CPM-012: 5 of the 14 committed pairs (of 27) where the leaver counterfactual returns None; CPM-027: 32 of 38 start-constraint-bound milestones on 6 files; CPM-029: UID 5307 on 5 of 44 files; CPM-034: 24 late walls on the Hard_File family (float latent); IMP-010: 134 overrun records in 24 of 44 files (the figures move on the 11 LTF-family files); CPM-010: served-latent; CPM-013, 014, 015, 020, 025, 026, 028, 030, 031, 032, 033: 0 committed instances (latent) | R8 on a reflection-symmetric non-continuous week; the wall-path variants of CPM-030 / 031; CPM-034's and CPM-032's twin sites; drag beyond one focus per file; SSI's Successors, near-path and parallel-path outputs (no tracked export — ASK-15); /driving-path family B; MS Project's stored float for CPM-028 / 033 / 034's shapes — budget, or no oracle in the tree; the saturation rule is still NOT met (every family produced candidates) — a third round of probe families in the next CPM session |
| MET | the margin dashboard (engine, `/margin`, exports; F2-H5, F2-H5b) and the two float surfaces of `/analysis` (F2-H2, F2-H2b) | engine and rendered-page probes; hand-computed same-basis oracle; Acumen's per-activity float | 2 | 2 NOT-REFUTED (R04) | MET-001: 2 mechanisms (erosion fit, carry-forward), their render inheritors and the false `/margin` lede; MET-002: 3 of 5 pressure rows on Large_Test_File2, 189 of 998 incomplete activities differing at whole-day resolution, plus `scatter.js` | the four-way agreement table, SRA determinism, populations and N/A-versus-0 census — budget (WP-MET) |
| FOR | — | — | 0 | — | — | not probed — budget (WP-FOR) |
| IMP | 5 finder hypotheses over the MSPDI, XER and xlsx readers; 43 committed MSPDI (all UTF-8; session 1 counted 42); 1 committed XER (no CALENDAR table); the 29 intake `.mpp` converted once, under the JVM lock, for the calendar census (1,473 calendars, refuter R03); session 5 (WP-CPM's F-EDGE-L and F-EDGE-C finders): the link-lag and constraint reads of the MSPDI importer over the 72 MSPDI documents (34,674 LagFormat elements, all format 7), the task and booking LevelingDelayFormat reads, and the ALAP collapse | inline inputs; MPXJ 16.2.0 and hand arithmetic as oracles; the file's own stored dates; Oracle's XER data map; session 5: hand-built MSPDI with hand arithmetic, Microsoft's MSPDI schema pages and MPXJ 16.2.0's writer and reader as oracles | 7 (5 + 2 in session 5) | 4 NOT-REFUTED, IMP-002 NARROWED (population) (R03, R04); session 5: IMP-006 and IMP-007 CONFIRMED-DEFERRED (verifier P3 + the lead's re-run); IMP-008 and IMP-009 ARTIFACT-GATED, not counted (verifier P5; ASK-13, ASK-14) | IMP-001: 2 import routes (596,068 fully `r`-less rows in the corpus); IMP-002: 1 committed synthetic fixture with the shape, 0 shipped numbers moved; IMP-003: 0 committed files; IMP-004: 2 entry points plus the cp1252-under-UTF-8 sibling; IMP-005: 2 routes; IMP-006: 0 elapsed LagFormats in the 72 committed MSPDI documents (latent); IMP-007: 0 ALAP tasks in any committed MS Project save (latent) | round trip, the two-path MPXJ-versus-MSPDI comparison, malformed-input fuzz and resource limits — budget (WP-IMP); session 5 left the percent-lag unit (IMP-008) and the working-day task delay (IMP-009) ARTIFACT-GATED — only MS Project can settle them |
| EXP | — | — | 0 | — | — | not probed — budget (WP-EXP) |
| AI | the figure gates (strict and annotate Ask on two routes, narrative and briefing reattach, `/api/translate`) against scripted adversarial model output; 1,212 non-decimal numeric code points; 9 dash code points; the 28 listed accusation terms | `NullBackend` and scripted fake backends through the injectable opener; a network kill switch; nothing left the container | 5 | 5 NOT-REFUTED (R01) | AI-001: 2 gate sites on 2 routes; AI-002: 9 dash code points plus the 'DCMA-14' seed (and 'ADR-0108' as a −108 operand); AI-003: 1,212 code points plus 6 invisible separators; AI-004: 20 of 20 glued facts across 16 fixtures; AI-005: 27 of 28 listed terms plus 1 route | prompt injection through schedule content (no listed work package owns it yet) and model output rendered as HTML (WP-SEC's hostile-fixture census) |
| CUI | 6 finder hypotheses on egress, locality claims and the transport; every locality sentence in the user-facing documents | private network namespace with the real resolver; in-process spies; 8 AI states rendered; the platform hosts files read from public references | 4 | 4 NOT-REFUTED (R02) | CUI-001: 2 name forms × 2 backends; CUI-002: 3 sites and the follow set 301/302/303(/307/308); CUI-003: 12 statements in 6 documents plus 1 label; CUI-004: 1 page, 8 of 8 states | the hook-bypass battery, the air-gap detector probes, the canary run and the egress-population census — budget; no work package in the lead's list owns them yet (the next audit session's plan must assign them) |
| SEC | — | — | 0 | — | — | not probed — budget (WP-SEC) |
| WEB | `POST /upload`'s multipart limit; the endpoint validator's callers | in-process ASGI app; Chromium pick-and-drop by the verifier; the declared floor's source | 2 | 2 NOT-REFUTED (R03) | WEB-001: 1 route and 1 client script (one fetch, no chunking; the cap at the declared floor); WEB-002: 2 routes, the app factory and the launcher, plus 1 sibling route (`/language`) | cache invalidation, two tabs, eviction — budget (WP-WEB) |
| UI | the overflow of four pages at 1440 px | Chromium geometry (two parties) | 0 | — (UI-001 re-observed by R08 during DOC-016's A7) | UI-001 CANDIDATE: `/settings` 1877 / 1641 px, twice observed | the time-zone census (New York against UTC), the localStorage validation census and UI-001's committed reproducer — budget (WP-UI, ASK-11) |
| UI (session 6) | every GET route of `create_app(SessionState())` answering 200 text/html with TP4 v1..v5 loaded and target UID 26 (35 routes) × 4 themes = 140 page-states at 1440 × 900 | Chromium geometry (`document.scrollingElement.scrollWidth` against `innerWidth` 1440); each overflowing state attributed by `display:none` experiments; a shadow fix of four files flips the committed reproducer to strict XPASS | 1 (UI-001) | — (session 6: its assembler, fresh context, on top of session 1's finder and session 2's refuter R08; the lead's re-run of teeth (i)–(iii)) | UI-001: 11 of 140 states on 4 routes — /settings in 4 themes, /compare in 4, /trend in 2, /mission in 1 — from 4 mechanisms | the time-zone census and the localStorage validation census (still not run); UI-001's first bad commit (not bisected) and its Python 3.13 run (no playwright under 3.13) — budget / environment |
| TST | the skills, agents, CLAUDE.md process text and guards against the files they describe; the register guard; the nested `CLAUDE.md` loading | each claim executed (node, ruff, the real hook in a scratch repository, the workflow files, a rendered page; the nested CLAUDE.md load executed in the harness by R11) | 12 [13] | 12 NOT-REFUTED, TST-003 NARROWED then WITHDRAWN (R09, R10, R11) | 28 across the 12 classes (2+2+2+4+2+3+2+3+3 from the DOC sweep; TST-011 1; TST-012 2; TST-013 2); the withdrawn TST-003 leaves one sentence as U18's scope note | sampled mutation testing of engine and guard hot paths and the CI shell-settings review — budget; no listed work package owns them yet |
| PKG | — | — | 0 | — | — | not probed; the installed version is ASK-10 (WP-PKG) |
| DOC | 468 present-tense claims in 25 documents (the finder's claims table): 364 TRUE, 82 FALSE, 22 not checkable here | each claim checked by command or render and batched by document into classes; every document re-read by eye in session 2 | 16 (15 open; DOC-014 fixed upstream) | 15 NOT-REFUTED, DOC-004 NARROWED 6 → 5; DOC-014 NOT-REFUTED at the base, FIXED-UPSTREAM at `f1b691f3` (R05–R08) | 56 across the 16 classes (session 1's 57 less DOC-004's dropped `:17`); the verifiers narrowed DOC-004 to 6 and DOC-015 to 1, the refuter DOC-004 to 5 | in-app help text (`web/help.py`) and ADR decisions in force beyond the 55 ADRs Scout C read — budget; no listed work package owns them yet |
| PERF | — | — | 0 | — | — | not probed — budget (WP-PERF) |
| CPM (session 7, WP-CPM round 3) | ADR-0251's family B (`/driving-path`, `/evolution`, their exports and `_optioned_versions`), the "Separate parallel paths" decomposition and the two session-6 route leads; every served surface on 420 / 480 / 600 / 1440-minute days (281 URLs per day length, every GET route from `create_app`, exports parsed) plus the committed TP2 (600) and the Hard_File_updated3 golden; the calendar arithmetic (`cpm.py` converters and wall helpers, `model/calendar.py`) under a 14-property seeded battery on synthetic and real calendars; session 6's unrun designs (R8 duality on a reflection-symmetric week, the wall-path variants of CPM-030 / 031, the twin sites of CPM-032 / 034, the lagged SF into a 24-hour task); the Save `.json` round trip on 76 files / 22,992 activities by model, figure and served page | hand arithmetic written out, Microsoft Learn (MinutesPerDay, DurationFormat, PROJ_OPT_*, Total Slack; retrieved 2026-09-29), the files' own declared fields, two committed Fuse exports, the code's own contracts (docstrings, ADR-0251, banners, tooltips), an engine-independent brute-force oracle for the calendar battery, MPXJ 16.2.0 as an alternative witness only; claim-only verifiers P1–P6 (P6 a second verifier), the lead's re-run of every red, one assembler per class, the lead's teeth on 3.11.15 and 3.13.12 | 13 (CPM-035 … CPM-047); the same finders also found IMP-011 (IMP), UI-002 (UI), EXP-001 (EXP), WEB-003 / 004 (WEB) | — (session 7: 18 REPRODUCED by claim-only verifiers, 0 REFUTED; F-CALG-002 DUPLICATE-OF CPM-006; LD-A REFUTED as a lead) | CPM-042: 15 of 1,142,988 served corpus fields (two Fuse exports disagree); CPM-036: the drawn set moves on 0 / 44 files where the re-solved set differs on 24; CPM-038: inert on 44 / 44 (the constraints move 25 / 44); CPM-039: 23 of 49 traces over-split, 18 / 44 files at a finish target; CPM-040: Project5 target 67 under any reducing filter (32 vs 18 rows; 43 vs 29); CPM-041: 0 of 71 committed MSPDI mismatch (latent); CPM-035: one committed fixture (`commercial_construction.xml` UID 5), 0 corpus inactive tasks; CPM-043: 0 triggers in 12,566 walker calls; CPM-044 / 046 / 047: 1 / 11 / 11 corpus links of the shape, none binding (latent); CPM-045: 0 committed files with summary logic; IMP-011: 0 committed JSON; UI-002: 79,140 custom durations, all on 480-minute files; EXP-001: the only committed payload's threshold is 0; WEB-003: 0 refused corpus files; WEB-004: 0 of 106 tracked names outside Latin-1 | the CPM-034 start-role siblings at `cpm.py:2941` / `:3153` / `:2563`; a browser render of the parallel-path output, the band and the tooltips (P6 rendered the branch headers); SSI's own parallel-path semantics (ASK-16); MS Project's rendering of a declared / derived day mismatch (ASK-17) and of the four wall-path shapes (ASK-18); `/mission`'s discarded skipped list; POST routes under a non-480 day; a 7-day 24-hour project calendar; a non-8-hour XER; WEB-004's ~40 export siblings; a full-suite run (CI's); the saturation rule is still NOT met — every family produced a candidate |
| CPM (session 8, WP-CPM round 4) | the 36 project-header options over the 44 corpus files and the task-level modes (F-MODE: one hand MSPDI per option; the importer reads 8 elements and none of the scheduling options; every option at its default on 44 / 44); every `_offset_to_wall` call in `engine/cpm.py` (F-ROLE: 22 sites by AST, a hand network per uncovered site with a forward-pass bisection as the oracle); a 7 × 24 project calendar and a shift ending at 24:00 (F-24X7: 4 hand networks / 74 rows; 111 GET routes, 185 URLs per file, 113 surfaces × 2 files, plus 57 URLs after two versions and four POST states); session 7's four UNVERIFIED leads (F-LEADS2) | Microsoft Learn's element / property definitions (via the connector; the support.microsoft.com rule pages egress-blocked) + hand arithmetic written out; the engine's own contracts (ADR-0034, ADR-0513, ADR-0150 / 0199, cpm.py:1403); the class-boundary rule against every retained class; claim-only verifiers (six packets, a second verifier for the lead-observation classes); the lead's re-run of every red; assemblers; the lead's teeth on fresh trees on 3.11.15 and 3.13.12 | 5 new: CPM-048, CPM-049 (T1 latent), CPM-050, CPM-051 (T2 latent), WEB-005 (T4 latent) | — (reproduced at `78e20308`) | 9 instance extensions (CPM-034 + 2 sites, IMP-002 + 1 consumer, CPM-040 + the crash leg and the shipped demo, WEB-003 + `/mission`, WEB-004 = 7 sites, CPM-037 + the volatility export, IMP-007, CPM-018, MET-002); 2 leads refuted; the engine exact on 74 hand rows | the R8 battery extended to progress / leveling / constraints (budget); MPXJ witnesses (the base suite held the JVM); MS Project's own output for the option shapes (ASK-19); a browser render of the 7 × 24 surfaces; the home dashboard's SOURCE chip and `/export/{fmt}/mission`; the manual-task shapes not run (oracle-gated). **WP-CPM CLOSED on the evidence** — two consecutive new families with no new class under the pre-set rule; the stricter reading recorded |
