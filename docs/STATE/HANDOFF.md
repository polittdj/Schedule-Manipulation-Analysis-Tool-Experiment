# Handoff — 2026-12-18 (LODESTAR 2.5.0 on #738, the operator's test passed: every printed sheet marked or one sheet that says so, reader and record bounds, the data date from the schedule's status date, a restored file's shading said, the converter pinned and named, a compass icon · ADR-0569 … ADR-0575 · v1.0.321)

> **Next-session card (ADR-0564 decision 3; PLAN MODE and "the most efficient way … solid dependable results" are the
> operator's order of 2026-12-18 — the model and the effort are the lead's choice, which they left to the lead):** model **Opus 5.5** as lead · effort
> **high** · **START IN PLAN MODE** — read this section, the operator's request and its answers, write the plan, and
> build nothing until the operator approves it. A stage whose own work is numbers, LAW 1 or the engine (the next
> build's items 2 / 9 / 10 below) gets the strongest available model where ADR-0564 says so, and its Fable verifiers
> while Fable's weekly limit allows (read `get_session`'s rate limits first).
> **Four efficiency rules for every stage (the operator asked for the most efficient way that still gives solid,
> dependable results):**
> 1. **A labelled TEST build goes to the operator early in every stage** — before the long verify loops, named as a test
>    build, with its known issues listed — so their test runs beside ours instead of after it.
> 2. **One verifier per stage, with a known-issues list and a stopping rule written before it starts** — no open-ended
>    chains of verifiers: what that verifier finds outside the stage's own change goes to the list, disclosed.
> 3. **CI's test job split into parallel shards FIRST, in its own pull request from `main`** — test 3.11 / 3.13 took
>    about 3 hours a run on #738, and a per-carry run was given up mid-build (R-195).
> 4. **Before re-running a predecessor session's work, read its status with `list_sessions` / `get_session`** and fetch
>    the branch once more — a new container does not mean the old one is gone (R-190: one round ran twice).

> Written by lead A186 (session 20 of the LODESTAR 2.5 build) on `claude/nice-fermi-vwsjau` (PR #738). CI's result,
> the merge and the review are read off the pull request, never off this file. The archive's top section (v1.0.320,
> the mypy 2.5.0 fix, on `main` as #760) and ADR-0568's section below it still stand.

STATUS (current) — Highest ADR on disk **ADR-0575**. Version **1.0.321** (above `main`'s 1.0.320, read 2026-12-18 at
`16368b22`; the wheel and the nine installers are rebuilt from the close-out tree by the lead with
`SF_MPXJ_REF=163d1942030851cae63bbf6cb50e8ed37795bb5a` — whether they match is `tests/installer` and CI: read it off the
pull request). LODESTAR **2.5.0** (`python LODESTAR.pyz --version`): the frozen archive of 419c1e0, 2,016,613 B,
sha256 `4f34c4f2e4e2b186e234f0bb6815053b8711f69e6b569e402268a35b5c55cf1b` — the close-out changes no byte of it and none
under `src/`. Whether any of this is on `main` is read off `main`'s TREE, never off this sentence. QC-1 / QC-2 / QC-3
bind every session.

## LODESTAR 2.5.0 in ten lines (ADR-0575 is the unit's record; ADR-0569 … ADR-0574 the lanes)

1. A native `.mpp` or MS Project XML loads on the Timeline or Compare; the analyst picks the swimlane Text field and the
   include Flag field and may add up to six extra fields; tasks are known by Unique ID.
2. The finished part of each bar is shaded to the task's Stop date; a restored slide says its shading is the file's (ADR-0572).
3. Driving slack to a target Unique ID on Compare: working days, two decimals, half up, equal to POLARIS's engine.
4. As many slides as the tasks need, labels never below 5.0 pt, no task left off for room; every export writes every page.
5. Print (LAW 1, ADR-0569): each slide on a sheet of its own between its two marking strips, or ONE marked sheet that says
   why not — another browser, scripting off, nothing to print, or a deck whose slides have not arrived yet.
6. Reader and record bounds (ADR-0570): XML read as UTF-8 or refused by name; record depth / rows / width / grid bounded;
   a slide draws 0002-01-01 … 9998-12-31 only; each Compare side headed by its own file.
7. The data date starts at the drawn schedule's status date (Compare: the CURRENT's); a typed date wins (ADR-0571).
8. A `.mpp` is converted only by the converter LODESTAR was built with (25 files hashed), named on the page (ADR-0573).
9. The icon is a nautical compass, drawing A; `py -3 LODESTAR.pyz --shortcut` rewrites an old shortcut (ADR-0574).
10. POLARIS² behaviour moves with it (ADR-0575 §5): its workbook marking, the deck strips' print ink, R4's date bounds
    through four shared modules, the paged deck on its One-Pager pages.

