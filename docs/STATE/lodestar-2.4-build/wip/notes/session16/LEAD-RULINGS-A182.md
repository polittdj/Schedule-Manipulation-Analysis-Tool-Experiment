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
- Worktree `$B/wt/HOT` (detached at origin/main a6e81648); outputs `$B/hot/`. NOT #738: the lead carries the finished change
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
