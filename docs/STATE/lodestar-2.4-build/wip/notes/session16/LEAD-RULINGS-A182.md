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