## Where 2.5.0 stands

- **Carried on #738:** d02bbcb (lane P), f135412 (R1 + R2), 9ac9c8b (DD), aba695c (R3 + R4, the icon, the last src loop,
  `VERSION` 2.5.0), 96097ce (WP-2's print witnesses wait for the slides), **419c1e0 — the frozen head** (R-199's print
  fix, PRT-V on Fable: 0 PRODUCT); lanes RS (2a9e2f7) and CONV (ace4c94) earlier. CI's `print-marking` floor: 456 at
  419c1e0, **485** with WP-3's tests (98 + 152 + 45 + 190, ci.yml and `MIN_PASSED`) — ADR-0568's archived "two modules
  … 211" and lane P's 411 are superseded. CI on 419c1e0 and on the close-out head: read it off the pull request.
- **The hand-over and the operator's test (R-202):** `session20/test-build/LODESTAR-2.5.0.zip` (sha256 `5fc11513…a9ec4`,
  its `LODESTAR.pyz` = the frozen archive, re-hashed at this writing) went to the operator with PowerShell steps; their
  words: "2.5.0 passes" (~17:28Z), the two known issues below counted as accepted. **Not reported by them** (recorded as
  not reported, not as verified): whether the Windows Desktop shows the compass; their own file with Text4 / Flag13
  beyond "everything loaded fine".
- **The close-out (lead A186's WP-3 … WP-6; WP-3, WP-4 and WP-5 each read by a verifier, WP-6 by the lead and the merge review):** WP-3 tests only (26 files; PRT-V's T1-T8 among
  them; floor 456 -> 485), WP-4 the user documents (`lodestar/README.md`, `docs/USER-GUIDE.md`, `docs/DESIGN-SYSTEM.md`, `README.md`), WP-5 ADR-0569 … ADR-0575
  and dated amendments to ADR-0541 / 0543 / 0545, WP-6 these state documents and pyproject 1.0.321.

## Known issues of 2.5.0 — disclosed, OUT of 2.5.0 (R-202 (a); README "Limits of 2.5"; ADR-0570 limit 14, ADR-0571 limit 8, ADR-0575 §7)

1. **A data date TYPED digit by digit commits a wrong date** — each keystroke submits (measured: typing 03142025 into a
   box at 12/18/2026 ends at 2026-05-18 after six requests). The released 2.4.0 does the same. Workaround: the slider
   (one request) or the calendar button (the calendar button was not driven here: UNVERIFIED). The next build fixes it
   (request item 6).
2. **A list cell's year 0002-0099** is drawn with an m/d/yy label that reads like 20yy ("0026-03-28" -> "3/28/26"), and
   "3/28/0026" is read as 2026 with no word. The released 2.4.0 does the same for all three spellings: measured for
   "1/15/0099" by WP-4, for "0026-03-28" / "Mar 28 0026" drawn by WP4-V (labels "3/28/26") and at the parser by WP5-V
   and WP-6 (`parse_date` of both archives: year 26, year 26, 2026, 2099). ADR-0570 limit 14 and ADR-0575 §7 say
   the same. POLARIS² reads lists through the same
   parser (USER-GUIDE item 12).

## NOT done — and where each is recorded

- **The merge of #738** (`main` merged into it — a merge commit, never a rebase; CI 12 / 12 on a head up to date with
  `main`; an independent review; the lead squash-merges, ADR-0564). Its state is read off the pull request.
- **The follow-up list ruled out of 2.5.0** — ADR-0575 §7 (R-194's OLD-1 … X-2, R-197's two, the operator's deferrals,
  DELIVERY-PROBE's TEXT 3 / NOTES 7-8, WP-3's two deferred rows); the stage-E backlog is
  `docs/STATE/lodestar-2.4-build/wip/notes/session20/stageF/STAGE-E-BACKLOG.md` with `EF-SCOPE.md`. The ".mpp tests
  print 'LODESTAR is stopping'" flake in long combined local runs is unexplained (R-192's hypothesis UNVERIFIED).
