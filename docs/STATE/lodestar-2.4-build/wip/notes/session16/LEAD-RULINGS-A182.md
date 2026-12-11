# LEAD-RULINGS-A182 — session 16 (lead A182, Fable 5.2), 2026-12-11 UTC (2026-12-10 evening ET). Wins over every brief of this session.
(A176 … A181's rulings R-1 … R-100 stand except where this says otherwise. Times are UTC, each taken from `date -u`.)

## R-101 (00:01Z) — session 16's ground: what the new container holds, and what no agent may claim
- MEASURED at the start (`get_session`, before the operator's `/autocompact 1m`): `context_usage.max_tokens` 1,000,000 — ADR-0567's
  repo entry WON (its UNVERIFIED item is settled: yes). After the command: threshold 901,600, effective_window 980,000, source "settings".
- main a6e81648: CI #2231 completed/success (read through the API ~23:54Z). #738 was "dirty" against main from 18:49Z, so GitHub made
  NO pull_request run for any head after 1bd831ae; CI #2230 on 1bd831ae: every job green except "lodestar on Python 3.10
  (macos-latest)", cancelled by GitHub with no step run and no runner — so `check` was skipped. The lead merged main into #738
  (0f800349; one conflict, LESSONS-LEARNED: both sides kept, newest first; state-docs tests 24 passed) (committed 23:56Z) and pushed it right after.
- THE LANE TREES were re-made by the lead from `session15/wip/*.patch` (each applied clean with `git apply --index` at the head it
  was cut from: SPL e0a0c215, LS 1bd831ae, LX 2c32671f — the same CODE as b8ac3528 and as #738's new head).
- GONE with A181's container: every agent's scratch (probes, mutant copies, logs) and THE OPERATOR'S OWN FILE. RULED: a
  re-verifier re-creates a predecessor's mutant from its DESCRIPTION (notes / JSON) and says so; one that cannot be re-created
  is listed "NOT RE-RUN" — never counted red. Every probe on the operator's file is UNVERIFIED in this session until the lead
  writes here that the file is back (the operator is asked for it); the committed twin
  `00_REFERENCE_INTAKE/mpp/Large_Test_File.mpp` (no Flag13 / Text4 mapping) is what an agent runs meanwhile.

## R-102 (00:01Z) — C', the R-99 fixer's own narrowing of "a calendar shape it does not read": CONFIRMED as a NAMED LIMIT, and attacked
- What the stopped fixer recorded (`notes/SPL-FIX1.md`; testimony until re-run): R-99 (iii)'s withhold (`SEGMENTS_HOURS_UNREAD`) is
  applied only where an unread calendar shape could ADD working time on a boundary date (a WORKING recurring exception, a working
  exception past the reader's cap, a WorkWeek period, unstated or bad times, disagreeing entries, no calendar XML). An unread
  NON-working recurrence (a yearly holiday) is NOT a withhold: its first cut withheld 122 tasks of the reference file for a
  Christmas recurrence that touched none of their holes.
- RULED: confirmed, for the stated reason and with its direction written down. An unread non-working recurrence can only make the
  reader see working time the file does not have: it can find a stop MPXJ would not (the bar is then UNSHADED — no false "work
  done" is drawn), never hide one. That is the SAME named limit R-83 L1 already accepted for the dates strictly between ("a
  calendar with recurring exceptions the reader does not read could flip a verdict"), in the same direction. The ADR and the
  README name it (stage F). It is NOT waved through: (a) the re-verifier and the second verifier each BUILD the case (a hole whose
  boundary day is an unread recurring holiday) and show which way the verdict moves, on both the boundary rule and the
  strictly-between rule; (b) each hunts the opposite direction — ANY calendar shape the reader does not read that could ADD
  working time and is not withheld (a survivor there is a PRODUCT finding: shading across a stop); (c) the page's sentence for
  such a bar ("the file records that work on them stopped…") is then not the file's own record but LODESTAR's reading — the
  second verifier says whether any committed file reaches it (the regenerated table against the reader: 0 differences means no).
- R-99 (i)'s "the diff of the table is listed task by task": the fixer's return carries it (the notes say: only the Hard_File
  family — 187 in four files, 269 in Hard_File_updated2); the lead reads the table's diff at carry-in.

## R-103 (00:01Z) — lane S: a record with NO marking at all is CUI too (R-98's reason reaches it); the second verifier measures first
- The fixer's NOTE (LS-FIX1-RETURN, repeated by LS-RV1): "a JSON record with NO marking key still keeps the session's marking
  (R-98 says 'present'; no writer omits the key)".
- RULED: R-98's reason is "a marking the reader cannot read is CUI — the safe direction, LAW 1's default". An absent marking is
  the plainest case of one the reader cannot read; and an export made before the marking switch existed was a CUI export by
  definition. So: a record that carries lists and NO marking restores as CUI, applied and SAID in the restore's sentence, on
  every door (the JSON record, the workbook form route, the PPTX and PDF carriers). QC-1 FIRST — the second verifier MEASURES
  before anything is changed: (a) through each real door, what a record with the key removed does today; (b) by reading the
  writers of every RELEASED LODESTAR (`git log` / `git show` of `reports/session_payload.py` and its ancestors at the 2.2.0, 2.2.1,
  2.2.2, 2.3.x and 2.4.0 release commits) whether a real export without the key can exist, and what it was (CUI by construction?).
  If (a) shows an Unclassified session keeping "Unclassified" over such a record, that is a PRODUCT finding (LAW 1) for the
  fixer: red first, the smallest fix. If a CURRENT writer can legitimately write a record with no marking that is NOT CUI, STOP
  for the lead instead (the premise fell).
- STILL THE OPERATOR'S (unanswered; asked again in chat as one yes / no line): may a restored file ever LOWER the session's
  marking? Until answered nothing is built for it (only the silent banner was fixed, R-89).

## R-104 (00:01Z) — the POLARIS hotfix for R-100's LAW 1 finding on main: its own chain, its own worktree, its own pull request
- Worktree `/tmp/claude-0/s/194192913051/scratchpad/build/wt/HOT` (detached at origin/main a6e81648); outputs `/tmp/claude-0/s/194192913051/scratchpad/build/hot/`. NOT #738: the lead carries the finished change
  onto this session's own branch `claude/gallant-carson-8qzjsc` (at main) and opens a draft pull request from it, like #757.
- SHAPE (QC-3: no build before the design has survived its attack and the lead has ruled): (1) MEASURE the defect again on
  main's own tree in the REAL print dialog (red first), then DESIGN the smallest true remedy from measured candidates;
  (2) an attacker refutes the design's premises by executed probes and re-measures; (3) fold to v2 with the rulings the lead
  must make. Designer and attacker: Opus high (ADR-0564). Then the lead rules, and ONLY then: builder Opus high, a Fable first
  verifier, a Fable second verifier (LAW 1), fix and re-verify after each.
- WHAT THE REMEDY MUST HOLD (the lead's acceptance lines; the design may not trade any away without a ruling): in Chromium's real
  dialog EVERY physical sheet of every POLARIS page carries the session's marking at Margins Default, None, Minimum and Custom,
  on every paper and scale measured, portrait and landscape, with "Background graphics" OFF and with "Headers and footers" on
  or off; no content row is covered by a marking; ADR-0566's guard still prints ONE marked sheet in a browser that cannot mark
  every sheet, and with scripting off; POLARIS²'s and the One-Pager deck's own print rules still hold; nothing of a schedule
  is added to any sheet; the CSP stays as it is. And the TEST: a witness that is RED on main and that CI can run — if only the
  full, headed browser shows the defect, the design says exactly how CI runs it, or proves by measurement that a cheaper
  route is a faithful witness of the dialog (never asserts it).
- MERGE-AHEAD (the lesson of 2026-12-09): before the hotfix is called ready, it is trial-merged into #738's head in a scratch
  copy and the build's own pages (LODESTAR's deck and studio) are printed under it.

## R-105 (00:22Z) — THE OPERATOR on question 3, 2026-12-10 ~7:15 PM ET: a restore may RAISE the session's marking, NEVER lower it
- Asked (the lead's message of ~00:07Z): "May a restored file ever LOWER the session's marking (CUI down to Unclassified)?
  (Default if silent: NEVER — a restore may only raise it. That's also my recommendation.)" Answer, verbatim:
  "3.  Do whatever you recommend". The recommendation was NEVER; so it is ruled: NEVER.
- OWED in 2.5.0 (LAW 1, lane S, item 8 — for the FIXER after the second verifier; the lane brief is amended):
  wherever a record's marking is applied to a session (find every such site by name; the lane's notes say
  reports/session_payload.py's restore path, reached by BOTH programs' restore routes), a record that says "unclassified"
  restored into a CUI session LEAVES THE SESSION CUI, and the restore's sentence SAYS so on both routes (the scripted toast and
  the no-script banner, escaped): default words, the operator's to change at close-out — "This file was saved as Unclassified.
  The session stays marked CUI; use the marking switch if this session should be Unclassified." The analyst's own switch is
  untouched: only a FILE can no longer lower the marking. A CUI record (or an unreadable or absent marking, R-98 / R-103) still
  raises an Unclassified session, as built. Red first through every door (the JSON record, the workbook form route scripted and
  with JavaScript off, the PPTX and PDF carriers, Compare's two slots); every existing test that pinned a LOWERING restore moves
  BY NAME with its reason (listed in pins_moved; the lead reads each). Mutants in copies, each red BY NAME: the rule removed;
  the rule applied to one door only; the sentence dropped; the rule also blocking a RAISE.
- NAMED CONSEQUENCES (the ADR says them, stage F): (a) the shared restore path serves the PRODUCT's One-Pager too — the fixer
  lists every route of either program that reaches the change and what each did before and does after; if the product's own
  session cannot be Unclassified at all (lane S's second verifier read: "POLARIS²'s session has no unclassified attribute"),
  say so with the evidence; (b) "export Unclassified, switch the session to CUI, restore" no longer returns to Unclassified —
  a round trip is exact only within one marking; README sentence owed.

## R-106 (00:22Z) — the Fable budget: the operator's meter is at 86 % (their words, ~7:15 PM ET: "Fable is at 86%"); it resets 2026-12-17 05:00Z
- RULED (ADR-0564: "while Fable's weekly limit allows"; the operator's standing word of 2026-12-05: "plenty of headroom as long
  as we use other models so plan accordingly"): from now Fable runs ONLY (1) the three second verifiers of the fix round's
  LAW 1 / NUMBERS lanes — LS-V2 and LX-V2 (in flight since 00:03Z) and SPL-V2 (queued behind the R-99 fix and its re-verify) —
  and (2) the lead, until the operator switches this session to Opus 5.5 (recommended to them now: a spent Fable limit would
  then kill only Fable agents, and an Opus lead can re-launch them on Opus). Every other agent is Opus (builders, fixers,
  re-verifiers, designers, attackers) or Sonnet (chores).
- The POLARIS hotfix's verifiers and lane P's, lane R's and DD's: decided when each is launched, on the operator's number at
  that time. Default if the meter is above 92 %: Opus for both verifiers, and the ADR and the hand-off say in words which
  LAW 1 / NUMBERS checks ran on Opus only (ADR-0564's n = 1 replay is the named risk).
- LS-V2 is NOT stopped to take R-105 in (it had already measured R-103 and read CPython's sources when the answer came):
  R-105's item goes to its fixer and is re-verified by Opus with mutants through every door. NAMED: that item gets no Fable
  pass of its own; its failure mode is today's behaviour (a file may lower the marking), never a new under-marking.

## R-107 (00:29Z) — the lead is Opus 5.5 from ~00:28Z (the operator typed `/model claude-opus-5-5` on the lead's recommendation, R-106)
- `get_session` at 00:29Z: `model` claude-opus-5-5, `user_switched_model` claude-opus-5-5, `configured_model` claude-fable-5-2.
  The four chains set every agent's model by name in their scripts (opus / fable / sonnet), so the switch moves no agent.
- ADR-0564's routing: a lead whose session is "parity, engine, testimony or CUI" work should be the strongest model. NAMED, for
  the ADR at close-out: from 00:28Z the lead's rulings and carry-in reads of this LAW 1 / NUMBERS round are Opus's, by the
  operator's choice on budget grounds (86 % of Fable's week used); the Fable second verifiers stand beside them.

## R-108 (00:55Z) — lane X's second verifier (Fable): 0 PRODUCT; its two questions ruled; lanes S and X are carried in TOGETHER
- Read by the lead: LX-V2-RETURN.md and every finding of LX-V2.json. Held, measured by the verifier: the defect is gone through
  the archive under 3.10 (22 UNCLASSIFIED workbooks carry the sentence on every sheet, 22 CUI byte-identical); 862 of 862
  LibreOffice-printed pages marked top and bottom; openpyxl finds no first / even header variant; the five corrected sentences
  true; R-97's order MEASURED (on E-14-F1 / F2's ground the workbook said ADR-0113 before, "Unclassified" now).
- TO LANE X's FIXER 2 NOW (tests and test comments only; Opus): T-W1 (TEETH, LAW 1 — 38 of POLARIS's 41 workbook routes held by
  no test: the lane's module must reach EVERY route that passes through `_export_response`, enumerated from the app's own route
  table, not a hand list, in BOTH markings, red BY NAME on the verifier's W1a and W1b); T-X1 (the corrected tour sentence and
  the README sentences pinned so that reverting them goes red); X3 (the two false test comments in
  `tests/lodestar/test_lodestar_frame_browser.py`). NOT X2 and NOT J1 (below).
- J1 and X2 are a JOIN, not a lane: J1 (no test holds R-97's order) can only be red-then-green across the two trees, and X2 (the
  marking toast names only "the page bars and every PowerPoint") sits in lane S's file and would be FALSE in lane S's tree
  alone. RULED: lanes S and X are carried in TOGETHER, in one carry-in, never X alone (R-97 tightened). At that carry-in a
  JOIN step in a merge worktree holding both lanes (Opus fixer, the lead reads the diff): (1) J1's join test — a CUI list left
  by a failed restore is never exported under an "Unclassified" workbook header — seen RED on lane X's tree alone, GREEN on the
  join; (2) X2's toast made complete and true ("the page bars, every PowerPoint, PDF and Excel export now carry it" — the
  operator's words to change at close-out), with the pin that holds it.
- Na (POLARIS's One-Pager record sheet says `marking | cui` in an UNCLASSIFIED session, under a header that now says
  "Unclassified"): R-66's known over-marking, safe direction, NOT in this lane; recorded for stage F's ADR and the POLARIS list.
  Nd (`POST /marking` with an unknown word TOGGLES): lane S's second verifier is already running, so it goes to lane S's
  FIXER 2 to MEASURE first: a marking request with any word but the two must change nothing and say so (fail closed).

## R-109 (01:07Z) — C': the R-99 fixer's STOP (R-102 (b) found a survivor): an unread calendar that could ADD working time on ANY date of a pause WITHHOLDS
- Read by the lead: SPL-FIX1-RETURN.md and SPL-FIX1.md's hunt, census and mutant campaign. FOUND (probe_hidden.py, hand-built):
  a pause Fri 17:00 -> Mon 08:00 over a Saturday the calendar WORKS — as a DATED exception the reader splits it (right); as an
  ALTERNATE WORK WEEK (or a recurring WORKING exception) it returns `()` with nothing withheld: a HIDDEN STOP, the bar shaded
  across a working day the file records no work on. R-102 (b) named exactly this as a PRODUCT finding (LAW 2). The fixer
  stopped rightly: R-99 (ii) said "dates strictly between stay as they are", and widening the withhold was not its call.
- RULED: R-99 (iii)'s principle ("never a guess: where the reader cannot establish the working hours, the task's segments are
  WITHHELD") reaches every date the pause covers, not only its two boundary dates. A pause any of whose dates — boundary or
  strictly between — is covered by a calendar shape the reader does not read AND that can ADD working time (an alternate work
  week, a recurring working exception, a working exception past the reader's cap) WITHHOLDS the task's segments by the existing
  reason SEGMENTS_HOURS_UNREAD (its words widened to say "a date of the pause", if they now say "a boundary date"). An unread
  shape that can only REMOVE time (a non-working recurrence) still does NOT withhold (R-102 stands). Reading work weeks instead
  is NOT built (larger, a new interpretation; the withhold fails closed: such a bar is drawn UNSHADED and the page names it).
  The fixer's costing: 0 pauses move on all 68 committed files — so no table entry and no committed bar changes; the census
  must still say so after the change (HOURS_UNREAD 0 on the tracked population).
- RED FIRST: probe_hidden's case (and the recurring working Saturday strictly between, and a working exception past the cap
  strictly between) as tests — red on the tree, green after. Mutants in copies, each red BY NAME: the strictly-between check
  removed; the check applied to non-working recurrences too (an over-withhold: must go red on the existing
  `…can_only_add_a_stop_never_hide_one` / recurring-holiday cases); the check limited to the first strictly-between date.
- MF15 (the fixer's surviving mutant "no calendar XML taken as known"): NOT dismissed. It turns R-99 (iii)'s designed
  fail-closed answer (withhold) into a guess, on a reachable input (a task whose calendar is the default with no XML). Pin the
  withhold with a test, red BY NAME on MF15 — pinning the designed conservative answer is not pinning a defect.

## R-110 (01:16Z) — lane S's second verifier (Fable): items 1-7 and fixer 1 HOLD; one PRODUCT (R-103), six LAW 1 survivors; the two questions ruled
- Read by the lead: LS-V2-RETURN.md and every finding of LS-V2.json. HELD, measured: each original defect red on the old
  archive and gone on one rebuilt in a copy (3.10 and 3.13); 79 of 79 new foreign vectors refused in Chromium; a rebinding
  Host answered 400; 127.0.0.1 only under 13 flag sets; the win32 opener matches CPython's own source (simulated).
- TO LANE S's FIXER 2 (Opus), beside what the lane brief already gives it (R-103, R-105 item 8, R-108 Nd):
  * LS-V2-F1 (PRODUCT, LAW 1): a record with NO marking key restores CUI into an Unclassified session silently — R-103 stands
    (no writer of 48 archives ever omitted the key): absent = CUI, applied and SAID, on every door. Red first.
  * T1-T6 (survivors on LAW 1 guards — M1, M2: the rule's Windows branch for py / powershell, run by simulation; M3: a padded
    "unclassified " lowers; M5, M6: an absent marking defaults to unclassified on the workbook door and the record-less deck
    door; M14: a relative opener folder of any name) and T7, T8 (M11, M15): a test that kills each BY NAME (re-create from
    scratch/LS-V2/). A padded or differently-cased "unclassified" is NOT the word: it is a marking the reader cannot read ->
    CUI (R-98's rule; the safe direction) — and the test says so.
  * X1 RULED "CORRECT THE WORDS", not the rule. The rule built is the bridge's own (R-93: one body, no second copy): never a
    relative or empty PATH entry. A FULL-path entry the user put on PATH is the user's choice even when it names the working
    folder (a symlink to it, /proc/self/cwd): it grants nothing a planted file in any other PATH folder would not, and changing
    it would split the bridge's rule from the product importer's (ADR-0561's twin rule names folders "by an absolute path").
    Every sentence that says "never the working folder" is corrected to what is true ("never a relative or empty PATH entry,
    so the working folder is never searched unless the PATH names it by its full path"); the README's limits say it (stage F).
  * X2: `_program_on_path`'s docstring made true (macOS osascript on 3.10 and Windows' URL handler are not found by it — say so).
  * G1 (the GET gate fails OPEN on an unknown Sec-Fetch-Site value): THIS ROUND — fail closed: any value but the ones the gate
    knows is refused like a foreign one (no browser sends another today, so nothing a user does moves). Red first, a mutant.
  * E1 (a format refusal echoes the record's value whole, up to 100,000 characters, into the banner / toast): THIS ROUND if the
    site is in a file lane S owns — the refusal uses fixed words, like the lane's own refusals; otherwise lane R's list.
- TO LANE R (not started; after C' is carried in) — the record's and the reader's robustness, pre-existing, LAW 1 holds:
  D1 (one record, two answers on 3.10 and 3.13 by nesting depth: R-94's one-input-one-answer rule) and D2 (RecursionError
  escapes `read_pptx`, HTTP 500 with the session untouched); H1 (a record's row number builds one row per number: 10**400
  never returns, the one lock held — a refusal by name of a row number outside the list); N3 (a record window ending
  9999-12-31: HTTP 500 at the page's render, after a correct restore; the page's own control too).
- BACKLOG (costed in stage E's backlog, named in the ADR if not done): H2 (the render is quadratic in a register cell's length:
  32,767 characters 71 s) and P1 (a POST with neither fetch metadata nor Origin switches the marking: what the verifier says
  IE 11 and Firefox before 70 send from another site — UNVERIFIED by the lead; neither is a supported browser; the ADR names it).
- W1 ACCEPTED as the rule's consequence (R-98 N1): BROWSER is no longer read (a bare-name start); a client that sends Upgrade
  is answered 403. README sentences owed at stage F.

## R-111 (02:12Z) — C' re-verify 1 REOPENED on one more hidden stop: EVERY calendar the reader cannot establish faithfully WITHHOLDS a pause
- Read by the lead: SPL-RV1-RETURN.md and SPL-RV1.md's hunt. HELD (the re-verifier's OWN implementation of L1's words, its own
  calendar reading with recurrences and work weeks expanded): 72 schedules, 19,681 tasks with blocks, 695 split, 0
  disagreements with the reader and the table; the table regenerated, DIFFS 0; the first generator re-created differs by
  exactly R-99's five tasks; guard 3 vs the base holds; HOURS_UNREAD 0 on all 72 files; C' by hand: 274 unshaded = the code;
  28 of 28 mutants red by name (V1's 24 re-created, R-109's three, MF15).
- FOUND, the same CLASS three times (R-102 (b) survivors; each a hidden stop — MPXJ splits, the reader returns `()` and the bar is
  shaded across a worked day with no work): H-A a task's OWN calendar that the file holds but the reader cannot BUILD (a default
  week with no working weekday; working days by exceptions) is REPLACED by the project's calendar and judged as known; H-A2 a
  PROJECT calendar of that shape replaced by the Mon-Fri default; H-F a recurring exception with NO Occurrences element read as
  a holiday RANGE (it REMOVES time the file does not remove — so R-102's "an unread non-working recurrence can only add a stop"
  does NOT cover a MIS-read one); H-D a derived task calendar listing one weekday, its base's week lost. No committed file
  reaches any of them (11,955 of 11,955 exceptions carry Occurrences; every task / project calendar of 29 .mpp is a base calendar
  with seven entries); a hand-written or other-tool MSPDI can.
- RULED, for the CLASS, not the four cases: R-99 (iii) / R-109's principle in its general form — the reader JUDGES a pause only
  on a calendar it has read FAITHFULLY. A task with a pause is WITHHELD (SEGMENTS_HOURS_UNREAD, its words made true for this
  wider set) when its calendar, or any calendar its judgement falls back to, is: (1) present in the file but not built; (2) the
  project calendar present but not built (the Mon-Fri default is used only when the file holds NO calendar at all — say what
  the reader does today in that case and keep it); (3) a derived calendar (a BaseCalendarUID) whose base the reader does not
  merge; (4) holding an exception shape the reader does not read EXACTLY as the schema says (a recurrence without Occurrences,
  and any other the fixer finds by reading the schema's exception elements) — never "read as a range". A schedule without such a
  calendar is read exactly as now (prove it: the population census, the table DIFFS 0, guard 3).
- RED FIRST: H-A, H-A2, H-F, H-D as tests (from scratch/SPL-RV1/probes.py's descriptions), each red on the tree; mutants in
  copies, each red BY NAME (each of the four conditions removed; the withhold applied to a task with no pause — an over-withhold
  that must go red on an existing case). R-102's docstring sentence ("can only make the reader find a stop") gets its limit:
  it holds for an IGNORED shape, not a MIS-read one.
- N2 (Hard_File_updated4 24h, Unique ID 187: "stopped" on its task calendar while its booking worked that Wednesday 06:00-08:00
  and 17:00-23:00): the safe direction (unshaded), kept; the notice's words "the file records that work on them stopped" are
  then LODESTAR's reading, not the file's — stage F's words for the operator to co-decide; recorded.

## R-112 (02:14Z) — the POLARIS print hotfix: NOT ruled yet — its first attack was cut off half-run; a second attacker finishes it
- The design workflow returned (wf_5b7177ff-c17): the defect REPRODUCED on main by a third driver (Letter /help at Margins None:
  23 sheets, sheets 2..22 unmarked; "Minimum" equals None unless Chrome's "Headers and footers" box is on — H13 FELL: that box
  is offered at Minimum). The remedy (DESIGN-H-v2, "v4"): position:fixed print bars with reserved room, plus "rule G" in
  ADR-0566's block so the guarded print keeps the bars in flow and the notice uncovered; a cheap CI witness (headless
  page.pdf with an injected zero margin) matched the dialog sheet for sheet on main and on the fix (the designer's claim).
- BUT the first attacker's own return says: "INTERIM — the design attack is NOT complete; do not rule on DESIGN-H until they are
  read": 12 of its 15 premises UNDECIDED, its probe chains still running at 02:13Z (orphaned, still writing). QC-3: no ruling on
  a plan whose attack is unfinished. Launched `polaris-print-hotfix-attack-2` (wf_5cbfb3c6-903): an Opus attacker settles every
  UNDECIDED premise against v4 (the census of every page in the real dialog, the matrix, the guard, the screen, the pins, the
  CI witness red-on-main with mutants, the merge-ahead into #738 with a real merge-tree, the hostile-rule class), then a fold
  to DESIGN-H-v3 with a patch file. The lead rules Q1-Q8 on v3.

## R-113 (02:32Z) — lane S re-verify 2: the fix HOLDS (53 of 53 mutants red); REOPENED only on four unmoved pins — ruled
- Read by the lead: LS-RV2-RETURN.md, LS-FIX2-RETURN.md. HELD: one marking site (`restore_payload`: only the exact word
  `unclassified` is Unclassified; absent / padded / re-cased / other = CUI, applied and said; a file never lowers a CUI session —
  KEPT_CUI said), Nd refused (MARKING_REFUSED), G1 fail closed, E1 fixed words, X1 / X2 words; the F1 reproducer 0 of 312;
  3.10 == 3.13; strace connect() 0. POLARIS reaches no restore route (grep).
- (1) RULED YES, test-only, BY NAME: the four `[timeline]` cases of `tests/reports/test_pptx_libreoffice_interop.py` restore an
  Unclassified-marked deck into a FRESH (CUI) state and expect `unclassified` back — R-105 makes that KEPT_CUI. Move them as
  fixer 2 moved `test_session_payload_uid`: the receiving session is made Unclassified first, so the round trip of EVERY
  attribute still includes the marking (`test_the_sessions_exported_here_exercise_every_attribute_a_restore_writes` must still
  hold with the marking in its set — anti-weakening), and the lowering case is held by the lane's KEPT_CUI tests. Seen red
  before the move (it is: 4 failed), green after; each old line kept in a comment with R-105 as the reason.
- (2) RULED YES: Nd's refusal is SAID on the no-script form route too (the banner, `_warn` or the route's own equivalent —
  find it by name), as E-14-F2 made the restore's sentence reach the form route's banner. A request that changes nothing must
  not look, on either route, as if it did. Red first on the form route, a mutant (the form route's sentence dropped).
- RV2-T1: `lanes/LS.md` item 1's "never the working folder" is the LEAD's brief, not a shipped sentence: the lead corrects it.
- RULE FOR EVERY FIXER FROM NOW (the gate miss): before returning, run EVERY test file that names a function you changed
  (grep `tests/` for each name), not only the files you touched — fixer 2 never ran the interop file. The common brief says it;
  this repeats it.

## R-114 (03:47Z) — C': STOP CHASING SHAPES. The reader judges a pause ONLY on a calendar of an ALLOWED shape; every other shape WITHHOLDS
- Read by the lead: SPL-RV1-RETURN.md (second pass) and SPL-RV1.md's hunt. HELD: R-111 built for its class (H-A, H-A2, H-F, H-D
  withheld, MPXJ splits each; every condition red by name on a mutant; the predecessor's 28 red; table DIFFS 0; guard 3 OTHER 0;
  HOURS_UNREAD 0 on 72 files; C' 274 by hand = the code). STILL FOUND, the same class a THIRD time (each a hidden stop on a
  hand-built MSPDI, none reached by any committed file): F2 the project CalendarUID absent or dangling while calendars exist
  (Mon-Fri default judged as known); F3 two calendars with one UID (reader last, MPXJ first); F4 a working recurrence with
  Occurrences and no ToDate (read as nothing, called exact); T1 the mutant "UID matched as text only" ("07" vs 7) survives.
- WHY A NEW RULING, NOT A FOURTH LIST: R-109 and R-111 each closed a LIST of shapes the reader mis-reads, and each re-verify found
  the next shape. A list of what is WRONG cannot be complete — the hand-written MSPDI space is unbounded. The fix must be stated
  the other way round (QC-3: the premise "we can enumerate the bad shapes" FELL three times).
- RULED: an ALLOWLIST, checked before any pause is judged. The reader judges a task's pauses only when EVERY calendar its
  judgement can consult (the task's own, its base chain, the project calendar it falls back to) is of an ALLOWED SHAPE:
  (1) the project's CalendarUID is present and resolves to exactly one calendar (or the file holds NO calendar at all — then
      the default, as today); every calendar UID in the file is unique; every UID is compared as an INTEGER on both sides
      (kills T1) and a UID that is not an integer is not allowed;
  (2) each consulted calendar is built by the reader without a fallback (no "replaced by the project's" or "by the default");
      a derived calendar only if the reader MERGES its base (else not allowed, R-111 (3));
  (3) each WeekDay entry and each Exception carries ONLY elements the reader reads, each in the schema's form the reader parses
      EXACTLY (a closed list written in the code beside the check, with the MSPDI element names); a recurrence must have both
      the count / occurrences and the dates the reader needs — any missing or extra element makes the calendar NOT allowed;
  (4) a work week (WorkWeeks) or any element outside the closed list: NOT allowed.
  A task whose judgement would consult a calendar that is NOT allowed, and that has a pause, is WITHHELD with ONE fixed reason
  (SEGMENTS_HOURS_UNREAD, its words made true: "its calendar is of a shape LODESTAR does not read"); a task with no pause is
  read as today. R-109's and R-111's specific checks may stay inside the allowlist check or be folded into it — the fixer says
  which, and proves no behaviour on an ALLOWED calendar moved.
- THE CENSUS DECIDES THE LIST'S REACH, before the fix is called done: on every committed schedule (72 files: tracked MSPDI and
  bridged .mpp) every task's calendars are ALLOWED — print the count per file of tasks with a pause whose calendar is not
  allowed; it must be 0, or each such task is listed by file and Unique ID for the lead (a committed real file the allowlist
  rejects means the list is too narrow, and the lead rules again — never widen it on the fixer's own judgement).
- RED FIRST: F2, F3, F4 and T1's behaviour as tests (from scratch/SPL-RV1/rv2/hunt.py), each red on the tree, green after;
  N-a (a plain working exception with no ToDate, where MPXJ itself throws) now WITHHELD, pinned. Mutants in copies, each red BY
  NAME: each allowlist condition removed; the allowlist check skipped for the project calendar; skipped for a base calendar;
  the integer compare replaced by a text compare; the check applied to a task with no pause (an over-withhold).
- THE NEXT RE-VERIFY'S LENS: not "find a shape the reader mis-reads" but (i) is the allowlist COMPLETE — does the reader consult
  any element, attribute or calendar that the check does not cover (read the reader's calendar code line by line against the
  check's list); (ii) inside the allowlist, the reader equals MPXJ on the population and on hand cases; (iii) the census 0.

## R-115 (04:28Z) — lane S is DONE (both loops closed, RV2 PASS: 59 of 59 mutants red); lanes S and X are carried in TOGETHER now
- The join worktree `wt/JOIN` at #738's head 2abbacab with both lanes applied: on the five files both lanes touch the result is
  byte-equal to `git merge-file` of the two lanes over their base (0 conflicts); every single-lane file equals its lane's.
  29 files, +3,143 / -106; src: 13 files, +297 / -85.
- THE LEAD READ THE WHOLE SRC DIFF (server.py, session_payload.py, xlsx.py, app.py, lodestar_actions.py; the rest are the
  bridge's `_program_on_path`, the opener, docstrings and the three corrected sentences). Checked by reading, each against the
  code it calls: the page's own marking switch posts an EXPLICIT word (`marking_info`'s `flip` in a hidden input), so R-108 Nd's
  refusal of any other word cannot break it; `_same_origin(None, None, …)` is True, so a request with no metadata and no Origin
  is answered as before (the named limit); the restore judges everything that can refuse before the first write to the session
  (E-14-F1); `kept_cui` = the file says `unclassified` and the session is CUI — the file then never lowers it (R-105); every
  other marking value, absent included, sets CUI (R-98, R-103); `render_xlsx(marking=None)` is ADR-0113's block byte for byte.
- `carry-in-s-x` (wf_62057eab-e24): the JOIN fixer (J1's join test, X2's toast words) then an independent Opus reviewer (every
  moved assert of an existing test file judged; the gate on the joined tree; the archive rebuilt in a copy; the 3.10 probe;
  the two lanes' interactions). The lead commits the join into #738 only after the reviewer returns CLEAN.

## R-116 (05:16Z) — the POLARIS print hotfix: DESIGN-H-v3 (v5) is RULED; build it
- Read by the lead: the second attack's verdicts and acceptance table, DESIGN-H-v3 §1, §4-§9 and `H-v3.patch` (the whole CSS
  change: rules H, Z, B, T, U, R in ADR-0565's print block; rule G in ADR-0566's). Two attacks (H-A1 interim, H-A2 complete):
  H1-H5, H7-H10, N1 SURVIVED with printed lines (census 44 / 44 routes at None and at Default in the real dialog; 61-run matrix;
  no glyph under a bar; the CI witness faithful sheet for sheet; merge-tree with #738 clean, the deck identical); H6 / N3 FELL
  = FINDING Z (Size 175 % pushed "CUI" off the sheet, lifted and guarded) -> rule Z, re-run red on v4 and green on v5 by the
  folder (17 of 17 identical at 100 %; 36 of 36 cheap and 11 of 11 dialog runs at 90-175 %). Rule Z itself has been measured
  by its author only: the builder's QC-3 and both verifiers ATTACK it first (it is the newest premise).
- Q1 YES (the margin boxes stay beside the bars). Q2 YES (the HUD does not print). Q3 YES (`body:not(.op-paged)`).
  Q4 YES, IN THIS PULL REQUEST: a job that runs ONLY the two print modules, in `check`'s `needs` — a LAW 1 witness that cannot
  block a merge guards nothing; ADR-0564's "process changes in their own PR" is about the long-running build PR, and this
  hotfix is its own small PR from main; ADR-0568 names the CI change. Q5 YES. Q6 YES (CI runs the faithful simulation; the
  headed dialog runs here, re-run by each verifier; ADR-0568 says so). Q7 YES with the CORRECTED wording (a disclosed limit;
  a full R-70-style force is its own later item). Q8 YES. Q9 YES — print ignores the screen's Size menu: the 100 % print is the
  only one that keeps both the marking whole AND every word of content (main's own 175 % print drops 2,037 of /help's 5,912
  words); the dialog's own Scale still works.
- THE CHAIN (`polaris-hotfix-build`): builder H1 (Opus high) in `wt/HOT` (detached at main a6e81648) under `lanes/HOT.md`, then
  a first verifier and a second verifier (LAW 1 on MAIN: Fable, falling back to Opus only if a Fable agent dies on the usage
  limit — the hand-off then names which checks ran on Opus), each followed by fix (Opus) and re-verify (Opus).
- THE OPERATOR'S WORKAROUND, amended: print POLARIS pages with Margins "Default" AND the page Size at 100 % until the fix ships.
- CLOSE-OUT (the lead, after both loops): version 1.0.319, the wheel and nine installers, ADR-0568 and the amendments, state
  documents, LESSONS-LEARNED; the trial merge into #738 printed (R-104); the pull request from `claude/gallant-carson-8qzjsc`.

## R-117 (05:44Z) — C' re-verify 1, third pass: the allowlist HOLDS as a design; its CHECK and its READER read differently (U1-U5). One traversal.
- Read by the lead: SPL-RV1.md "third re-verify (R-114)". HELD: F2 / F3 / F4 / T1 / N-a now WITHHELD and MPXJ agrees each is a
  stop or throws; the census "72 files | tasks with a pause 1868 | rejected 0" with teeth ("<Name> out of the list: rejected
  1716"); table DIFFS 0; guard 3 holds; C' by hand = the code; 3.10 = 3.13.
- FOUND U1-U5: five places where the reader CONSULTS something the check does not judge, or judges it differently (a task
  CalendarUID < 0 mapped to the project's BEFORE the check; UIDs as unbounded integers where MPXJ wraps at 32 bits; an Exception's
  <Name> not leaf-checked while a recursive iter() reads nested Exception / WorkingTime; leaves STRIPPED before the exact-form
  match while MPXJ drops a padded date; a period checked by DATES and read by DATETIMES). None reaches a committed file.
- WHY THE CLASS EXISTS: the check and the reader are two traversals of the same XML. Every U is a place where they differ.
- RULED (the class, R-114's conditions (1) and (3) made exact): ONE traversal. The calendars are parsed ONCE into a validated
  structure — direct children only, as MPXJ's MSPDI reader walks them (no recursive iter()), every parsed leaf (date, time,
  integer, boolean) matched against its EXACT lexical form with NO stripping, a free-text leaf (Name) required to be a leaf (no
  element children) but its text never parsed or judged, periods judged at the resolution they are read (datetimes) — and
  the reader reads calendars ONLY from that structure, so the check and the read cannot disagree. UIDs as MPXJ reads them:
  allowed only in 0 … 2^31-1; a task CalendarUID of exactly -1 means "the project's" (MPXJ's own sentinel: 4,371 of the
  committed tasks carry it and no calendar has a negative UID); any other negative or out-of-range UID makes the calendar NOT
  allowed. U1-U5 as tests, red first; a mutant per condition red BY NAME; the census stays "rejected 0" (or STOP and list).
- THE NEXT RE-VERIFY'S LENS: (i) is there now exactly ONE traversal — does any code path of the reader touch calendar XML other
  than through the validated structure (grep every ElementTree call in the module)? (ii) the five U cases withheld and MPXJ's
  verdict on each; (iii) census, table, guard 3, C' by hand; (iv) every earlier mutant still red.

## R-118 (05:51Z) — the hotfix builder's STOP: the new CI context turns the session-close skill's pinned check list red — the lead edits it
- HOT-B: built v5 and W1-W11 and the `print-marking` job in `check`'s needs; QC-3 held (the defect red on main by the cheap
  route AND the real dialog; rule Z red on v4, green on v5 by both). It stopped, rightly, on a file outside its lane: the job is
  a 12th check context, and `tests/audit/test_audit_20260923_tst.py::test_a0923_tst_004_session_close_check_set_is_the_workflows`
  pins `.claude/skills/session-close/SKILL.md` §8's list to the workflows.
- DONE BY THE LEAD in wt/HOT (the skill is process text, the lead's): "eleven" -> "twelve" with `print marking (Law 1, every
  sheet)` listed, "nine" -> "ten", `check`'s needs now name `print-marking`, the count's date note names ADR-0568. The audit
  test: red with the builder's job (the builder's measurement), "1 passed" after the edit (the lead's run).
- The lead compared the new job's install steps with the `browser` job's: identical (checkout, setup-python 3.11, pip install
  -e '.[dev,browser]', playwright install --with-deps chromium); a skip fails it.

## R-119 (07:23Z) — the hotfix's first verifier (Fable): the fix HOLDS at rest; P1 (a chart in FULLSCREEN prints unmarked) is FIXED in this PR
- Read by the lead: HOT-V1-RETURN.md and P1 in HOT-V1.json. HELD in the real dialog (the verifier's own reader): every sheet
  marked at Default / None / Minimum hf off and on / Custom 4, four papers, landscape, Size 90 / 175 %, dialog Scale 50-200 %,
  both markings; every page at None (43 runs); 0 words of main's Default print lost on 12 pages; red on main the same way;
  the guard 15 of 15; the design's ten twins red BY NAME, 30 of 30 witnesses red on main; the diff = the ruled patch; the
  screen unchanged (37 cases); the trial merge into #738 (4017fda6) clean, the deck and LODESTAR pixel-equal.
- P1 (PRODUCT, LAW 1, ALSO ON MAIN): a chart put in FULLSCREEN (the chart frame's control: the Fullscreen API's top layer) prints
  every sheet with no marking at Margins None (and no top line at Minimum + hf). RULED: FIXED IN THIS PR — R-104 line 1 says
  EVERY sheet of every POLARIS page, and a page state the product itself offers is a page. The fixer MEASURES the candidates
  in the real dialog before choosing (no guess about the top layer): (a) the fullscreen element carries the marking itself in
  print (its own bars, from the ONE source of the words); (b) leaving fullscreen on `beforeprint` (does Chromium re-lay-out
  before it prints, on Ctrl+P AND on the dialog's own print?); (c) the fullscreen element not printed, the page printed as
  at rest. Choose the one the real dialog shows marked on every sheet at None / Minimum hf / Default; red first on T (the
  verifier's reproducer runs-FS.json / runs-FS2.json); the module gains a fullscreen witness that CI can run (or the design
  says why only the dialog shows it); a twin red BY NAME. Scripting off cannot enter fullscreen: say so, do not test it.
- T1, T2, T3 (TEETH): pinned IN THIS PR — T1 a guard test that reads ci.yml (print-marking in `check`'s needs, both modules run,
  a skip fails), red BY NAME on each wiring mutant; T2 the bars' stacking witnessed with a `.cf-max` chart (z-index dropped ->
  red); T3 the BOTTOM band's under-check (padding-bottom 5vw -> red).
- X1, X2 (TEXT): the comment and Q9's reason made true; X2 the EDGE_PAGES floors asserted.
- Z1 / Z2: rule Z STAYS. What it costs, measured: at Size 90 % /standards prints as at 100 %, which loses one column of 10 rows
  that main's 90 % print kept (the dialog's own Scale 90 % gives it back); the timeline's tick labels follow the screen's Size.
  The words of Q9's reason, the base.css comment and ADR-0568 are corrected to say exactly that: "the paper is the 100 % print;
  a page wider than the sheet at 100 % needs the print dialog's Scale, not the Size menu". The operator is told.

## R-120 (07:44Z) — CI #2234 on the carry-in: RED on six lane-S tests that depended on THIS machine; fixed (89e791a6 + 10b88528)
- test (3.11) and floor: "6 failed, 11219 passed" — the Windows-tools and opener cases of `test_lodestar_lane_s_tools.py` set
  PATH to ".:/usr/bin:/bin"; GitHub's runner has a real /usr/bin/pwsh and /usr/bin/xdg-open (this container has neither), so
  the rule found them, rightly. The PRODUCT is right; the tests assumed an empty /usr/bin. REPRODUCED here by placing a pwsh
  and an xdg-open in /usr/bin ("6 failed" — the same six), then removed. Fixed in the tests only: each case's full folder is an
  empty folder beside the planted one; no assert changed; green with and without; the rule-bypass mutant red on 15 by name.
- THE LEAD'S OWN SLIP, recorded: the first commit was pushed with three E501 lines (a `;`-chained command let `ruff check`'s
  failure through); 10b88528 rewraps them. From now the lead's commit commands are `&&`-chained after the gate.
- LESSON (stage F's LESSONS-LEARNED): five agents and an independent reviewer ran the lane's tests green in ONE container; the
  container is not the runner. A test whose verdict depends on what the machine's PATH folders hold is a test of the machine.

## R-121 (09:45Z) — C''s SECOND verifier (Fable): the rule HOLDS by its own means; F1 and F2 fixed; N1-N3 named limits
- Read by the lead: SPL-V2-RETURN.md and SPL-V2.json's findings and notes. HELD by the verifier's OWN means: the table regenerated
  (880 literals, DIFFS 0); the generator independent of the reader (javap; getWork == sum of getHours on 12,069 days); its OWN L1
  rule on MPXJ's raw splits (29 .mpp, 12,696 tasks: 0 disagreements) and on the raw XML (72 files, 28,173 tasks: 0), red under the
  dates-only rule; the reader's calendar == MPXJ on 91,585 dates; guard 3 OTHER 0; C' by hand on 11,626 tasks: 0 mismatches; the
  BUILT archive under 3.10 on the twin (the page's names = the hand list: 5540, 5541, 5543, 6997) and Hard_File 187 / 210, Compare,
  print, three restores, LOOKED at; unstopped exports byte-identical; five marks escaped.
- F1 (PRODUCT, a REGRESSION against the base): a calendar exception dated at the end of year 9999 makes `read_mspdi` raise
  OverflowError (HTTP 500 at the upload door) even for a task with one run of work; the base read the same bytes. RULED: FIXED —
  never raise; a calendar whose dates the arithmetic cannot step past is NOT ALLOWED (R-114 / R-117's structure), so a task with a
  pause on it is withheld and every other task reads as the base reads it. Red first on the verifier's bytes; a mutant.
- F2 (PRODUCT, a hidden stop found by fuzz): two exceptions of one calendar that give ONE date unalike (a non-working range, then a
  working day inside it) — MPXJ's reading is ORDER-DEPENDENT, the reader's differs. RULED in R-114 / R-117's own terms: the reader
  judges only what it reads faithfully, and an order-dependent reading is not one; a calendar in which two exceptions give one
  date DIFFERENT working time is NOT ALLOWED (withheld when paused) — CENSUS FIRST: print, per committed file, the paused tasks
  this would newly withhold (the verifier counted 79 committed calendars / 1,401 paused tasks with same-date PAIRS — most are
  presumably ALIKE pairs, which stay allowed). If ANY committed paused task would newly withhold, STOP and list them (file,
  Unique ID, the date, the two exceptions) — the lead rules again; never decided on the fixer's judgement. MS Project's own
  reading of such a pair is UNVERIFIED (named).
- T-A … T-D (survivors on LAW 2 guards: M6 the day a pause begins never judged by its hours; M13 the Value guard; M23 the
  "no date stepped past" guard; M33 two disagreeing working exceptions): a test that kills each BY NAME. TX-A, TX-B: made true.
- NAMED LIMITS (stage F's ADR and README say each in plain words; nothing built): N1 — a COMPLETE bar is shaded from its Start to
  its Finish even where its first worked block starts later or its last ends earlier (151 bar-instances, 23 Unique IDs, all
  complete; no day INSIDE the worked span is shaded without work) — R-83 L1 calls only a hole between worked blocks a stop;
  whether MS Project draws those lead / trail days shaded is UNVERIFIED. N2 — MS-Project-style day blocks are withheld ("could
  not be read"); P10 stays open. N3 — L1's "the task's own calendar" never consults a booking's RESOURCE calendar
  (Hard_File_updated4 24h, tasks 95 / 187 / 401: six weekend pauses merged on the task's calendar).

## R-122 (10:18Z) — the hotfix's re-verify REOPENED on RP1 (fullscreen + Size > 100 % + None: no bottom line): ONE time-boxed fix attempt, else a DISCLOSED limit
- Read by the lead: HOT-RV1-RETURN.md, HOT-FIX1-RETURN.md. HELD: P1 fixed at Size 100 % / 90 % on every margin and route (rule F:
  `:not(:root):fullscreen{display:none!important}` in print, the LAW 1 guarantee; the beforeprint exit gives the chart back where
  it wins the race); every V1 mutant red by name; the diff only the fixer's findings; 53 gate files green.
- RP1 (PRODUCT, LAW 1, headed dialog under Xvfb only): a chart in full screen AND the Size menu at 125-175 % AND Margins None ->
  every sheet loses its BOTTOM line (the top stays). Main is worse there (both lines lost). The mechanism is NOT measured, and the
  cheap CI route does not show it.
- RULED: ONE fix attempt, capped at about 75 minutes of the fixer's own time: MEASURE the mechanism first (what is different in
  the print layout between fullscreen-then-print at 175 % and at-rest at 175 %: the root's zoom during and after the exit, the
  viewport the print takes its `vw` from, the fixed bar's computed bottom; print the numbers), then the smallest change that
  marks every sheet in the real dialog at Size 100 / 125 / 150 / 175 %, Letter and A4, None and Default, by window.print() and
  Ctrl+P. If the mechanism is not found or the fix is not clean in the cap: STOP, and RP1 ships as a DISCLOSED LIMIT in
  ADR-0568 ("a chart left in full screen with the Size menu above 100 % prints without the bottom line at Margins None; leave
  full screen first") — never a guess shipped as a fix. Either way the hotfix is a strict improvement on main for every case
  measured, so it is not held back for RP1 beyond the cap.
- T-ci (survivors on the LAW 1 wiring guard: `--co`, PYTEST_ADDOPTS=--co, a grep that never matches): FIXED in this PR — the job
  asserts that the two modules ran a minimum number of tests that PASSED (a count, read from the summary line), and the wiring
  guard holds that assertion, red BY NAME on each of the three mutants.

## R-123 (10:55Z) — C''s second fixer: R-121 done; its STOP (nested ALIKE ranges still hide a stop) ruled: NO DATE MAY BE COVERED BY TWO EXCEPTION ENTRIES
- Read by the lead: SPL-FIX2-RETURN.md and SPL-FIX2.md's census and prototype. DONE and red first: F1 (year 9999 -> not allowed,
  never raises), F2 (two UNLIKE readings of one date -> not allowed; census: 0 committed tasks moved), T-A/B/C killed by name, T-D
  equivalent after F2 (shown), TX-A/B true; PRE vs NOW on 72 files / 28,173 tasks: 0 differ.
- FOUND (the fuzz, 44 seeds): 8 hidden stops remain, all NESTED ALIKE ranges (a holiday inside a holiday range) — MPXJ works the
  outer range's later days (its reading is order- and nesting-dependent). R-121 kept alike pairs allowed: that premise FELL.
- RULED — the stricter rule the fixer prototyped, in its simplest form: a consulted calendar in which ANY date is covered by MORE
  THAN ONE exception entry (nested, overlapping, alike or not; a recurrence's occurrence counted as a one-day entry; DayType-0
  days counted as the fixer found) is NOT ALLOWED. Measured by the prototype: fuzz hidden stops 0; census 0 committed tasks moved;
  +433 over-withholds on RANDOM hand-built calendars (MPXJ finds no stop there; the bar is unshaded and named — fail closed, the
  side R-80 and R-99 (iii) choose). It replaces R-121 F2's narrower check (keep its tests; they stay red on their mutants).
  Red first on the 8 fuzz survivors; a mutant (the rule removed) red BY NAME; the census re-run (0, or STOP with the list).

## R-124 (11:10Z) — R-123 CORRECTED: the lead's wording was wider than the prototype it cited; build form B
- The fixer stopped rightly: R-123 as worded (A: no date covered by two entries) newly withholds 1,401 committed paused tasks (all
  the Large Test File family: project calendar 3 holds a yearly Christmas recurrence AND one-day Christmas holidays on the same
  dates; Labor Day the same) — 109 shaded one-run bars per file would lose their shading, guard (2) red. The prototype's census of
  0 rested on a carve-out R-123 left out: the SAME range with the SAME reading may appear twice. The lead's error, recorded.
- MECHANISM read by the fixer (javap): MPXJ's getException is a binary search over the sorted expanded exceptions — two DIFFERENT
  ranges over one date make its answer arbitrary; IDENTICAL ranges do not.
- RULED: FORM B — a consulted calendar in which any date is covered by two DIFFERENT exception entries (different from/to, or a
  different reading) is NOT ALLOWED; exact duplicates (and a recurrence's occurrence equal to a one-day exception with the same
  reading) stay allowed. Measured by the fixer: census 0 committed tasks moved; fuzz (13,200 files) hidden stops 8 -> 0; over-
  withhold +339 on random hand calendars. R-121's ALLOWED pin "a holiday range and a holiday in it" moves to NOT ALLOWED BY NAME
  (its reason: R-124, MPXJ's binary search over nested different ranges). Red first on the 8; the mutant red BY NAME; the census
  re-run; PRE vs NOW on the 72 files.

## R-125 (11:42Z) — RP1's real cause is WIDER (a page SCROLLED at print time loses its bottom line at Margins None); the measured fix is CARRIED IN
- Read by the lead: HOT-FIX1B-RETURN.md, HOT-RV1B-RETURN.md. The fixer MEASURED the mechanism inside the cap: at Margins None
  Chromium clips the fixed layer at the foot of every sheet by a band that grows with the page's SCROLL OFFSET at print time
  (>= 100 px takes the bottom bar) — not full screen, not Size: /analysis at rest, Size 100 %, scrolled 1380 px loses the bottom
  line on 12 of 12 sheets (the re-verifier confirmed, two readers). So R-122's "disclosed limit" words would have been FALSE,
  and the limit is not narrow: any long page printed after scrolling down. page.pdf never clips, so CI cannot see it on paper.
- The fix (printguard.js: scroll to 0,0 on beforeprint, back on afterprint) was measured CLEAN in the real dialog on a copy
  (R-122's matrix 32 / 32 and 12 more cases; words unchanged; the guard and scripting-off still print one sheet) — it stopped
  only on FILE OWNERSHIP. RULED: CARRIED IN by the lead (applied to wt/HOT at 11:42Z, `git apply --check` clean, node --check OK);
  printguard.js joins the lane for this change; ADR-0568 names it (and that scripting-off cannot scroll back, which is moot: the
  guard then prints one sheet). ONE re-verify of the carried tree (Opus), then the second verifier (Fable, Opus fallback).
- T-ci: FIXED (a PASSED floor of 202 read from pytest's last line; the wiring guard red by name on --co, PYTEST_ADDOPTS and a
  never-matching grep). NOTE: the floor number must move whenever the two modules gain tests — the ADR says so.
- The operator is told the plain rule meanwhile: scroll to the TOP of a POLARIS page before printing.

## R-126 (11:59Z) — THE OPERATOR'S OWN FILE IS BACK (uploaded ~11:59Z): scratch only; what it is, measured
- Staged ONLY at `/tmp/claude-0/s/194192913051/scratchpad/build/scratch/operator/mpp/Large_Test_File.mpp` (10,608,640 bytes; an OLE2 file; sha256 e3a4845b…, in
  `SHA256.txt` beside it); converted by the vendored MPXJ to `/tmp/claude-0/s/194192913051/scratchpad/build/scratch/operator/out/Large_Test_File.xml`. NEVER into a
  worktree's tracked paths, never committed, never read by a test (the build's standing rule; the CUI guard would refuse it).
- NOT byte-identical to any committed intake .mpp, and NOT the bytes of 2026-12-10's upload (sha256 b196f7b4…, R-77): a re-save.
  Measured (probe `scratch/operator/probe/fields.py`, python -I): StatusDate 2025-02-07T17:00:00; 2,126 tasks; Flag13 set on 18
  rows and Text4 set on 18 rows — the same counts R-77 / R-80 recorded for yesterday's file. Treated as the operator's file.
- R-101's UNVERIFIED items that needed it are OPEN AGAIN: C' on their file (Text4 = swimlane, Flag13 = include; the four bars
  6997, 5541, 5540, 5543 unshaded, 6530 / 6531 / 5542 / 6998 kept) — run on the C' carry-in tree and on the test build.

## R-127 (12:37Z) — C' is DONE (both loops closed: RV2 PASS) and is being CARRIED IN; what the lead read, and what it did not
- SPL-RV2: fixer 2's diff only what R-121 / R-124 order (one pin moved by name, R-124); SPL-V2's 31 mutants: 30 red by name, M33
  EQUIVALENT (shown); fuzz survivors HIDDEN 0 of 8; guard 3 on 72 files / 28,173 tasks OTHER 0; C' by hand 124 = code; 3.10 = 3.13.
- THE JOIN (`wt/JOIN2` at f258dcdc = #738's head): 11 files; every single-lane file equals the lane's; lodestar_studio.py equals
  a three-way merge (0 conflicts) with lane X's tour sentence.
- READ BY THE LEAD WHOLE: the web side (lodestar_schedule.py: `unshaded_why`, `unshaded_named`, `_done_part` over `_shading`;
  lodestar_studio.py: `_unshaded_notices`) — each against R-86 / R-90's words: a withheld task or a segment other than the last
  ending strictly before the DRAWN done point -> no done part; the notice page-only, drawn items only, capped like the left-out
  list. NOT READ LINE BY LINE BY THE LEAD: schedule_read.py's 1,162-line diff (the reader) — read whole by two Fable verifiers
  and four Opus re-verifiers, each with its own implementation of the rule; the lead read its rulings' outcomes and the
  re-verifiers' census numbers. NAMED here so the ADR can say who read what (the context budget, 72 %, was the reason).
- `carry-in-c-prime` (wf_6e1961d3-e92): an independent Opus reviewer (every moved assert of R-95's files judged; the gate; the
  archive in a copy; 3.10) and an Opus probe of the BUILT archive on the OPERATOR'S OWN FILE (Text4 / Flag13) that renders and
  LOOKS. The lead commits after both return.

## R-128 (13:35Z) — FABLE'S WEEK IS SPENT (13:01Z; resets 2026-12-17 05:00Z); the hotfix's second verifier ran on Opus; its findings ruled
- The Fable HOT-V2 died on the usage limit at ~13:01Z mid-run; the script's fallback re-ran it on Opus 5.5 (R-106). From now EVERY
  agent is Opus (or Sonnet for chores) until the reset. NAMED for the ADRs: lanes S and X and C' each had their Fable second
  verifier (LS-V2, LX-V2, SPL-V2); the POLARIS hotfix had a Fable FIRST verifier (HOT-V1) and an OPUS second verifier (HOT-V2) —
  ADR-0564's routing for a LAW 1 stage not met on that one step, by the budget, said in ADR-0568.
- HOT-V2 (Opus): S1 (PRODUCT, LAW 1, ALSO ON MAIN): the print dialog's "Selection only" option prints the selected text with NO
  marking. RULED: FIXED IN THIS PR by the measured option (the selection cleared on beforeprint — the bars and the page print
  as usual); red first in the real dialog; a witness CI can run if one exists, else the dialog battery says so.
- T-ci2 (four wiring mutants survive: a step-level `if: false`, a step-level `if: hashFiles(...)`, a `shell:` change, a
  `check`-level `if:`), T-pg1 (printguard's reset deferred by setTimeout 0), T-pg2 (scrolls of 300 px or less ignored): LAW 1
  guard survivors -> FIXED IN THIS PR (ADR-0564): the wiring guard reads every step's and every job's `if:` and `shell:`; the
  scroll witness reads the offset in the same evaluate as the dispatch and also scrolls a small distance. N-ci1 (a SKIPPED required
  check counts as passing on GitHub): the guard forbids any `if:` on the print-marking job, its steps and `check` — said in ADR-0568.
- X-q7a / X-q7b (TEXT): the base.css comment and Q7's disclosed list made true (every un-marking shape the attacks measured).

## R-129 / R-130 (13:40Z) — C' CARRIED IN (22614e19); one pin moved by name; THE EARLY TEST BUILD DELIVERED (2cd680cd)
- C-REVIEW: 0 asserts loosened (R-95's counts kept); 64 of 65 files green; the one red was C'-caused:
  `test_lodestar_page_space_browser.py::test_the_schedule_population_paints_spans_marks_and_runs` — its four real-file
  place != colour witnesses are 3849 / 3858, which C' unshades. R-129: the pin moves BY NAME `apart >= 4` -> `apart == 0`, the
  old line in a comment, the reason in the docstring; mutant R2 stays killed by the synthetic
  `test_lodestar_progress_browser.py::test_a_finished_span_takes_its_swimlanes_colour_never_its_place` (measured by C-REVIEW).
- C-OPFILE (the built archive on the OPERATOR'S file, Text4 / Flag13): PASS — the four unshaded, the four shaded as before, the
  notice exact, renders looked at, three restores identical, 3.10 = 3.13; red first on the base archive.
- 22614e19 = C' + the archive (31b29c4d…) + the wheel + nine installers; pyz + installers + state docs 123 passed; ruff clean.
- R-130: the TEST archive "LODESTAR 2.5.0 TEST 2026-12-11 22614e1" (sha256 64c53c6b…) committed at 2cd680cd under
  `session16/test-build/` with TEST-BUILD.md; downloaded back from its raw address here: 200, the same sha256. Handed to the
  operator with PowerShell steps; the build goes on (R-87).

## R-131 (14:49Z) — THE OPERATOR ON THE TEST BUILD (typed ~14:47Z): the opener works; the translate opt-out holds; their deck shows ALL EIGHT bars shaded — probed
- Their words: "The browser did open by itself after step 5. Chrome did offer a translate option in the settings but when I told
  it to translate the load page to another language it did not." So: (1) Windows' opener (os.startfile, lane S, R-98 N1)
  WORKS on their machine — its UNVERIFIED item settled for Windows 11 / their Python. (2) The translate opt-out HOLDS: Chrome
  keeps its menu item but does not translate the page (the operator's answer 4, R-77; R-100 item 11): settled as acceptable
  unless they say otherwise.
- They sent their exported deck, workbook and the .mpp again (scratch only: `scratch/operator/run2/`; the .mpp is a THIRD
  byte-version, sha256 9de3e59b…). MEASURED by the lead on their deck: ALL EIGHT progress bars carry "Done part" shapes —
  6997, 5541, 5540, 5543 included — where the C-OPFILE probe of the same code on the e3a4845b file found those four UNSHADED.
  No export carries a build identity (R-80 (iii)), so the deck cannot say which LODESTAR made it. An Opus probe (OPFILE2) runs
  the TEST archive on THIS .mpp and compares its own export with their deck: (A) the TEST build unshades them -> their deck came
  from another LODESTAR (their installed one?) — ask them; (B) it shades them -> a finding: why, from the reader, on this file.
- Their PowerPoint answer (do the eight bars look right in real PowerPoint) is not yet given; it waits for OPFILE2.

## R-132 (14:56Z) — OPFILE2: the TEST build is right on the operator's file; their all-shaded deck is reproduced ONLY by an OLD CONVERTER (a LAW 2 hole)
- MEASURED (OPFILE2, Opus, Python 3.10 -I): the TEST archive on their newest .mpp (c30e1e44…; it differs from e3a4845b by 10 OLE
  bytes and its XML only in <CurrentDate>) draws 6997 / 5541 / 5540 / 5543 UNSHADED with the notice. Their deck equals TEST's
  own export EXCEPT those four bars' Done shapes and done-part cells. It is reproduced byte for byte by exactly three routes:
  (1) the pre-C' base archive; (2) the TEST archive with a converter that writes NO TimephasedData (MPXJ's setWriteTimephasedData
  off = before ADR-0491 / v1.0.259) — shaded SILENTLY, no notice; (3) TEST restoring that deck. Their installed ab48e3e is
  excluded (it draws no done part at all).
- THE LIKELY STORY (UNVERIFIED until the operator answers): the TEST build was handed WITHOUT an `mpxj` folder beside it, so the
  bridge fell back (mpp_bridge: `_install_roots()` -> `<install>/tools/mpxj`) to the converter of an OLDER POLARIS install on
  their machine — one that writes no work blocks — and C' saw every task as "silent" (R-83 L3: no blocks -> drawn as today).
- RULED: a LAW 2 HOLE in what 2.5.0 would ship, not only in the hand-over: C' must never shade silently because the CONVERTER
  (not the file) gave no work records. OWED, a NUMBERS item for the next lead (design, attack, build, two verifiers): the
  bridge establishes which converter ran (the vendored one's sha256 or a version it reports) and refuses, BY NAME, a converter
  too old to write TimephasedData — or the reader, when a converted file carries NO work blocks while tasks have progress,
  withholds every such task and the page says why; the design chooses by measurement. The hand-over of any build carries its
  own `mpxj` folder (as the release's README already demands: "Keep the whole mpxj folder beside LODESTAR.pyz").
- THE OPERATOR'S TEST of C' on their machine is therefore NOT yet valid; asked (one line) what POLARIS version is installed; the
  next lead hands them a TEST bundle WITH its mpxj folder (a zip at a pushed commit, sha256 given) and asks them to look again.

## R-133 (15:07Z) — THE OPERATOR: their POLARIS is 1.0.294. The lead's "old POLARIS converter" story FELL (QC-1); two candidates left
- Their words: "Polaris shows version 1.0.294 when I open it from the desktop icon that has been there for months now."
- CHECKED by the lead in git: at 1.0.294 (dd8b4cbf, 2026-09-29) `tools/mpxj/MpxjToMspdi.java` already calls
  `writer.setWriteTimephasedData(true)` (ADR-0491, v1.0.259) and the installers embed tools/mpxj. So a converter FROM THAT
  INSTALL writes work blocks: R-132's "likely story" is REFUTED as told (it rested on the install being older than 1.0.259).
  UNVERIFIED still: that their installed class files equal that source (compiled class, not the .java).
- LEFT (OPFILE2's routes): (a) a RESTORE — the deck's subtitle says "data date 2026-11-30", which the TEST build would only show
  if it was typed or came from a RESTORED record; a record written by an earlier build carries its own done-part cells and C'
  restores them as written (C-REVIEW's note: "a record written before C' restores shaded across a stop and the page cannot say
  so") — the same LAW 2 class R-132 names, through a record instead of a converter; (b) a converter pin on their machine
  (LODESTAR_MPXJ / SF_MPXJ_HOME set to some other MPXJ). ASKED (one line): did they load the .mpp itself or drop an exported
  file? The next lead's design for R-132's hole covers BOTH routes: no shading may stand silently on work records LODESTAR did
  not read itself (a restored record's done part, or a converter that wrote none) — say it on the page, or withhold.

## R-134 (15:26Z) — THE OPERATOR: "I loaded the .mpp file itself. The same one I uploaded to you." The restore route FELL too
- So OPFILE2's route (3) (a restored record) is refuted by the operator's own account, and route (2) through their POLARIS
  1.0.294 install is refuted by its source (R-133). LEFT, each UNVERIFIED and only their machine can show it: (i) a converter
  pin (LODESTAR_MPXJ / SF_MPXJ_HOME) or another, older MPXJ found earlier in the bridge's search order (another install root);
  (ii) their installed MpxjToMspdi.class not matching the 1.0.294 source; (iii) something Windows-specific in the conversion or
  the read that a Linux probe cannot see. ASKED of the operator now: two PowerShell lines (the MPXJ / Java environment variables,
  and every MpxjToMspdi.class on the machine with its date and SHA-256). b738's class sha256 for comparison: db634566…
- R-132's hole stands whatever the answer: LODESTAR must say WHICH converter it used (path and fingerprint) on the page and in
  the console, and must never shade silently on a conversion that carries no work blocks while tasks have progress.

## R-135 (15:33Z) — SETTLED by the operator's machine: the TEST build ran a JULY converter from an old POLARIS install (R-133 WITHDRAWN)
- Their two PowerShell answers (screenshots, ~15:20Z): JAVA_HOME = C:\Program Files (x86)\java\jdk-11.0.18.10-hotspot (JAVA 11); no
  MPXJ pin set. MpxjToMspdi.class copies on the machine, by SHA-256 (the lead mapped each through the GitHub API's history of
  tools/mpxj/classes/MpxjToMspdi.class): DB634566… = 163d1942 (2026-09-15, writes TimephasedData — the current one) in their
  Documents clone and two worktrees; 1A2C05DC… = 42d92dc9 (2026-07-16, writes NO work blocks) in
  AppData\Local\ScheduleForensics\tools\mpxj (the INSTALLED POLARIS, dated 7/17/2026), their home clone, smat and two worktrees;
  3C845C… = 50b1d528 (2026-07-07) in SMAT-SANDBOX.
- SO: the TEST build had no mpxj folder beside it; the bridge's install-root search (`_install_roots()`) found the INSTALLED
  POLARIS folder AppData\Local\ScheduleForensics, whose converter is the JULY one (no TimephasedData) -> every task "silent" ->
  C' shaded across the four stops WITHOUT a notice: exactly OPFILE2's route (2). R-132's story was RIGHT; R-133's refutation was
  WRONG — it took the version their desktop POLARIS shows (1.0.294, which runs from elsewhere: the Documents clone holds the
  September class) for the version of the INSTALLED folder. The lead's error, recorded.
- THE HOLE IS CONFIRMED ON A REAL MACHINE (LAW 2): R-132's owed item is FIRST for the next lead — LODESTAR must name the converter
  it used (path and fingerprint) and must not shade silently on a conversion with no work blocks while tasks have progress;
  prefer refusing, by name, a converter that is not the one this LODESTAR was built and tested with (sha256 pin), or one too old.
- JAVA 11 on their JAVA_HOME: the September converter's class file needs a newer Java (mpp_bridge's own constant says which —
  read it); the next TEST bundle must ship its mpxj folder AND be checked against their Java: ask `java -version` and where
  `java` resolves before handing it over, or the next run will refuse to convert (by name, if the bridge is right).

## R-136 (15:34Z) — THE POLARIS PRINT HOTFIX: BOTH VERIFY LOOPS CLOSED (HOT-RV2 PASS). Owed: close-out, the PR, the merge — the next lead
- HOT-FIX2 handled all nine HOT-V2 findings under R-128 (Selection only cleared on beforeprint; the wiring guard reads every if:
  and shell: and forbids if: on the job, its steps and check; the scroll witness reads in the same evaluate and scrolls small;
  the texts). HOT-RV2 (Opus): PASS, one TEXT left (X-rv2-1: the wiring guard's docstring says "check can never report success
  over a red sheet" — to be made true at close-out). Notes: HOT-*.md / -RETURN.md in session16/verify/.
- The tree is UNCOMMITTED in wt/HOT and saved as `session16/wip/HOT-{staged,unstaged,untracked}.patch` (refreshed at 15:34Z).
  To re-make it: `git worktree add --detach <dir> a6e81648 && git -C <dir> apply HOT-unstaged.patch && git -C <dir> apply HOT-untracked.patch`.
- NEXT LEAD, in order: X-rv2-1; the gate on the tree (the two print modules in the background); version 1.0.319, the wheel and
  the nine installers; ADR-0568 and the dated amendments to ADR-0565 / 0566 (every disclosed limit in its measured words; the
  second verifier ran on Opus because Fable was spent; CI simulation vs the real dialog; Chromium 158 only); HANDOFF /
  SESSION-LOG / LESSONS-LEARNED; the trial merge into #738's head printed (R-104); a draft PR from `claude/gallant-carson-8qzjsc`;
  CI green; an independent review; the lead merges (ADR-0564); then #738 merges main.