- **The POLARIS queue #748 and #750 – #753**, frozen since 2026-12-04 (POLARIS paused, R-142): to be merged in order when
  POLARIS resumes, not closed (R-201: 7-8 behind `main`, four red, #752 conflicts). They claim ADR-0558 (#748), 0560
  (#752), 0561 (#753), 0562 (#751), and #750 edits 0556 — list the open pull requests before numbering an ADR.
- **The POLARIS critical-path audit** waits for the operator to type **"GO"**, in a NEW session:
  `docs/STATE/lodestar-2.4-build/wip/notes/session19/CP-AUDIT/PLAN-APPROVED.md` (R-186).
- **The operator's NEXT-BUILD request** — `docs/STATE/lodestar-2.4-build/wip/notes/session20/NEXT-BUILD-REQUEST.md`:
  their 13 items (verbatim and as the lead read them) and their answers to the lead's seven questions — YES to the
  immediate driving predecessor(s), the latest STATUS date as "most recent", 9-pt marking lines on PowerPoint AND PDF,
  UID + schedule name in tables and Excel (not on bar labels), several schedules on the Timeline only, and **three
  smaller builds, each delivered for a test**: quick fixes (1, 3, 4, 5, 6, 7, 13), numbers and data (2, 9, 10), the
  interface (8, 11, 12); question 3 answered as "give the option to show manually added or not on the OnePager
  export". They leave the plan and the session boundaries to the lead and ask for VERY CLEAR instructions (when to
  close a session, when to open the next, its model and effort). Not started.
- **The repository housekeeping audit (R-201, read-only):** 17 branches without an open pull request (1 provably safe,
  `loving-euler`, 0 ahead; 6 with every PR merged but commits ahead; 7 whose PR closed unmerged; 3 never with a PR) — a
  CONTENT check is owed before any delete; this container's proxy refuses branch deletes (R-166), so the operator
  deletes from a proven list.
- **Open for the lead:** whether the build's working files (`CONTRACT.md`, `STAGE-RULES.md`, `NEXT-SESSION.md`,
  `NEW-SESSION-PROMPT.md`) are deleted — R-202 (c) keeps `docs/STATE/lodestar-2.4-build/` (the ADRs point into it) and
  does not rule those files (ADR-0575 §13; a deletion leaves ADR-0575's CONTRACT.md line citations in git history only).

## The operator's open questions — on their defaults (R-202 (d))

Drawing A for the compass (shipped); the in-page "✦ LODESTAR" / "Take a star fix" left; the day's length on a duration
extra's bar label kept — the next build moves added fields to the Excel export only, which takes those labels off the
slide. Still open from earlier: the F-1 words (R-178 answer 4) and R-180 F8 (ADR-0575 §12).

## Carried forward

- Every "DISCLOSED LIMITS" list in ADR-0569 … ADR-0575 stands; the rulings are
  `docs/STATE/lodestar-2.4-build/wip/notes/session20/LEAD-RULINGS-A186.md` (R-188 … R-204) and session 19's
  `LEAD-RULINGS-A185.md` (R-175 … R-187).
- POLARIS items after 2.5.0 (ADR-0575 §7): the installed POLARIS runs the July converter and trusts `JAVA_HOME`
  (`SF_JAVA` is the operator's workaround, R-157); `tools/mpxj/setup.*` compile without `--release 17`; POLARIS's print
  guard has no position force (R-182); POLARIS²'s MSPDI importer garbles a UTF-16 file with no mark (#748 in the queue).
- Everything in the archive's top two sections stands.
- **CI split into shards (ADR-0576, session A187, 2026-12-18):** `test` is six `test shard` jobs per Python plus a
  `test (<python>)` verdict that combines their coverage (gates 70 / 85 unchanged); `floor` is three shards plus its
  verdict; `tools/ci_shard.py --check` proves no module is dropped or run twice. The first run's wall time is UNVERIFIED.

# (prior) handoffs — archived

> The earlier handoff sections now live in **[HANDOFF-ARCHIVE.md](HANDOFF-ARCHIVE.md)** (newest-first,
> verbatim), and the full append-only per-session history is in **[SESSION-LOG.md](SESSION-LOG.md)**.
> Per ADR-0246 this file keeps ONLY the current STATUS section above, so the entire live handoff is
> small enough to read in full in one pass every session (and the SessionStart hook auto-injects it). When you
> write the next handoff, MOVE the current section to the top of `HANDOFF-ARCHIVE.md` (demote its
> heading to `(prior) Handoff`) and REPLACE the section above — do not stack another archived heading
> here. This single pointer is intentionally the only such heading in the file; the size guard enforces
> that.
