# LODESTAR 2.4 — where the build stands, for the session that picks it up (WORKING FILE: deleted at close-out)

Written by the lead of session 1 (2026-12-01 19:50Z → 2026-12-02), kept current as the session went. If the "state"
section below is older than the branch's last commit, the commits are the truth: read `git log` first.

## Session 8 (A174) — what it did (2026-12-05, from 01:15Z; the NEWEST: where it differs from Session 7 below, THIS wins)

**Testimony — check it against the API and the tree.** The lead's spine is `wip/notes/session8/S8-lead.md`; the briefs,
the builder's notes (`Ccore.md`), the lead's probe and the test build's steps (`TEST-BUILD.md`) are beside it.

- **#754's merge and `main`'s runs, read through the API (01:17Z-01:21Z):** #754 was squash-merged 2026-12-04T21:49:18Z as
  `c04193ae` (its head `6480a871`); `main`'s CI #2153 (run 47432304257): **success** (23:09:17Z); `main`'s installer-smoke #898
  (run 47432304177): **success** (21:54:30Z). `main` is `c04193ae`.
- **Step A was already done by session 7** (`dbf823d4`, 01:15:41Z) and is CHECKED here: `c04193ae` is an ancestor of the head;
  a fresh install gives fastapi 0.141.1. **The baseline regression set on `0ffe6a52`: "3324 passed, 1 skipped, 2 deselected in
  1151.93s", exit 0** — session 7's counts on `9c7c25f4`, unchanged by the merge.
- **STAGE C's CORE IS BUILT (`ced1bfd1`): one builder at high effort, 33 minutes; NO VERIFIER YET.** The operator, asked twice
  for the usage figure: "80-90 % - builder only" (01:23Z), then "Test build now (Recommended)" (02:03Z) — the verifier runs
  AFTER the reset (2026-12-10 05:00Z), before anything merges; its brief is ready (`wip/notes/session8/briefs/Ccore-verify.md`,
  for a worktree at `ced1bfd1`'s parent `7d8b0170` as the pristine side). In: the pair's gate (`reports/onepager.
  waits_for_fields`: a half-mapped pair is not compared); the form routes for `mapping` / `target` / `slack` and their fixed
  landings; `mapping` keeps what a body does not name (`add=` / `remove=`); only `action=clear` clears a target; OFF is always
  accepted; the schedule card per slot (swimlane and flag selects, "add a field", the counts line, the left-out tasks by name
  — page only); the driving-slack section (a TYPED target, named on the page; clear; two switches); ruling 15's plain lines.
  New: `tests/lodestar/test_lodestar_studio_schedule_controls.py` (27 functions, 49 ids): 48 failed + 1 passed on the old
  source, 49 passed on the new. Three pins of `test_lodestar_schedule_actions.py` moved by name (`action=clear`).
  **The regression set with it in: "3373 passed, 1 skipped, 2 deselected in 1141.09s", exit 0** (3324 + 49). The archive:
  1,688,064 bytes, 59 members, SHA-256 `9fd8b48f23c69879bf6a806fa384d9070b1368123cea3a1ca3d7513051ee4934`.
- **The lead's own checks** (S8-lead.md has each line): every changed source line read; the archive run black-box under the
  real Python 3.10 with two real .mpp by plain forms — "ALL OK"; one leak mutant killed by name by two tests; lint, types,
  bandit clean; two renders looked at. NOT run here: the browser files of `tests/web`, the whole suite, anything on Windows.
- **THE TEST BUILD was handed to the operator** (step C): `wip/notes/session8/TEST-BUILD.md` — the archive of `ced1bfd1`, six
  PowerShell steps, the three laptop notes. What comes back from the laptop is the next session's first input: whether Java
  and the converter are found on Windows, and whatever the operator's real files show.
- **Left OUT of the cut (the builder's list; all after the reset):** the script's enhancements (C1b: the new forms reload the
  page; no auto-submit; a file dropped ON a card is not taken — `lodestar_studio.js::upload` builds `FormData(zone)` and would
  THROW on a non-form drop zone: change it before a card becomes one); C1a beyond the routes (the cross-origin GET rule, a
  repeated JSON key, the Windows bind); C2b's A1 (a schedule that REPLACES a mapped one starts unmapped: every monthly
  update), A3 (a target stays 10 digits), A5, A9, A10; "use the PRIOR schedule's fields"; the picker of selected rows;
  `SCHEDULE_HELP`'s words (it still says "the Yes / No field"); C0, C1c, ruling 16 (C3, C4, C7, C8, C9), C10; every painter
  (stage D2: the slide draws no percent shading, extras or slack yet — the section says so). B11's V1 / V3 are NOT folded in.
- **UNVERIFIED (built, no test of its own):** the two-day-lengths line and its hidden "show the change"; the section of a
  restored pair; one empty slot beside a schedule (the lead's probe covers only "nothing loaded"); a card "rebuilt" or "let
  go"; the left-out list past its cap of 100; AA contrast and focus rings of the card and the section; High contrast and
  Console were saved, not looked at; 1152 x 720 not rendered.
- **A finding for the operator, said at the test build:** a .mpp with NO Flag1-Flag20 field draws nothing and cannot
  (`Hard_File.mpp` and its updates: one Text field, no Flag field; map C-M1 counted 20 of the 27 real files so). The card
  says so in one line. The plan's question L5 — also offer MS Project's own Yes / No fields — is open.
- **POLARIS stayed FROZEN:** no PR merged, no session messaged. #738 is not subscribed to (CI is read through the API).
- **AFTER THE TEST BUILD (04:45Z on; S8-lead.md has each line).** The operator: "Everything appears to work as expected so
  far. Continue" (their Windows laptop; no detail given). CI #2159 on `a569c05f`: `browser`, `cui-guard` and LODESTAR on
  Python 3.10 on Linux, macOS and Windows green; the installers' lockstep red as expected; and on `test (3.13)` alone a
  stage-B test's 15 s client time-out on the SSI pair (the call takes 5.7 s here; the same before and after stage C's core) —
  fixed, tests only: that call gets the 180 s its uploads have. **The operator on usage: Fable is at 84 % until 2026-12-10;
  the overall weekly meter was reset, so "there is plenty of headroom as long as we use other models so plan accordingly."**
  So until the reset: agents on Opus at high effort; the Fable lead validates by running; ruling 16 (numbers) is not built;
  Law 1 and the numbers get their Fable attack in stage E.

- **WAVE 2, GROUP 1 OF THE REST OF STAGE C IS IN (`07399267`, pushed 07:22Z; S8-lead.md has each line).** Built on Opus at
  high effort in three worktrees (builder, independent verifier, fixer each), carried in by the lead — every changed source
  line read, the new tests run red on the old source and green on the new, the archive rebuilt once. **D, the server's
  doors:** a GET another origin made the browser send is answered only as a link to a page (`PAGE_PATHS`, `_may_get`); a JSON
  field named twice is refused; Windows binds with `SO_EXCLUSIVEADDRUSE` and no `SO_REUSEADDR` (`_bind_options`; a no-skip
  test runs on CI's Windows runner — read that run). **A, the actions:** a schedule that replaces a schedule KEEPS its
  fields where the new file carries them (A1: every monthly update) and says so by counts; a target of 18 digits; "show the
  change" refused across two day lengths; the target's toast says why a side shows nothing; the log names the kind of a
  one-part mapping change; "Schedule cleared" / "Both schedules cleared" / "Both slots cleared". **P1, the page's hygiene:**
  every page opts out of the browser's translation; spell-check and writing suggestions off; script-only controls hide with
  scripting off and the drawer is shown; the studio's own sentences speak of a schedule's tasks. The lead fixed the one
  cross-piece break (the words census's "let go" scenario counted eight undos; A1 made that undo past the first load) and
  ruled AV-3 (an Excel list beside an empty slot keeps "Both lists cleared"). **The regression set: "3452 passed, 1 skipped,
  2 deselected in 1228.66s", exit 0.** The archive: 1,702,887 bytes, 59 members, SHA-256
  `91b5dd29f637bfaaafd5e1a34e873766f1afb2c07afbeba1f0f443cabb3b1838`. The lead's black-box probe on it under Python 3.10
  with the real `.mpp` pair: 25 checks, "ALL OK" (`wip/notes/session8/lead-probe-g1.py.txt`). UNVERIFIED: everything on
  Windows (the bind; a quick restart may open on another port), Edge honouring the opt-outs. **NEXT: G2 {S the script, W the
  reports' words} -> G3 {P2} -> G4 {Z}, the same way; then stage D2's plan. Ruling 16, stage E's Fable attack and the
  close-out wait for 2026-12-10. Three questions are with the operator (how their schedules mark One-Pager tasks; a second
  start's port; Edge's translate bar and "related matches").**

- **WAVE 2, GROUP 2 IS IN (`2a174f99`, pushed 08:54Z).** **S, the script:** a schedule's forms are live calls (no page
  load per press); a select commits by itself; a choice made while a call is in flight waits its turn; a choice made while
  its slot's schedule is being replaced (undo, redo, clear, swap, example, upload) is NOT sent and a toast says so (the
  verifier's best find: it used to land on the wrong schedule); a swap keeps what is open, typed and focused; a file
  dropped on a slot's card lands in that slot; the tour opens over the first slide only. **W, the reports' words:** of a
  schedule the sentences count tasks, never rows ("the selected tasks do not fit one page"); an Excel list and a mixed pair
  keep their bytes. **The regression set: "3484 passed, 1 skipped, 2 deselected in 1240.35s", exit 0.** The archive:
  1,714,917 bytes, 59 members, SHA-256 `03d5a9ba9266240a580f6ae3ff2139c7ff9412d321fc7f07b85e3c4466bbfd5b`. The lead's
  real-browser probe on it (the real `.mpp` pair, scripting on): 12 checks, "ALL OK" (`lead-probe-g2.py.txt`).
  **CI #2163 on group 1 (`534b33c5`): the Windows job ran the new bind test — "11 passed", no skip.** UNVERIFIED: keyboard
  use of an open select list on Windows / macOS; Edge itself. **A hook re-stamped the one unpushed commit as
  `noreply@anthropic.com` (GitHub's Verified mark); commits from here on are made with the session's `GIT_AUTHOR_*` /
  `GIT_COMMITTER_*` unset; pushed history is untouched.**
- **WAVE 2, GROUP 3 IS IN (`4425f07f` + the pin commit after it, pushed).** **P2:** "Use the PRIOR schedule's fields" in one
  press; the picker of the target (the tasks the CURRENT schedule SELECTS, never the schedule's tasks; 300 at most; a line
  by Unique ID alone where the target in force is not one of them); what the tables do with an extra field the other slot
  lacks; the help's words; 18 digits; "an 8-hour day"; "Compared tasks —" and a caption that wraps; tests for every state
  the core left untested, AA and focus rings. **The regression set: "12 failed, 3509 passed" — all twelve one stale caption
  key in `tests/reports/test_onepager_schedule_tables.py`, fixed by the lead (tests only; that file "15 passed"); the whole
  set was NOT re-run by the lead after that one-file fix — Z's gate runs it.** The archive: 1,722,910 bytes, 59 members,
  SHA-256 `7c8e6f0510ea5c24c57be13c4bf34ffae9a424d66195c233b50eb946740da897`. The lead's probe on the real pair: 12
  checks "ALL OK" (`lead-probe-g3.py.txt`). STILL UNVERIFIED: a slack NUMBER shown on the real `.mpp` pair.
- **G4 = Z (the whole page: tests only) is IN — `254ea1f9`, pushed 12:07Z.** Three new files: `tests/lodestar/schedule_page.py`,
  `test_lodestar_schedule_page.py` (505) and `test_lodestar_schedule_page_browser.py` (162): 31 states, every option a
  control or one plain line (ruling 15), every control does its job or says why, the two doors, what a GET shows and what
  one POST can put on a page (Law 1), print, the four views, focus, the keyboard. **The regression set, by the lead: "4188
  passed, 1 skipped, 2 deselected in 1508.88s", exit 0** (it also closes group 3's open point). No source moved; the archive
  is still 1,722,910 bytes, SHA-256 `7c8e6f05…`. Z found ten things (ZF-01 … ZF-10: `wip/notes/session8/wave2/g4/`); the
  lead's rulings on each are in S8-lead.md. **ONE IS A NUMBER AND WAITS FOR THE LEAD'S OWN MODEL (stage E): ZF-09 — the
  page's headline says "400 activities on one slide" of a schedule whose slide leaves 285 off and draws 115
  (`web/onepager.py`, shared with POLARIS²; an Excel list that does not fit says the same).**
- **G5 = F (the fixer of Z's findings) is IN — `ab48e3ec`, pushed 13:35Z. STAGE C IS BUILT BUT FOR RULING 16.** Words
  and tests, no number moved, an Excel list's bytes did not move (the verifier compared 14 states' exports: 0
  differences). What changed for the analyst: across two day lengths the page says the change is not computed while its
  switch is ON; a schedule says "1 swimlane"; with scripting off the dead "Choose a file" buttons are hidden and one line
  says why the slide frame is empty; "Driving slack needs a schedule in both slots". The whole-page walk now READS what
  every press said (Law 1). The lead's own fix: `var(--text)` was defined nowhere (three rules) — now `--text-primary`,
  with a guard. **The archive: 1,725,242 bytes, 59 members, SHA-256
  `22e131909f21ff3748dd584713f03f82dc9eb5474bc4dbee24a7366f4f25affd`. The regression set: "4227 passed, 1 skipped, 2
  deselected in 1555.01s", exit 0; the product's eleven files "218 passed".** A driving-slack NUMBER was SEEN on the real
  pair for the first time (15 rows for target Unique ID 5603, two decimals, signed changes) — **whether the numbers are
  RIGHT is NOT checked: stage E.** Details: S8-lead.md, its entry of 12:55Z.
- **STAGE D2's PLAN IS WRITTEN, ATTACKED AND REVISED — `wip/notes/session8/plan9/` (`D2-PLAN.md`, `REVISION-D2.md`, six
  briefs, two maps). NOTHING OF IT IS BUILT.** Six sub-stages: D2a (layout) -> {D2b oracle, D2t tones, D2c PowerPoint /
  PDF} -> D2p (the three browser painters) -> D2e. BEFORE D2a IS CUT, THE LEAD: reads the plan and the six briefs whole
  (only the revision and section b.2 were read), re-runs their load-bearing lines on the tree as it then is (the plan is
  about `254ea1f9`; group 5 has since changed `size_notes`, the subtitle and three sentences of the studio), rules on
  L2 … L5 and on **L6 — the lead's own flag: the plan ends a bar's finished part at percent x calendar length and says
  the reader holds no Stop date; `reports/schedule_read.py` DOES list `Stop` and `Resume` as standard fields** — and has
  the operator's answers to O1, O2 and the lead's O3 (asked 13:36Z). D2's NUMBERS and LAW 1 items are re-checked by the
  lead's own model before anything merges.
- **THE OPERATOR HOLDS A NEW TEST BUILD (`ab48e3ec`; `wip/notes/session8/TEST-BUILD.md`, first section), given 13:36Z.**
  **WAITING FOR 2026-12-10 (Fable): ruling 16 (numbers), ZF-09 (the headline's count), whether the slack numbers seen on
  the real pair are right, stage E (the Fable attack on Law 1 and the numbers; the re-check of everything Opus built),
  stage F (close-out). Nothing merges before. POLARIS stays FROZEN.**
- **THE OPERATOR ANSWERED THE SIX QUESTIONS (23:38Z; rulings 19-24 in CONTRACT.md, verbatim there):** a Flag field ("a
  Yes/No choice"); a custom Desktop icon for the new version (MADE: `wip/notes/session8/test-build/`, given 23:43Z); Chrome
  is the default browser (Edge not tried: stage E's browser checks go to Chrome first); the finished part of a bar = a
  lighter shade plus a thin line (A); **extra fields give way first and NO TASK IS DROPPED — a second page, only when one
  cannot hold them (NEW SCOPE)**; **the finished part ends where MS PROJECT's own bar ends (Law 2 — percent x calendar
  length is not the rule; what MS Project draws to is still to be established).** STILL OPEN WITH THE OPERATOR: the port
  on a second start (they will try it with the icon); Chrome's translate offer; and three points on the second page
  (the order; more than two pages; Excel lists too).
- **THE OPERATOR'S SECOND MESSAGE (~23:55Z; rulings 25-27 in CONTRACT.md):** the test build's Desktop icon works on their
  Windows laptop; **the port is the SAME (47810) on a second start** (the Windows bind's open point is settled there);
  **a label never loses a field — the output goes to another slide (25, superseding "extras give way first"); as many
  slides as the tasks need (26); Excel lists too (27).** STILL OPEN WITH THE OPERATOR: Chrome's translate offer; later,
  one bar compared by eye in MS Project.
- **SO THE WORK AFTER STAGE C IS NOW (nothing of it built):** (i) stage D2 as planned in `plan9/` BUT with `progress_x`
  MS Project's (ruling 24: b.2 falls) and with NOTHING giving way (the plan's O2 default "left off by name" and the
  operator's first "B" both fall); (ii) a new stage, MORE THAN ONE SLIDE, for every document — the layout, the five
  painters, both exporters, the page's preview, print, the record, links whose ends land on different slides, Compare,
  POLARIS²'s shared One-Pager code; "left off the slide, named below" (ADR-0545) ends. **THE TWO MAPS ARE IN `wip/notes/session8/plan10/maps/`** (MS Project draws
  progress from Actual Start to Complete Through; every in-progress task of the two real files carries `Stop`; percent x
  calendar length is a day or more off on nearly all of them; one slide holds 115 rows at the smallest sizes). **THE PLAN IS BACK
  (01:09Z of 12-06) AND KEPT IN `wip/notes/session8/plan10/`** — `PLAN-10.md`, `REVISION-10.md` (18 attack findings:
  17 accepted, 1 in part), 24 briefs + `_COMMON-10.txt`, four notes. 19 sub-stages in 9 groups; estimate 40 to 80
  agent-hours and 14 to 27 hours of wall time. The lead re-ran its load-bearing lines on its own copies (S8-lead.md,
  01:11Z entry: capacity 59 / 54 rows, UID 6997's dates and fraction 0.7376, the Stop-versus-walk census, the split
  counts, the byte pins with a red twin of the lead's own) and RULED: Q2 falls (nothing drawn under 5.0 pt in the
  paged path — `P1a.md` must be changed before group 1 starts); Q6 (LAW 1: the record's "Done part" cell) stays open
  until group 2's carry-in; POLARIS² stays as it is (frozen — not asked). **NOTHING IS BUILT, AND A174 NO LONGER
  LEADS: at 01:07Z of 12-06 the operator chose session A175 (`session_01DbUKyy8J4S1Vw9LizPRXY6`, on Opus, started
  23:40Z from NEXT-LEAD-PROMPT.md) to lead, and at 01:13Z ruled "Finish plan10 first" for A174 — both read from A175's
  record and session events, not typed to A174. A174 pushed plan10 and STOOD DOWN; it never showed the plan to the
  operator and asked nothing more. A175's spine is `wip/notes/session9/S9-lead.md`; it holds two plans of its own
  and compares them with plan10 before building. What A174 would check first in that comparison: S8-lead.md, its
  last entry (six points).** The 24 briefs were NOT read by A174's lead.
  ASKED OF THE OPERATOR 23:59Z: one bar by eye in MS Project (Unique ID
  6997 of `Large Test File.mpp`: about 7 Feb 2025, 9 Dec 2024 or 8 Jan 2025?) (not yet answered). **RULING 28 (answered ~00:00Z of 12-06): the text
  stops shrinking at a readable size, a 5.0 pt label — about 59 rows a slide — and the rest goes to another slide; so a
  DENSE Excel list that 2.4.0 squeezed onto one slide now comes out on more than one. The planning run was restarted at
  00:02Z with it.**
- **THE LEAD'S CONTEXT stood at 71 % at 13:34Z. A FRESH LEAD SESSION is the cheaper way on: start it with the prompt in
  `wip/notes/session8/NEXT-LEAD-PROMPT.md`.**

## Session 7 (A173) — what it did (2026-12-04, from 18:08Z; where it differs from Session 6 below, THIS wins)

**Testimony — check it against the API and the tree.** The lead's spine is `wip/notes/session7/S7-lead.md` (times read off
`date -u`); every brief, map, plan and agent note of the session is beside it. Written 22:02Z.

- **UPDATE 2026-12-05 01:18Z (the NEWEST; it wins over the bullets below).** The operator resumed session 7 once ("Continue with
  work pertaining to Lodestar and my previous request"; the Finish Variance check in MS Project is DEFERRED: "We can come back to
  that later"), then said "Actually stop. I will start a new session." What that resume did: **`main` @ `c04193ae` IS merged into
  #738 as `dbf823d4`** (one conflict, `docs/STATE/LESSONS-LEARNED.md`: both Part VIII entries kept, this branch's first; the
  archive unchanged and current, 1,649,073 bytes; the environment re-installed: fastapi 0.141.1; the state documents, standing
  rules, dependency bounds, Law-1 transaction log and installer tests: 154 passed, 3 skipped, 1 failed — the installers'
  lockstep, this branch's expected red; whole-tree ruff and ruff format exit 0). The product version on this branch is now
  1.0.313. `main`'s CI #2153 for `c04193ae`: **success** (23:09:17Z). The regression set on the merged tree was started and
  STOPPED unfinished at the operator's "stop": A174 runs it as its own baseline. **C-CORE's briefs are WRITTEN and NOT
  launched:** `wip/notes/session7/briefs/Ccore.md` (one builder) and `Ccore-verify.md` (one verifier), for a worktree at
  `dbf823d4`. **The usage meter changed:** `get_session`, read between 01:16Z and 01:18Z, said `seven_day_overage_included` / `allowed_warning` (it said
  `allowed` all of 2026-12-04) — the weekly limit is near, and extra paid usage may be switched on: ask the operator for the
  percentage and a go or a wait BEFORE any agent starts.
- **HAND-OFF.** Session 7 hands LODESTAR 2.5.0 and the merge-coordinator role to session A174 EARLY, at the operator's approval, to
  save the weekly allowance. The kickoff: `wip/notes/session7/A174-KICKOFF.md`.
- **THE SAVING RULES — the operator's approval ("Approve plan (Recommended)", ~21:29Z); they bind A174 until the reset, 2026-12-10
  05:00Z.** At ~21:20Z the operator read 72 % of the weekly allowance used, most of it in session 7. (1) POLARIS is FROZEN after
  #754: merge nothing else, send no "your turn" message, redo no catch-up, until the operator says or the reset. (2) A fresh lead
  session (this hand-off). (3) Agents at `effort: high`, not max; the strongest model for anything that touches numbers or Law 1.
  (4) A cheaper model for chores only (running suites, reading logs, drafting documents): ADR-0240 allows it. (5) Spend what is
  left on stage C's CORE — the analyst can pick the fields and the target — then the TEST BUILD for the operator's laptop; stages
  D2, E and F wait for the reset. Session 7's rough estimate, not a measurement: one agent run at max effort cost about 3 % of the
  week (wave 5: 2.68 M subagent tokens for four agents). `get_session` showed only `seven_day` / `allowed` all day: ASK the operator
  for the percentage before any fan-out. One verifier per stage, not per sub-stage. Do not wake idle sessions with messages.
- **The branch.** After `0fa9be0a`, in order: `c153ff6c` the contract (G34's reading; D5 amended for rulings 15 and 16) ·
  `a041902d` + `c86d88c9` session A172's late hand-over (the traps, below) · `c912b3e9` B10fix · `9c7c25f4` B11 · `1266c024`
  session 7's notes · this commit (R-L1 in `CONTRACT.md`, this section, the kickoff). The regression set (`tests/reports
  tests/lodestar tests/web/test_monolith_split_contract.py -k "not pdfdetach"`): baseline on `c153ff6c` "3222 passed, 1 skipped,
  2 deselected in 1022.32s"; on `9c7c25f4` "3324 passed, 1 skipped, 2 deselected in 998.00s". The archive is current (1,649,073
  bytes, 59 members). LODESTAR's `VERSION` is still "2.4.0"; the product is 1.0.312 on this branch.
- **`main` is `c04193ae`** = #754, the hotfix (`fastapi>=0.110.2,<0.142`, ADR-0563, v1.0.313), squash-merged by the lead at
  21:49:18Z (parent `34fdf5a4`; squash tree `bb0e92a7` == its head `6480a871`'s; all 11 checks green; an independent review
  MERGE-WITH-NOTES on `e7fa023d`; the lead's two documents-only corrections `4a8c207c` and `6480a871`, each reviewed). `main`'s
  installer-smoke #898 (run 47432304177) for it: **success** (read 22:01Z); `main`'s CI #2153 (run 47432304257): IN PROGRESS then —
  the next work commit owes its conclusion and #754's merge record. **#738 has NOT merged `c04193ae`: do it first** (a merge
  commit; the hotfix's reviewer dry-ran it on `e7fa023d` and met ONE conflict, `docs/STATE/LESSONS-LEARNED.md` — keep both entries,
  newest first; then `build_lodestar.py --check`), then re-install (`pip install -e '.[dev,browser]'`: fastapi drops to 0.141.1).
- **Stage B is BUILT; its hardening is paused.** B11 (the words) is in: the helper `words()` in `reports/onepager.py`, the census
  `tests/lodestar/test_lodestar_schedule_words.py` (92 tests, a live server, exports read inside their containers). Its verifier
  ruled PASS-WITH-ISSUES: V1 three sentences of a schedule pair still say "row(s)" / "list" (`onepager_compare.py` ~:723 and
  ~:1721; a DATA caption in `lodestar_studio`); V2 15 surviving mutants (test gaps); V3 loose "list" / "rows" wording — RULED by
  the lead: a schedule is not "a list" and holds no "rows"; fix it where the function can know the document; V4 nothing to
  build. B10fix (tests only) is in. B7b is in, with TWO verifiers' findings (both PASS-WITH-ISSUES): no committed twin test ties
  the bridge's rule to the product's; the naming is unpinned for the third refusal form; an unset PATH; the 40-link boundary;
  D-L1, a non-UTF-8 byte in a passed-over setting answers HTTP 500. **PAUSED at the saving rules (stopped mid-run):** B11fix
  (brief `briefs/B11fix.md`, notes `B11fix.md`, a one-file patch `B11fix-worktree-PAUSED.patch`) and B7bfix (brief `briefs/
  B7bfix.md`, notes `B7bfix.md`; nothing edited). The lead's advice: fold V1 / V3 into stage C's builder (the same files); keep V2
  and B7bfix for stage E, after the reset.
- **Stage C is PLANNED, not built.** Four maps (`maps/C-M1.md` … `C-M4.md`), the plan (`plan/STAGE-C-PLAN.md`: fifteen sub-stages
  in six groups, a brief each under `plan/briefs/`), three attacks and the revision (`plan/REVISION-C.md`: 37 findings accepted,
  none refuted). The planning workflow ended at 22:02Z (nine agents, 5.06 M subagent tokens); the branch holds its final files.
  **What the maps found that the lead must not lose:** nothing of D5's page exists yet — an unmapped schedule (every real
  upload) shows the empty studio with no way to choose fields; a `mapping` body is the WHOLE mapping; a checkbox with a hidden
  "off" works without scripting and is INVERTED with it — build switches as submit buttons or selects (C-M1). A client with no
  browser header reads and drives everything on the released 2.4.0 too, the marking and Quit included; POLARIS² sends NO
  `Cache-Control`, and its pages WERE found in Chromium's disk cache — a product finding for the operator, not fixed here
  (C-M2). For ruling 16: every stored `FinishVariance` in the corpus is MPXJ's own calculation, not MS Project's, so nothing
  here is an MS Project oracle; on the task's own calendar LODESTAR's rule matches MPXJ's figure, on the project calendar 5 %
  of rows differ — only MS Project on the operator's machine settles which rule is right (the plan's question O2, a
  fifteen-minute check the operator can make during the freeze) (C-M3). **R-L1 is RULED**
  (`CONTRACT.md`, after G51; the plan's section 2.1 is its full text). The plan as written costs about thirty agent runs: under
  the saving rules A174 does NOT run it whole. **C-CORE — the lead's cut; A174 may adjust it after reading the plan:** ONE builder
  and ONE verifier at high effort for what a test build needs: the pair's gate (no comparison while a schedule waits for its
  fields — today a half-mapped pair draws "0 slipped … 9 removed": C2a); the form routes over B9's actions as they are (C1a's
  routes); the schedule card with the swimlane and flag selects, "add a field" and the counts (C5a and the plain part of C5b); the
  driving-slack section with a TYPED target and the two switches (C6); ruling 15's one plain line where an option is hidden — every
  control a plain working form. The script's enhancements (C1b), the instruments (C0), the page's hygiene (C1c), ruling 16 (C3,
  C4, C7, C8, C9) and the whole-page census (C10) wait for the reset. The plan's questions for the operator (its section 5,
  O1-O6) are NOT asked yet: O3 and O5 before ruling 16 is built; O1 is R-L1's key.
- **For the operator's laptop — say each at the test build.** (a) R-L1 (4): a browser's own features can send what a page shows or
  what is typed (Microsoft Edge: Find on page's related matches, Translate, writing assistance) — an InPrivate window, or those
  features off; true of POLARIS² and LODESTAR 2.2-2.4 today as well; UNVERIFIED on their machine. (b) #754: an update made over an
  installed v1.0.312 keeps the `opentelemetry-api` already there (never imported): `pip uninstall opentelemetry-api` in that
  environment, or a fresh install. (c) Java: Microsoft OpenJDK 17.0.19 at `%LOCALAPPDATA%\Programs\Microsoft\jdk-17.0.19+10`
  (Session 6, below); B7b's verifier, SIMULATED only: on Windows a `java.exe` in the working folder hides PATH's Java, unnamed
  (D-W1). `wip/notes/session6/JAVA-ON-WINDOWS.md` was NOT read by session 7.
- **Stage E's list grows by:** B7b's D-P1, D-W1 and D-S1 (`lodestar/shortcut.py` runs a working-folder `gio`; #753 changes that
  file on `main`); B11's V2; the paused B7bfix; and `tests/lodestar/test_lodestar_py310.py::
  test_mutation_a_3_11_behaviour_on_the_upload_path_fails_only_the_run_on_3_10`, which lost a race on macOS once
  (`ConnectionResetError`; run 47407630669, job 145302470719; green on the two runs around it). The operator allowed ONE re-run,
  which was not needed (a new push re-ran the job). If it fails again: the root cause first, then the operator.
- **The merge coordinator's state.** POLARIS is FROZEN (above). The sessions: A171A-A-C `session_01DbUKyvsZURYjtjJUB1VVo7` (#751),
  A171A-A-A `session_01DbUKyxboFSPZDWvjcuj517` (#752) and A171A-A-D `session_01DbUKywUvUSiHqWaa77AqLw` (#753) were told at 18:34Z
  to push nothing until a "your turn" message and to write "READY FOR A173 TO MERGE" — that line now means A174; A171A-A-B
  `session_01DbUKyvRd1ZXR4C2E3DtJqD` (#750) waits for the operator's own Windows run; A172 `session_01DbUKyxqAg2gPoLpruaexbx` was
  asked at 19:25Z to push nothing more. When the freeze lifts each PR merges `main`; by its tree today #748 @ `e3e940f5` declares
  1.0.313 (A172's catch-up, pushed 18:48Z: it must take 1.0.314), #751 holds 1.0.314 (then 1.0.315), #753 1.0.315 (then 1.0.316),
  #752 no version; ADRs 0558 / 0562 / 0560 / 0561 stand; the next free ADR is 0564. Owed to POLARIS after the freeze, a PR of its
  own: the closure guard (#754's one test probes only 0.142.0, and nothing reads the wheel's `Requires-Dist` or the resolved
  closure — the review's N4 and Codex's finding). Codex's one finding on #746 (the upload error is cut at 160 characters) is what
  #751 fixes.
- **The operator's words this session.** "rerun, once. If it fails again I look for the root cause and come back to you."
  (19:52Z, the macOS job). "Approve plan (Recommended)" (the saving rules). On the stop hook's request to rebase, the operator
  asked whether the rule should change; the lead advised no — the commit identity comes from the cloud environment's
  `GIT_AUTHOR_*` / `GIT_COMMITTER_*` variables, which outrank `git config`, so the hook's recipe would re-stamp the same identity;
  `main`'s ruleset asks for no signature; a squash is signed by GitHub — and the rule stands: never rebase, never force.
- **Traps this session paid for.** A172 kept running after it "stood down": it opened #754 (18:25Z), pushed #748 (18:48Z) and
  pushed to THIS branch (19:17Z) — list the open PRs and run `git ls-remote` before building what a hand-off says is missing, and
  expect a late push. An agent inside a workflow takes no message: stop the workflow and relaunch it. A workflow runs TWO agents
  at a time on this 4-CPU box. The lead's own documents-only correction to #754 shipped three false clauses ("CI installs real
  poppler": no workflow installs poppler's tools; "the skips are playwright-gated": 514 of 523 were; "never measured": the figure
  was in the PR's description) and cost a CI round: have a correction reviewed BEFORE it is pushed. Three time stamps were written
  ahead of the clock and corrected. `list_sessions` costs about 5,000 tokens of context and `get_session` about 2,500.
  `rerun-failed-jobs` is refused while its run is in progress. The stop hook nags about unpushed commits and untracked files at
  every stop: commit and push early.

## Session 6 (A172) — what it did (2026-12-04, from 10:28Z; the NEWEST: where it differs from Session 5 below, THIS wins)

- **UPDATE ~18:40Z — A172 STANDS DOWN (the NEWEST).** B7b is IN (`b2397474`: the bridge's Java lookup absolute-only; 16
  red on pristine -> 321 green; lead mutant red; its verifier did not finish). NOT carried in, so A173 re-runs them:
  **B11** (brief: wip/notes/session5/briefs/B11.md, plus the owed false sentences listed in this section) and **#748's
  final catch-up** (A172's local merge commits in its container are lost: redo it from main — v1.0.314 after the hotfix —
  by wip/notes/session6/748.md's rules R1-R8 and 748-verify.md's D1/N1/N2). The hotfix PR is opened by its own agent.
  The orchestrator role passes to A173.
- **UPDATE ~18:25Z (A172; the NEWEST — it wins over the 18:10Z bullet).**
  - **`main` is RED from outside:** `opentelemetry-api` 1.46.0 (PyPI, 2026-12-04T17:20:17Z, verified) breaks every FRESH
    install through fastapi 0.165.1 (every request HTTP 500; reproduced by #751's session; installer-smoke `linux` on
    `34fdf5a4`). The operator's "rerun" of that job will fail the same way. At the operator's word A172 launched a hotfix
    agent: branch `claude/hotfix-fastapi-otel-bound`, `fastapi<0.142` (the repo's recorded plan; no opentelemetry), red then
    green on fresh installs, v1.0.313, ADR-0563, opened as a DRAFT PR. **A173 merges it FIRST**; then the numbers shift:
    #748 v1.0.314, #751 v1.0.315 (ADR-0562), #753 v1.0.316 (ADR-0561). If no such PR exists, build it first.
  - **The operator's laptop (their PowerShell, 2026-12-04):** POLARIS uses
    `%LOCALAPPDATA%\Programs\Microsoft\jdk-17.0.19+10\bin\java.exe` (Microsoft OpenJDK 17.0.19), and it RUNS there
    (`java -version` printed) — not the Temurin 21 zip. LODESTAR's bridge scans `%LOCALAPPDATA%\Programs\Microsoft\*`, so it
    should find the same Java; UNVERIFIED end to end, and the bridge must also find an `mpxj` folder (G6: beside LODESTAR.pyz;
    POLARIS's copy is `%LOCALAPPDATA%\ScheduleForensics\tools\mpxj`) — the test build (step D) settles both.
    Research: wip/notes/session6/JAVA-ON-WINDOWS.md.
  - **Verifiers that finished after the draft:** B10 PASS-WITH-ISSUES — test gaps V3/V11 (the bound must look at every
    document of a Compare cache key), V2/V2b (the task cap on an MSPDI with no XML namespace), V1 (the cap sentences at
    their real values); findings for stage E: the element cap does not count attributes (+1,578 MiB on a 64 MiB
    attribute-heavy file) and the REAL 2,126-task file holds the session lock 9.95 s in layout (a freeze the operator
    will feel). B5 PASS-WITH-ISSUES — D-1 is the F1 fix already in `9f0a4564`; P-1 (a Compare row past the window carries
    no current record in the deck) and P-2 (the change summary's tie order) are pre-existing, stage E.
- **UPDATE ~18:10Z (A172, after this section was drafted; the NEWEST).** Pushed `e5b3037d` (B5, B10, B5's F1 fix,
  B9's test fix, rulings 15-18; the LODESTAR regression set 3,212 passed) and merged `main` @ `34fdf5a4` (#747, #749, #746)
  into #738 as `a3552ba3` (one LESSONS-LEARNED conflict; 316 passed incl. the bridge's twin tests against #746's code), so
  #738's CI runs again. `main`'s installer-smoke `linux` failure on `34fdf5a4` (HTTP 500 for /static/app.js; the same tree
  passed on the PR) was re-run ONCE at the operator's word ("rerun"): read run 47389112603 attempt 2 before any POLARIS merge.
  In flight when this was committed, in A172's container only: wave 5 (B11, B7b + verifiers), #748's final catch-up
  (wt/748), the Java-on-Windows research. If no later UPDATE says they were carried in, A173 re-runs them (B11's brief:
  wip/notes/session5/briefs/B11.md; B7b's scope: below and wip/notes/session6/rv746.md).

**Testimony — check it against the API and the tree.** Each SHA, head, check and count below was read from the tree,
`git ls-remote` or the REST API at the time stamped, or comes from this session's notes: the lead's spine
`S6-lead.md`, `COMMON-S6.md` and one note per stage and per verifier (`B4.md`, `B4-verify.md`, … `rv746.md`), written in
the container's scratchpad (`/tmp/claude-0/s/860729141718/scratchpad/build/`). Where they are not committed beside this
file under `wip/notes/session6/`, they died with the container and this section is the whole record.

- **UPDATE 17:38Z — HAND-OFF (drafted from 17:38:39Z by `date -u`; the lead re-stamps it by the clock when it commits
  it): session 6 ends here; the NEWEST; it wins below.** The lead of session 6 (A172) hands stage B's last two
  sub-stages, stages C, D2, E and F, and the merge-coordinator role to session A173.
  - **The branch at drafting.** Local HEAD `e5b3037d`. `git ls-remote` at 17:31:18Z: `claude/nice-fermi-vwsjau` =
    `24e70cb3`, so the last five commits (`b7a2c58e`, `f508df14`, `9f0a4564`, `1b59ed73`, `e5b3037d`) were LOCAL ONLY;
    the lead pushes them once its regression run on `1b59ed73` (`regress-wave4.log`, ~80 % at 17:38Z) is green. A173:
    `git log origin/claude/nice-fermi-vwsjau` must contain `e5b3037d`; if this section is on the branch, it does.
    The archive is current on the tree (`build_lodestar.py --check`: 1,602,626 bytes, 17:3xZ); LODESTAR `VERSION` is
    still `"2.4.0"`, the product `1.0.309`, the highest ADR on the branch 0557. `main` is `34fdf5a4` (#746, v1.0.312,
    ADR-0556; `git ls-remote` 17:40:16Z).
  - **`main`'s own installer-smoke `linux` job FAILED on `34fdf5a4`** (run 47389112603, job 145237361997, 17:38:12Z-
    17:39:21Z): the installed v1.0.312 answered "static asset: HTTP 500" for `/static/app.js`, exit 22. The same tree
    (`3ecd3b9c`, #746's head `748d5cbd`) passed that job on the PR at 15:49:20Z, and `5b907599`'s passed at 12:48:20Z,
    both with the runner's Python 3.14.4 — the cause is UNVERIFIED (a flake or the environment, not a code change, by
    that comparison). A job that RAN and failed goes to the operator first: the standing re-run OK does not cover it.
  - **#738 HAS HAD NO CI SINCE `c67e281f`.** `main` merged #749 (`5b907599`) at 12:47:31Z and `git merge-tree` shows
    #738 conflicting with it — and with `main` `34fdf5a4` (17:4xZ) — in ONE file, `docs/STATE/LESSONS-LEARNED.md`;
    GitHub runs no `pull_request` workflow while a PR conflicts, so `2e995b52`, `f0f630b8` and `24e70cb3` carry no check
    run at all (REST, 17:3xZ). The last run, on `c67e281f`: `floor`, `test (3.11)` and `test (3.13)` red ONLY on
    `tests/installer/test_installers.py::test_embedded_wheel_is_in_lockstep_with_the_source_tree` (the expected
    close-out red), each "1 failed, 8524 passed, 606 skipped, 104 xfailed" by its own log line; `test (3.11)` took
    1:33:46. Everything since rests on the lead's local runs (below). Merge `main` into #738 early (a merge commit:
    keep both Part VIII entries, newest first; run `build_lodestar.py --check`, rebuild if stale, never pick a side).
  - **Committed this session, in branch order.** Each carried in by the lead's `carry.sh` (the worktree's diff applied
    to the main tree; the stage's named tests on the tree and on the pristine `src` at `bc5728d4` — red there, green
    here; the archive rebuilt and `--check`ed; the whole-tree `ruff check .`, `ruff format --check .`, mypy and bandit)
    plus one mutant of the lead's own; from 14:30Z the LODESTAR regression set (`tests/reports tests/lodestar
    tests/web/test_monolith_split_contract.py`, `-k "not pdfdetach"`) ran ONCE on the combined tree before each push:
    `f0f630b8` "3128 passed, 1 skipped, 2 deselected" (24:42), `24e70cb3` "3169 passed, 1 skipped, 2 deselected"
    (22:56). The red/green counts are the lead's carry figures (its summaries print to the console, not the logs).
    * `bc5728d4` (10:31Z) `main` @ `676ee840` (#745) merged in; one conflict, Part VIII, both entries kept.
    * `c67e281f` the operator's rulings 12-14 recorded verbatim in `CONTRACT.md`.
    * **B6** `cdd083cc` — the tables carry the three slack columns, the extras' pairs and a change's signed form. Lead
      mutant: the change's sign flipped → 6 red. Verifier PASS-WITH-ISSUES: three test gaps (MV-G selection order,
      MV-H empty Excel cell, MV-I em dash in the drawer), the code right on all three.
    * **B8** `a281479a` — intake sniffs a file by its bytes (new archive member `lodestar/intake.py`, 58 → 59
      members), caps each route, reads one schedule at a time, refuses a slot that moved. Lead mutant: dropping the
      UTF-16-BE mark SURVIVED (a fifth test gap; the code right). Verifier PASS-WITH-ISSUES: 6 of 17 mutants survived.
    * **G51** `2e995b52` — ruling 13: task 0 is left out by its Unique ID under a sixth kind, `project`, never drawn,
      its Title in no document; G51-fix's boundary patch to `web/lodestar_schedule.py` applied with it; `CONTRACT.md`
      G35 amended for the sixth reason. Lead mutant: the Title kept in a left-out name → 5 red.
    * **B6fix** `85a63599` — MV-G/H/I killed, and G51's two stale SSI pins moved 2126 → 2125 with task 0 asserted
      absent (2 red → 15 green; lead mutant: a missing extra written as "" → red). See the traps: the carry-in of G51
      had not re-run B6's files, so `2e995b52` was pushed with these two pins red.
    * **B8fix** `f9bbc3e7` — every B8 survivor killed by name, and the lead's G31 ruling built (5 red on the code
      before → 293 green; lead mutant: the generations aliased, not copied → 25 red).
    * **B4** `e5f8725a` — the record, format 4, through the JSON door and the Excel carrier, with B4's door patch to
      `web/lodestar_actions.py` (88 red on pristine → 214 green; lead mutant: format 3 accepted → 10 red). Verifier
      PASS-WITH-ISSUES: 6 survivors (V04 V06 V09 V10 V12 V15), a carriage return lost at the Excel door, shape and
      percent "" accepted.
    * `f0f630b8` `CONTRACT.md`: G31's snapshot ruling and G46(g)'s measured gate hold (about `BODY_DEADLINE_S` +
      `TIMEOUT_S`, not the larger of the two).
    * **B4fix** `dee654ae` — the six survivors killed, "" shape / percent refused by name, a CR written `&#13;` by
      `reports/xlsx.py` (103 red → 193 green; lead mutant: CR written as `&#10;` → 2 red; of the 125,416 strings the
      writer emitted across 170 xlsx-touching test files, none of the 125,404 without a CR moved).
    * **B9** `24e70cb3` — the actions `mapping`, `target`, `slack`, each one undoable, logged step; a Compare load
      adopts the pair's state (87 red → 303 green; lead mutant: a mixed pair allowed to set a target → 2 red).
      Verifier PASS-WITH-ISSUES: D1, mutant V02 (a re-keying mapping logged as two steps) survived.
    * **B5** `b7a2c58e` — a deck that lost its record restores as the schedule it was: shapes, percents, what it lost
      named. Carried in BEFORE its verifier ended (122 red → 196 green; lead mutant: `prior_percent` ignored → 2 red).
      Its verifier then ruled PASS-WITH-ISSUES, 16 of 16 own mutants killed; its D-1 is B5's F1, fixed next.
    * **B10** `f508df14` — bounds: at most four schedules held (`MAX_HELD = 4`, the walk in
      `lodestar_history.History._bound`), a task cap of 200,000 and an element cap of 5,000,000 in
      `schedule_read._parse_document`, every owed measurement taken. Carried in before its verifier (16 red → 401 green;
      lead mutant: `MAX_HELD` set to 5 → 5 red).
    * **F1** `9f0a4564` — B5's patch: a schedule rebuilt from its deck says "the fields this slide was drawn with are
      not known", not "Nothing is drawn yet" (2 red → 53 green).
    * **B9fix** `1b59ed73` — a mapping that re-keys a link is one step and one undo takes both back, on both pages
      (red under V02 and its Timeline twin V02t, by name; 77 green).
    * `e5b3037d` the operator's rulings 15-18 recorded verbatim in `CONTRACT.md`.
  - **IN FLIGHT at hand-off — every worktree below dies with this container.** If the lead's commit does not say a
    piece was carried in, A173 re-runs it from the brief named here.
    * **Wave 5** (workflow `wf_0557462b-230`, builders at most 3 mutants each, a verifier after each), both from
      `1b59ed73`: **B11, the words**, in `wt/B11` (at 17:38Z its census of the unchanged code had found 13 classes of
      false sentences about a schedule — "row N" in link labels and left-off lines, "Rows skipped", "Unique IDs in
      column B", "no status column", "4 complete (status column)", "marked complete in the status column", the rules'
      paragraphs, the Compare explainer's "a One-Pager list carries no calendar", the Excel table "Skipped rows", an
      unmapped schedule's export answering "load a one-pager list first", the empty Compare sub-line); and **B7b, the
      bridge's Java lookup made absolute-only as ADR-0556**, in `wt/B7b` (its QC-3 held: `PATH=.`, an empty `PATH`
      entry first or last, `PATH=bin`, `JAVA_HOME=jdk`, `JAVA_HOME=.` each RAN a planted `java` and returned it; it
      fell that a kernel watch for relative names can see this — the bridge makes `JAVA_HOME` absolute before it looks).
      Re-run briefs: B11 — `wip/notes/session5/briefs/B11.md` plus every "owed to B11" item in this section; B7b —
      in `lodestar/mpp_bridge.py`, gate `JAVA_HOME` with `_full`, walk only `PATH`'s absolute folders on POSIX, refuse
      a non-absolute answer on Windows, name every setting passed over (the product's words, on `main` since #746:
      "Passed over: PATH (.)" … "Give the full path."), keep G22's twin tests green — once #738 merges `main` they
      compare the bridge with ADR-0556's lookup — red first (B7b's own decisions: name the
      skipped settings in every unpinned refusal; keep ONE `PATH` candidate; pins stay read as written, ADR-0553).
      Both edit archive members: the archive is rebuilt at each carry-in.
    * **B10-verify** (of `f508df14`, still running at 17:38Z): 3 test gaps so far, each shown non-equivalent through
      the real route — V1 the caps' sentences at their real values ("200,000" / "5,000,000" lose the separator under
      the mutant; the tests patch the caps to 3 / 50); V2 / V2b an un-namespaced `<Project>`'s task census (the reader
      and the importer both read one); V3 / V11 the bound's walk over a two-document Compare cache key (five schedules
      alive, every test green). A **B10fix** (tests only) is owed for each.
    * **The regression run on `1b59ed73`** and the push of the five local commits after it (above).
    * **#748's second catch-up** (from 17:39Z, in `wt/748` on the local branch `tmp-748` @ `7a9f62ee`): a merge of
      `main` `34fdf5a4` (#747 + #746) as v1.0.313 — the plan in the open pull requests below. Unpushed work in
      `wt/748` dies with the container; `origin/claude/kind-dirac-rfs1tm` still `36704bc2` at 17:40:16Z.
    * **The Java-on-Windows research** (workflow `wf_9fd02e12-bf1`, its report to `build/java/REPORT.md`) — see
      "Java on Windows" below.
  - **Owed before stage C (stage B's leftovers).** B11 and B7b if not carried in; B10fix; the lead's G34 reading is
    NOT written into `CONTRACT.md` (grep finds no trace) — write it, the operator may overrule; D5's text in
    `CONTRACT.md` (~:884-890) still plans DISABLED states, which ruling 15 replaces — amend it.
  - **Stage C (D5) owes.** Every control: the schedule card (swimlane field, include flag, "add a field" chips, the
    counts, the left-out tasks by name), the driving-slack section, the form routes (`_FORM_ROUTES`), the script, all
    four views. **Ruling 15:** an option the loaded files cannot support is HIDDEN, with one plain line saying what
    loading a .mpp would add (B9's actions keep refusing as the backstop). **Ruling 16:** the delta basis — the analyst
    picks a date field of the same schedule (e.g. Baseline Finish); LODESTAR shows Finish minus it in working days,
    as MS Project's Finish Variance, in the tables and every export, in 2.5.0. Nothing of it is built; by reading,
    it reaches B6's tables and B4's record as well as C's picker — plan it and attack the plan before the first edit.
    **G51's words:** a left-out task 0 is printed "Unique ID 0 — the project summary task", never "(no name)" (false:
    it has a name, withheld), never the Title (pinned by `tests/reports/test_schedule_task0.py` T4 and T5).
    **The target picker** waits on the LEAD's Law-1 ruling on the GET routes (`CONTRACT.md` :743-746: `/api/state` and
    `/export/*` carry no per-session secret, so any local account can read them; the picker would list every task
    name of the CURRENT schedule) — ruled before C builds it. **B9's open items:** (1) a schedule dropped on a slot
    that held a schedule document takes neither that document's fields nor its target (the state comes from the
    OTHER slot only) — not ruled; (2) the switches in a mixed pair are refused (B9's reading of D5; ruling 15 now
    hides them); (3) the `mapping` action accepts Unique ID, Name, Start and Finish as extras — the picker must not
    offer them (refuse them in the action too?); (4) a Unique ID past 10 digits cannot be targeted; (5) a checkbox
    needs its hidden "off" AFTER it (`server._form()` keeps the first value).
  - **Stage D2 (D6) owes.** Progress shading, the extras' runs, the slack run (`DS 12.00 d (was 15.00 d, −3.00 d)`,
    U+2212, `+0.00 d`, a neutral ink; the target `DS 0.00 d (target)`), the legend entries (the target by its name
    only while drawn, else "Unique ID N": G49), `ADDED_2_5`, the tokens, the oracle rules, contrast for every hue,
    view and tone, the five painters agreeing.
  - **A test build for the operator's own laptop, BEFORE stage E.** The branch's rebuilt `lodestar/LODESTAR.pyz`
    (`--check` current) for hands-on use with real .mpp files, as session 4 handed over 2.4.0's pre-release. Java
    discovery, the no-console flag and the temporary-folder removal are UNVERIFIED on Windows (`CONTRACT.md`
    "UNVERIFIED": executed on Linux only); settle the Java question below first.
  - **Stage E owes** (the whole-unit attack, besides the plan's parity, Law 1, rendered studio and exports):
    * The layout's capacity solve holds the session lock ~10 s at ~4,000 DRAWN items (33 s at 10,000; `/quit` waited
      10.09 s) whatever the task cap (B10, finding 3): the lead rules a drawn-items bound or a faster layout, or one
      outside the lock (`reports/onepager.py`). An Excel list that long should hold it as long (inferred, not run).
    * Slicing the multipart body: B10 measured the email parser at +141 MiB over a 20 MiB body and +396 MiB at 64 MiB,
      slicing the file part at ~0 over the body — recommended, NOT built (`lodestar/server.py`); the end-to-end
      figure after slicing UNVERIFIED. Also N bodies within today's 20 MiB cap at once: about +230 MiB each, linear and
      unbounded (pre-existing in 2.4.0, G46 g) — the lead rules whether to bound them.
    * The silent client: a body that falls silent mid-way is answered a generic 500, not 408 (pre-existing; B8-verify,
      re-run by B10): `_body`'s `TimeoutError` should become `_Refused(408)`.
    * A timing pin that can flake: B8fix's silence test measured a hold of 1.91 s against bounds 1.5-3.0 s on a loaded
      4-CPU box.
    * A known-digest shortcut: a re-upload of a held digest could skip ~1.2 s (XML) / ~5.1 s (.mpp) — measured, not
      built.
    * B5-verify's pre-existing findings (same on Excel lists): after a deck fallback, a Compare row whose CURRENT side
      lies past the window's edge comes back "removed" (it slipped) — a false status the restore sentence does not
      name; the change summary's tie order is not carried by any deck; B4's reader accepts a percent outside 0..100.
    * UNVERIFIED still: LibreOffice 26.2 (CI's browser image) on the schedule witness (ran on 24.2.7.2 only); whether
      MS Project's own XML writes a non-whole percent or a CR in a name; MS Project's own XML naming task 0.
  - **Stage F owes** (the plan's list, `CONTRACT.md` "What stage F owes", plus): `lodestar/README.md:116` "**Python
    3.10 or newer** — nothing else" is FALSE for a .mpp (Java 17+ and the converter); B7's console note (a console
    closed outright prints nothing; the next start's sweep removes the folder after 300 s); B5's table of what the
    released 2.2.1, 2.2.2 and 2.4.0 do with a 2.5 export (each: "Nothing restored from <file>: the record is format 4;
    this program reads formats 1 and 2."; the restore sheet alone: one-day tasks as diamonds, percents lost, date-like
    names fabricated); the caps (64 MB, 200,000 tasks, 5,000,000 elements); the `LAYER_ORDER` comment in
    `tests/web/test_monolith_split_contract.py` (:135-136, "the undo log, which import[s] no web module" — stale since
    B10); `VERSION` → "2.5.0" and its pins; the product version ABOVE every version `main` holds that day (`main`
    1.0.312 at 17:40Z; #748 takes 1.0.313, while #751 and #753 claim 1.0.313 and 1.0.314); the ADR the next free
    number that day (`main` holds 0555, 0556, 0557, 0559; #748 0558, #751 AND #752 both 0560, #753 0561) — fetch and
    list the open pull requests before taking either; the wheel and the nine installers LAST.
    LESSONS candidates: an asdict-to-JSON helper with no caller breaks silently when a Decimal field is added (B6);
    a stage carried in after another must re-run the earlier stage's files (B6fix); an old-signature stub in another
    owner's test breaks when a call grows an argument (B5); grep a module for a new private name before adding it
    (B4's `_numbered`); `python -I` ignores `PYTHONPATH` (B5-verify).
  - **The operator's rulings this session** (verbatim in `CONTRACT.md`): **12** G38, G39, G41, G49, G50 — "take the
    defaults". **13** G51 — "(a), leave task 0 out". **14** G35's duration extras — "keep 2 decimals". **15** an
    option a file cannot support — "Hide it + one plain line". **16** the delta basis — "MS Project's way": Finish
    minus a chosen date field, in working days, in the tables and every export, in 2.5.0. **17** driving slack —
    "Yes, that's it": from the .mpp's links and calendar, 2 decimals, as POLARIS's engine; the edge cases (finished
    tasks, constraints, lags, calendars, summary links) checked by test and listed for the operator. **18** dragging
    bars and hand-added tasks or milestones — "LODESTAR 2.6, right after"; 2.5.0 ships without them.
  - **The lead's rulings this session.** (1) **G31:** a slot's generation is snapshotted as the request BEGINS, before
    its body is read, so a schedule whose slot changed while its body arrived is refused, never committed over
    (built `f9bbc3e7`; `CONTRACT.md` G31 amended `f0f630b8`). (2) **G34:** "the target's name and each side's day and
    refusal kind fill their table columns" read as PER-DOCUMENT facts that leave in the record and the Excel
    carrier's settings (B4), no per-row column; the three per-row slack columns are B6's, built — NOT yet in
    `CONTRACT.md`. (3) **The caps:** 200,000 tasks and 5,000,000 elements, B10's proposal, built (B10's alternative,
    100,000, would halve the ~1.6-1.7 GB RSS ceiling of four schedules at the cap: estimated). (4) **B5's two
    deviations accepted:** two lines in B4's `restore_export`, and `prior_shape` / `prior_percent` in the alt text of a
    Compare row drawn once. (5) **B7b built** from #746's review. (6) **Method, from 17:01Z** (the operator: "taking
    forever"): waves overlap — a builder is carried in before its verifier ends and the verifier's defects are fixed
    after; builders run at most 3 mutants, verifiers the campaign; later, a PR to shard CI's test job.
  - **The merge coordinator — the operator's standing decisions** (memory note `feedback_lead_owns_pr_merges.md`;
    `S6-lead.md` 13:25Z-17:03Z). The lead squash-merges every pull request, in dependency order, only behind the
    gates: CI green on a head up to date with `main`, not WIP, its own session finished (the description's first line
    "READY FOR A172 TO MERGE" — the role passes to A173 with this hand-off), its documents true, an independent
    review. A ruleset holds `main`: "Protect main", id 28757277, read back at 17:3xZ — active, no bypass, the default
    branch, deletion and non-fast-forward blocked, a pull request with 0 approvals and squash only, the `check` status
    (integration 15368) required on an up-to-date branch; `require_extra_approval_for_unattributed_changes` is true
    and its effect is UNVERIFIED (every commit so far carries the operator's identity: see the traps). The standing OK:
    re-run ONCE, and tell the operator after, any job GitHub cancelled before a step ran; a job that ran and failed
    goes to the operator first. POLARIS winds down until LODESTAR 2.5.0 ships (17:01Z): each POLARIS session finishes
    its current PR, writes the READY line and stops; #750 waits. **Merged by the lead:** #747 as `a4ac3e56`
    (15:43:32Z, tree == its head `fd5d0882`'s); **#746 as `34fdf5a4`** (17:38:05Z, 45 s after its `check` went green
    at 17:37:20Z, all 11 checks green; tree `3ecd3b9c` == its head `748d5cbd`'s; its branch deleted; independent review
    `rv746.md` MERGE-WITH-NOTES, nothing blocking — base ran a planted working-folder `java` in 14 of 14 relative
    cases, head in 0, strace 15 → 0). **The queue (17:03Z; #746 done):** #748 → #751 → #752 / #753 as each says
    READY → #750 → #738 LAST.
  - **The open pull requests at 17:40Z (REST):**
    * **#748** `claude/kind-dirac-rfs1tm` @ `36704bc2` (POLARIS MSPDI decoder, ADR-0558): ready, `dirty`, its title still
      "v1.0.310". The lead's first catch-up `7a9f62ee` (a merge of `5b907599`, v1.0.312) was committed only in `wt/748`,
      never pushed, and is stale twice over (`main` moved on; #746 took 1.0.312). The second, in flight since 17:39Z:
      merge `main` `34fdf5a4`; v1.0.313; the wheel and nine installers rebuilt; `importers/mpp_mpxj.py`
      changed on both sides (#746's lines 40, 112, 137, 147-160, 177-181, 564, 726-727; #748's 70 and 1092) → the
      importer tests; fix 748-verify's D1 (`main`'s src gives "419 failed, 170 passed, 8 xfailed" on #748's three test
      files, not 427/162/8), N1 ("can load", not "loads"), N2 (1,670 files + the census canary), and the kickoff's
      "the OPERATOR merges"; commit with an explicit `-m` (git keeps the "# Conflicts:" lines otherwise); retitle; CI;
      merge. Found by its catch-up and NOT fixed (pre-existing, its own PR later): an 8-bit MSPDI named .mpp / .mpt
      can load garbled through MPXJ while the same bytes named .xml are refused.
    * **#751** `claude/upbeat-darwin-7d69b9` @ `a8f3b890` (A171A-A-C): draft, "NOT FINISHED — depends on #746", `dirty`;
      7 tests red by design until #746 is on `main` (it is, since 17:38:05Z); claims ADR-0560 (so does #752) and
      v1.0.313 (#748's). Its session said it merges `main` after #746, renumbers, rebuilds, then writes READY.
    * **#752** `claude/serene-lamport-pkqsnp` @ `1195bf02` (A171A-A-A): draft, no READY line, base `a4ac3e56`; claims
      ADR-0560; its title says v1.0.311, `main`'s own (it changes no `pyproject.toml`). CI running; its macOS job was
      cancelled with no runner and 0 steps (run 47377166457) — re-run once under the standing OK when the run ends.
    * **#753** `claude/admiring-mccarthy-xbh7pz` @ `0b684845` (A171A-A-D): draft, no READY line, base `a4ac3e56`;
      ADR-0561, v1.0.314; CI running; macOS cancelled the same way (run 47375654287). It changes LODESTAR archive
      members (`lodestar/shortcut.py`, `program_lookup.py`, `build_lodestar.py`, `test_lodestar_pyz.py`,
      `LODESTAR.pyz`): #738 merges `main` after it and REBUILDS the archive.
    * **#750** `claude/magical-gauss-z6xlzq` @ `e2c1693c` (A171A-A-B), opened INTO #746's branch: draft, "NOT READY
      yet: waiting for the operator's own Windows run (PowerShell)", paused 17:01Z. GitHub retargeted it to `main` when
      #746's branch was deleted (REST 17:40Z: base `main`, `dirty`): it must merge `main` before it can go green.
    * **#738** — see the top of this update: `dirty`, no CI since `c67e281f`, LAST in the queue.
  - **Java on Windows — PENDING at drafting.** The operator says POLARIS loads and parses .mpp files on their own
    machine and asked which program makes it work; the candidates they named are Git Bash, Miniforge,
    node-v24.14.1-win-x64 and OpenJDK21U-jdk_x64_windows_hotspot_21.0.10_7, all on that machine. Their PowerShell
    output did NOT reach the session. The research (`wf_9fd02e12-bf1`) writes `build/java/REPORT.md`, which did not
    exist at 17:38Z. What the repo itself says: a .mpp is converted by the vendored MPXJ, which is Java (17+ per
    `CLAUDE.md`). It bears on B7b, the Windows test build and #750.
  - **Traps this session paid for, by name.**
    * **Estimated timestamps written ahead of the clock.** The lead's notes correct four of its own (10:45Z, 13:05Z,
      14:45Z, 14:50Z — each later than the clock read), and the #747 and #748 agents corrected theirs. Read `date -u`
      before writing a time.
    * **A carry-in that ran only the new stage's tests:** G51 left task 0 out of the SSI pair and B6's two SSI pins
      (2126) went red unseen; `2e995b52` was pushed with them red. `carry.sh` now re-runs the regression set.
    * **A fix agent ran the archive builder in the MAIN tree** (B8fix, 13:39:51Z: `rsync` is not installed, the `cd`
      never ran, a subagent's shell starts in the main tree). Byte-identical to HEAD's, re-checked by the lead; only the
      mtime moved. Invoke a copy's builder by its absolute path; write `cd X || exit`.
    * **`GIT_AUTHOR_*` / `GIT_COMMITTER_*` are set in this environment to the operator's name and address and override
      `git config`** (set to Claude / noreply before 14:40:36Z): every commit of the session carries the operator's
      identity. The stop hook called four of them unverified and asked for a rebase; not done — never rebase or force.
    * **The proxy refused `POST /rulesets` (403) and the permission classifier denied `PUT` branch protection:** the
      operator set the ruleset in GitHub's settings themselves.
    * **GitHub runs no `pull_request` CI while a PR conflicts:** #747's `e394313f` got none; #738 has had none since
      12:47Z (above).
    * **macOS runners cancelled for capacity** ("not acquired by Runner", no step run): #753's run 47362006110 at
      16:06Z (stale once its head moved, not re-run), then #752's and #753's current runs.
    * **#749 merged at 12:47:31Z, ten minutes before the lead pushed #747's merge without fetching** (`e394313f`, already
      behind `main`): fetch before every push and every merge.
    * The import trap (`PYTHONPATH=<worktree>/src` for every run; `python -I` ignores it), one pytest at a time on 4
      CPUs, and a weekly rate limit (`seven_day` / `allowed_warning` at 10:32Z and 11:17Z, reset 2026-12-10 05:00Z): read
      `get_session` before a fan-out, and have every agent keep its notes on disk as it goes.

## Session 5 — what it did (2026-12-04, from 04:07Z; kept current — where it differs from "START HERE" below, THIS wins)

**Testimony — check it against the API and the tree.** The lead's running notes, the briefs it gave its agents and
(as they land) the stage-B maps, plan and attack are in `wip/notes/session5/` beside this file.

- **UPDATE 10:21Z — HAND-OFF: session 5 ends here; the NEWEST; it wins below.** Session 5's lead hands over to a new
  session at the operator's request. The branch holds everything: no work of session 5 lives only in its container.
  - **Committed stage B** (each re-verified by the lead before its commit: red on a pristine scratch worktree, green on
    the tree, at least one mutant of the lead's own, the whole-tree `ruff check .` / `ruff format --check .`, mypy,
    bandit, the archive rebuilt and `--check`ed): **B0** `f029700c` (+`3ec767cd`) · **B1** `62bb8c55` · **B7**
    `fc0fb8ce` · **B2** `495392ed` · **B3** `a957f0ca`. Each stage's notes: `wip/notes/session5/B<n>.md`.
  - **B3's finding, ruled by the lead:** routing the deck's alt-text completion through ONE helper
    (`onepager.record_complete`, G8) moved `tests/reports/test_pptx_roundtrip.py::_COMPARE_ITEMS` — its two
    CURRENT-side items record True / False (their source items' own `complete`) instead of None, the check the slide
    already drew. The pin moved BY NAME; the old pin is red on the pre-B3 tree, the new one green. No parsed workbook
    carries `complete` without a status column (B3: 0 of 42; 42 workbooks and 84 pairs byte-identical).
  - **NEW operator flag G51** (CONTRACT.md, after G50): MPXJ names task 0 — the project summary — after the schedule's
    Title, so a flagged task 0 would put the Title on the slide, against G35. Nothing is built for it until ruled.
  - **Open, the operator's:** G38, G39, G41, G49, G50, G51, and a veto on G35's duration extras (2 dp where POLARIS
    shows 1). Stage B builds their SAFE defaults meanwhile (G51: none yet).
  - **Next, in dependency order:** B4 (needs B2), B5 (B3 + B4), B6 (B2 + B3), B8 (B2 + B7), B9 (B4 + B8), B10
    (B8 + B9), B11 (B6 + B10) — briefs in `wip/notes/session5/briefs/`. Stages sharing no file may run at once ONLY in
    separate worktrees (never two agents in one tree); the lead carries each worktree's diff in and re-verifies it.
    For B11: B2's list of false sentences about a schedule (`B2.md`) and B3's Compare subtitle "N complete (status
    column)" said of a schedule (`B3.md`). For stage F's README: B7's "a console closed outright prints nothing; the
    next start's sweep removes the folder after 300 s" (`B7.md`).
  - **The briefs and probes name session 5's scratchpad** (`/tmp/claude-0/s/681654402863/scratchpad/...`), which a new
    container does not have: the briefs, plan and notes are committed under `wip/notes/session5/`, and the probe scripts
    the briefs name are kept verbatim in `wip/notes/session5/probes/*.md` — re-root every such path.
  - **#747** (draft, documents only, `claude/modest-bell-r39bw3` @ `87396bdc`): #744's corrected record. Its CI at
    10:16Z: every finished job green (cui-guard, browser, floor, LODESTAR on 3.10 x3), `test (3.11)` / `(3.13)`
    running. It now CONFLICTS with `main`: #745 merged as `676ee840` (the XER decoder's encoding, ADR-0557,
    v1.0.309) and rewrote the same four state documents (HANDOFF, SESSION-LOG, LESSONS-LEARNED, NEXT-SESSION-PROMPT).
    Merge `main` into `claude/modest-bell-r39bw3` (a merge commit; never rebase or force), carry each correction to
    wherever #745 left #744's text (its hand-off section may now be in `HANDOFF-ARCHIVE.md`), re-run the drift guards
    and the document-reading tests. Session 5 unsubscribed at hand-off: subscribe and steward it to green.
  - **`main` is now `676ee840` (v1.0.309, ADR-0557).** #738 will have to merge it too (state documents, version, the
    installers' embedded wheel): a merge commit, the archive's conflict REBUILT, never a side picked.
  - **CI on #738:** read each red job's own log line; the installers' embedded-wheel lockstep is expected red until the
    close-out. Rate limit: `get_session` showed `seven_day` / `allowed_warning` all session (Fable's weekly limit was
    spent at ~05:55Z and resets 2026-12-10 05:00Z) — read it before any fan-out.
  - **A correction:** the 09:14Z update below was first stamped "09:45Z", an estimate written without reading the
    clock (commit `cd08e475`); its stamps are corrected here.
- **UPDATE 09:14Z (first stamped "09:45Z" in error: an estimate, not the clock).** Stage B so far, each re-verified by the lead before its commit
  (red on a pristine scratch worktree, green on the tree, at least one mutant of the lead's own, the whole-tree
  ruff/format, the archive rebuilt): **B0** `f029700c` (+ `3ec767cd`: its derivation script kept as `.py.txt` —
  the lead had linted only the test file and CI lints the WHOLE tree) · **B1** `62bb8c55` (the model; 77 related
  files 3,107 passed, browser 279 passed; the four reds are STAGE-RULES' environment-only ones, red on pristine
  too) · **B7** `fc0fb8ce` (built in worktree `scratchpad/wt-b7` at `3e480f36` while B0/B1 ran in the checkout —
  the plan's "never beside another" premise was the ONE tree; carried in byte for byte; LODESTAR non-browser 626
  passed, browser 178 passed). Running at 09:14Z: **B2** in the main tree (HEAD `fc0fb8ce`) and **B3** in worktree
  `scratchpad/wt-b3` at `62bb8c55` — the lead carries B3's diff in after B2 commits, re-runs its red/green there,
  rebuilds the archive. Then B4 (depends on B2), B5 (B3+B4), B6 (B2+B3), B8 (B2+B7), B9, B10, B11.
  - **#744's record: draft PR #747** (`claude/modest-bell-r39bw3` @ `87396bdc`, documents only, from `main` @
    `bb33bd23`; the lead re-ran the drift guards and the document-reading tests: green; subscribed).
  - Operator rulings still OPEN (asked 07:45Z): G38, G39, G41, G49, G50, and the G35 duration-extras exception as a
    veto. The safe defaults are being built.
  - CI: #2102 (`a50eca76`) red only on the installers' embedded-wheel lockstep (expected until close-out).
- **UPDATE 07:45Z.**
  - The bridge's F5/F1/F2 fix is DONE: `ebb37133` (S23b, `S23b.md`). Re-verified by the lead in a scratch worktree
    at `a50eca76`: new tests against the old module "20 failed, 222 passed", on the tree "242 passed"; two mutants
    (`os.path.isabs` for pathlib's rule; no private cwd) red by name; ruff/format/mypy/bandit clean; archive rebuilt
    (1,446,587 bytes, 57 members); the 3.10 lockstep green.
  - The stage-B plan SURVIVED its attack: SK1 (7 findings) and SK2 (14, one blocker) → the revision accepted 21 of
    21 (`plan/REVISION.md`, `attack/SK*.json`); `CONTRACT.md` now carries G38–G50; the operator's ask and rulings
    1–11 are byte-identical to `d453bf51`, `60ef7fab` and `a50eca76` (the lead's own check: one changed character
    makes it fail). The lead re-ran SK2-01's probe (a left-out task IS a valid target and its name would leave):
    CONFIRMED. The lead's two STAGE-RULES edits are made (title 2.5; G35's one named Law-2 exception).
  - OPEN, the operator's: G38, G39, G41, G49, G50 — put to the operator at 07:45Z. Stage B builds each one's SAFE
    default meanwhile (the contract names it). NEXT: B0 → B11, one sub-stage at a time in the main tree; the lead
    verifies each red/green and commits it.
  - #744's record: its gate ran c06–c15 and parity; the attack and settle stages are running (`wsilh3stv`).
- **UPDATE 06:30Z — Fable's weekly limit was hit at ~05:55Z (resets 2026-12-10 05:00Z);
  the operator switched the session to Opus 5.5 and said "continue".** What the limit killed, and what each left:
  - R10 and the 2.5 rename were DONE before it (`0c431923`: red "12 failed, 224 passed" → green "236 passed", re-run
    by the lead on the main tree; archive rebuilt). Its leftover flags F1, F2, F5 (`S23-R10.md`): F5 is a SECURITY
    hole, pre-existing in the bridge AND the product (on POSIX the Windows Java roots are relative names, so a
    working folder holding `C:\Program Files\Java\jdk-*\bin\java.exe` gets it RUN). The bridge's fix: agent S23b
    (`briefs/S23b.md`), which died after its probes with NO file edited (`S23b-partial.md`) — relaunched on Opus 5.5.
    The product's fix: a task card was offered to the operator (its own pull request).
  - Stage-B planning: maps M1 / M2 and the plan (sub-stages B0–B11, flags G38–G48; `CONTRACT.md` amended, the
    operator's ask and rulings 1–11 byte for byte — checked by script) are DONE (`plan/`, `briefs/B*.md`). The two
    attacks and the revision died before writing anything: re-run on Opus 5.5. NO stage builds before the revision.
  - #744's record (branch `claude/modest-bell-r39bw3`, worktree `scratchpad/wt-744`, not pushed): the re-derivation
    is DONE (`r744/RULINGS.json`, 54 entries; N07–N09 stay refuted); the writer applied them to the eight documents
    (`r744/record-partial.patch`), ran the static gate (clean) and suite chunks c01–c05 (green) and died in c06;
    resumed on Opus 5.5 from c06. Its attack and settle stages have not run. `main`'s CI #2096 for `bb33bd23`: success.
- **Step 1 DONE.** `main` @ `bb33bd23` merged here as `e2a21b07` (pushed 04:19Z). One conflict, the archive, REBUILT
  from the merged sources (1,437,530 bytes, 57 members, SHA-256 `3892287c…`; `--check`: current → stale in the
  conflict → current). The 37 dates files were byte-identical on both sides; `LESSONS-LEARNED.md` merged by itself.
  The merged tree's targeted battery: `1 failed, 1670 passed, 5 skipped` — the one failure the installers'
  embedded-wheel lockstep (expected until close-out). CI #2097 runs on `e2a21b07`: read it. `main`'s CI #2096 for
  `bb33bd23` was still in progress at 04:20Z: read it.
- **The branch's archive reports "LODESTAR 2.4.0" but is NOT the released 2.4.0** (it carries stage A). The version
  moves at close-out (stage F); until then hand nobody an archive from this branch.
- **Step 2:** #738 is retitled "LODESTAR 2.5.0 — native .mpp …" and its description rewritten. The "format 3"
  reservations stand ONLY in `CONTRACT.md` (header, G24, D4); the planner's brief (`briefs/P.md`) removes them and
  amends G23 / G24 / G28 / G34 / D4 / D6 for rulings 6–11 — its edit of `CONTRACT.md` is NOT committed until the
  lead has read the diff (the operator's ask and rulings 1–11 must stay byte for byte).
- **Step 3 (R10) and the 14 "LODESTAR 2.4" → "2.5" renames in stage A's six files:** agent S23 (`briefs/S23.md`),
  in a scratch worktree, red first. If this section says no more, it was NOT applied: redo it from the brief.
- **Step 4 (stage B):** a planning workflow — two maps → the plan → two skeptics → a revision (`briefs/M1, M2, P,
  SK1, SK2, RV`). Stage B is NOT built until that plan has survived its attack (QC-3).
- **Step 5 (#744's record): NOT started.** The operator was asked: its own documents-only pull request from `main`
  (the lead's recommendation) or riding in #738. No answer yet.
- **What this session learned.** The session API (`get_session`) gives the window: `context_usage.max_tokens` =
  400,000 — the meter's 1,000,000 is an assumption. It also showed `rate_limit_info`: `seven_day`,
  `allowed_warning`. This container has 4 CPUs: a workflow runs two agents at once. The lead's own long reasoning
  fills its context faster than tool results do. A GitHub subscription was NOT taken (a pair of notices cost
  40 thousand tokens last session): CI is read through the API at checkpoints.

## Session 5 — START HERE (written 2026-12-04 04:01Z; the operator: "I want to focus on developing 2.5.0 as quickly as possible")

**Testimony — check it against the API and the tree before acting on it.** Session 4 ended at the operator's word; nothing was left running.

**Where things stand (each read from the API or the tree at 04:00Z).**
- **#744 is MERGED** (2026-12-04 03:51:43Z, by the operator): `main` is `bb33bd23` (parent `2fe49955`), byte-for-byte the tree of the third unfinished snapshot `2067c991`. LODESTAR **2.4.0**, product **v1.0.307** and **ADR-0555** are on `main`. CI on `2067c991` was all green (eleven checks); CI on `bb33bd23` was still running at 04:00Z — read it.
- The operator holds the 2.4.0 archive (a zip of `lodestar/LODESTAR.pyz` and its three launchers, sent 02:14Z; the archive is `main`'s, 1,275,244 bytes, SHA-256 `5dd622ebfe7ed47545b89ae8db090ded04a1f6597c9bb916f0a987ccc81ff95f`). No defect reported by 04:01Z. If one is reported, it outranks everything below.
- **#738** (`claude/nice-fermi-vwsjau`): 43 commits ahead of `main` and 2 behind before this section's own commit. `git merge-tree --write-tree --name-only HEAD origin/main` at 04:00Z named ONE conflict: `lodestar/LODESTAR.pyz` (binary). `docs/STATE/LESSONS-LEARNED.md` merged by itself.
- The old branch `claude/zealous-hamilton-4ldkzt` is gone on GitHub (deleted at merge). Nothing unpushed was on it.

**Do, in this order (the operator's priority is 2.5.0).**
1. The kickoff's set-up lines. Then `git merge origin/main` on `claude/nice-fermi-vwsjau` — a merge commit, never a rebase. The archive conflict is resolved by REBUILDING after the sources are merged (`python tools/lodestar/build_lodestar.py`, then `--check`), never by picking a side. Before the first edit, attack the plan (QC-3): which side's `VERSION`, README and section 12c / 7c text wins where both branches changed them (`main`'s is the released 2.4.0 text), and what `main`'s rebuilt wheel and nine installers mean for #738's expected-red lockstep.
2. Step 3 of session 3's FINAL list (further down this file): #738 is retitled as the native-.mpp unit, **LODESTAR 2.5.0**; every "format 3" reservation goes; stage A's "LODESTAR 2.4" registration comments become 2.5; ADR-0554's README sentence is carried.
3. Step 4: the bridge's R10 fix — a relative `LODESTAR_MPXJ` / `SF_MPXJ_HOME` pin whose working folder is gone is refused by name, red first.
4. Stage B from G23–G37 v2 as amended by rulings 6–11 (CONTRACT.md).
5. **The record of #744 — owed, documents only, and it must not hold up steps 1–4.** `main`'s `docs/STATE/HANDOFF.md` (injected into every session at start), `SESSION-LOG.md`, `LESSONS-LEARNED.md`, `NEXT-SESSION-PROMPT.md`, ADR-0555, `docs/USER-GUIDE.md`, `docs/DESIGN-SYSTEM.md` and `lodestar/README.md` are the writers' text BEFORE their audits. Three markers stand where the gate's result belongs (`@@GATE@@`, `@@LOG-GATE@@`, `@@ADR-GATE@@`), some sentences call the audits and the gate finished, and they count two snapshots where there were three. Everything needed is in `wip/notes/closeout-744/` beside this file: the two audits' 34 findings (3 wrong, 4 unsupported, 18 imprecise, 9 nits; all wording, none under `src/`); the independent verdicts on the numbers auditor's 16 (10 confirmed, 3 partial, **3 REFUTED — N07, N08, N09: do not apply those**); the prose auditor's 18 were NOT finished being re-derived (partial notes only) — re-derive each before applying it, F07 above all (it claims a new measurement); the cross-version probe (2.2.2 against 2.4.0); and the workflow script that was stopped, whose LEAD FACTS L1–L9 are the events the documents must be brought up to. Shape: a fresh branch from `main`, documents only, no new ADR number, no version bump, no rebuild; fill the three markers with a gate that really ran (or say plainly that it did not and that CI's eleven checks on `2067c991` are the evidence); a draft pull request. Run it as a background workflow in its own worktree while steps 1–4 go on, and tell the operator when it is ready. **Ask the operator before opening it:** an earlier kickoff (2026-12-01) forbade a documents-only pull request "just to record a merge"; this one repairs a record that is wrong on `main`, which is a different thing, but the choice between its own pull request and riding in #738's next work commit is theirs.

**What this session learned the hard way (act on these).**
- **The operator merges as soon as CI is green — a title saying work in progress and a description saying do not merge did not stop it.** Every push to a branch with an open pull request must leave documents that are true if merged that minute. Unfinished state documents stay off the branch until they are finished. (#738 is safe only while its lockstep check is red by design; that ends at its close-out.)
- After that merge `origin/main` holds the dates work. Anything that used `origin/main` as the OLD 2.2.2 program — the pristine `src` for the dates tests' red control above all — must name `2fe49955` instead.
- Read the clock in the command that writes a time. The lead estimated twice and ran 12 to 30 minutes fast both times.
- A probe that searches the served HTML for something the browser draws sees nothing on both sides of a comparison: the date runs are drawn by `lodestar_slide.js`. See the red control DIFFER before reading the green.
- This session's context wall was MEASURED at 360,869 tokens with about 155 thousand of fixed preamble after each compaction — roughly 200 thousand of working room. A workflow's result, a long plan or an image costs thousands; delegate reading and keep the lead's own notes on disk.
- A container restart kills agents. Sequence them in a workflow script and hand over by file; a stopped workflow resumes only in the same session.


## Session 4 (2026-12-03, from ~21:30Z) — the dates are split out as draft pull request #744; where it differs from the sections below, THIS wins

**Testimony — check it against the API and the tree before acting on it.**

- **UPDATE 2026-12-04 03:55Z — the NEWEST; it wins over both updates below.** **#744 IS MERGED.** The operator marked it ready and squash-merged it at 2026-12-04 03:51:43Z: `main` is `bb33bd23` (parent `2fe49955`), and its tree is byte-for-byte the tree of the THIRD unfinished snapshot `2067c991` (tree `86161b14…`, read from the API). CI on `2067c991` had finished all green seconds before (eleven checks). So LODESTAR 2.4.0, product v1.0.307 and ADR-0555 ARE on `main` — and so are the close-out documents as their writers left them BEFORE their audits: 34 audit findings unapplied (3 wrong, 4 unsupported, 18 imprecise, 9 nits; all wording, none under `src/`), and three markers still standing where the gate's result belongs (`@@GATE@@` in `docs/STATE/HANDOFF.md`, `@@LOG-GATE@@` in `docs/STATE/SESSION-LOG.md`, `@@ADR-GATE@@` in ADR-0555). **`main`'s hand-off therefore says things that are not true yet; do not trust it until the follow-up lands.** In progress at 03:55Z in the session that wrote this: a FOLLOW-UP pull request, documents only, from the branch name `claude/zealous-hamilton-4ldkzt` restarted on `main` (no new ADR number, no version bump, no rebuild): the findings re-derived independently, the fixes, an adversarial re-check, the full gate, the three markers filled. If you find no such pull request open or merged, that work is still owed: the findings are in the scratchpad's `wf2/result_3.json` and `result_4.json` (gone with the container — then audit `main`'s seven close-out documents afresh). **Step 3 of the FINAL list is now unblocked** (#738 merges `main`, is retitled as the native-.mpp unit LODESTAR 2.5.0, drops every "format 3" reservation) but nothing of it has been started. Note for whoever merges `main` into #738: `origin/main` now holds the dates work, so anything that used it as the OLD 2.2.2 program (a pristine `src` for the dates tests' red control) must use `2fe49955` instead.
- **UPDATE 2026-12-04 02:15Z — the NEWEST; where it differs from the 00:10Z update below, THIS wins.** #744 now holds FIVE commits on `main` @ `2fe49955`: `5038c56d` (the 37 dates files + the rebuilt archive), `a9ff8845` (2.2.2 → 2.4.0 + the decision record's draft), `b09bcf17` (first unfinished snapshot), `0e2dd346` (the wheel and the nine installers REBUILT at 1.0.307 with the pinned converter ref — so "they still embed 1.0.306" below is no longer true — plus documents mid-write) and `2067c991` (the documents as their two writers left them, BEFORE their audit). **None of them is the close-out.** Not done at 02:15Z: the two audits of those documents (numbers and their provenance; prose and the ritual's shape) were still running; the lead's re-check of their findings; the fixes; the full gate on the final tree; the three markers that stand for the gate's result — `grep -rn '@@[A-Z-]*@@' docs/STATE docs/adr/0555-*.md | grep -v '@@SF@@'` must show exactly `@@GATE@@`, `@@LOG-GATE@@` and `@@ADR-GATE@@` (anything else is unfinished writing); the close-out commit; the pull request's body and title. CI on `0e2dd346`, read from the API at 02:10Z: floor, test (3.13), browser, cui-guard, linux, windows and LODESTAR-on-3.10 for ubuntu and windows green; LODESTAR-on-3.10 for macOS CANCELLED — its own annotation: "The job was not acquired by Runner of type hosted even after multiple attempts", no step ran; not re-run (the operator's rule); test (3.11) had not finished when the 02:13:57Z push arrived — read the run on `2067c991` instead. The program: `lodestar/LODESTAR.pyz` has not changed since `a9ff8845` (1,275,244 bytes, SHA-256 `5dd622ebfe7ed47545b89ae8db090ded04a1f6597c9bb916f0a987ccc81ff95f`). At 02:12Z the lead ran `main`'s 2.2.2 archive and this one on Python 3.10, uploaded the same four-row list to each and counted in a real browser: no date run on 2.2.2; a start run and a finish run on each of the two bars on 2.4.0 (a first probe that searched the served HTML saw none on either — the runs are drawn in the browser by `lodestar_slide.js`, so that probe was blind by construction). **The operator asked at 02:08Z how long until they can download and test; that archive and its three launchers went to them as a zip at 02:14Z, BEFORE merge.** If they report a defect, it is fixed before the close-out and the archive, the wheel and the nine installers are rebuilt after the fix. The agents' notes live in this container's scratchpad (`wf2/` and `closeout/FACTS.md`) and do not outlive it: if they are gone, audit the documents afresh rather than trust them.
- **UPDATE 2026-12-04 ~00:10Z — read this before the bullets below; where they differ, THIS wins.** #744 now holds
  THREE commits, and the third, `b09bcf17`, is NOT the landed close-out: it is a snapshot of the close-out while its
  writer was still at work, pushed at the stop hook's request. A container restart then killed the writer, the audit and
  the gate that were to follow it, the re-measurement and the compatibility probe. Nothing after the snapshot survived.
  **In `b09bcf17`:** the doc fixes (`docs/DESIGN-SYSTEM.md`, `docs/USER-GUIDE.md`, `lodestar/README.md`), `pyproject.toml`
  at 1.0.307, the rotated HANDOFF and its archive, the SESSION-LOG / LESSONS / NEXT-SESSION-PROMPT entries, ADR-0555's
  draft. **Nothing in it was audited — every sentence the writer added is testimony.**
  **Still missing** — find each with `grep -n '@@[A-Z-]*@@\|PENDING' docs/STATE/HANDOFF.md docs/STATE/SESSION-LOG.md
  docs/STATE/LESSONS-LEARNED.md docs/STATE/NEXT-SESSION-PROMPT.md docs/adr/0555-*.md` (an `@@SF@@` hit is old text, not a
  placeholder): the measured figures (re-measure on that branch, or label the stages' figures "carried"); the
  compatibility findings (re-run the probe of a 2.2.2 program against a 2.4.0 export and the reverse, or say UNVERIFIED);
  the gate's result; ADR-0555's four PENDING sections; then the archive check, the wheel and the nine installers (they
  still embed 1.0.306); an independent audit of every figure; the full gate in shards.
  **CI on `a9ff8845`, read from the jobs' own logs** (`floor`, `test (3.13)`): exactly four failures — the two
  state-document guards, the embedded-wheel lockstep, and `tests/audit/test_audit_20260923_doc.py::
  test_a0923_doc_014_next_session_prompt_version_and_pointers_are_the_trees` (the kickoff prompt's "Highest ADR … Version
  …" pointer line — check that the snapshot moved it); `test (3.13)`: 4 failed, 7,726 passed, 605 skipped, 104 xfailed.
  **The stand-alone battery finished** on the frozen transfer commit: 2,938 passed, 4 failed (the two pdfdetach tests and
  the caption box `[3]` / `[40]` — that container's), 2 skipped: nothing in the dates work needs stage A.

- **Ruling 10 carried out.** Branch `claude/zealous-hamilton-4ldkzt` from `main` @ `2fe49955`; DRAFT pull request **#744**,
  "LODESTAR 2.4.0: a bar's dates stand at the bar". Pushed: `5038c56d` (the 37 files of `git diff 639840f 3262dfc` checked
  out of this branch + the archive REBUILT there: 1,275,244 bytes, 54 members = `main`'s list) and `a9ff8845` (LODESTAR
  2.2.2 → 2.4.0, both pins red first; ADR-0555 as a DRAFT with `<!--PENDING:...-->` markers).
- **Expected red on #744's head `a9ff8845`, and nothing else:** `tests/test_state_docs.py` (ADR-0555 is not named in the
  hand-off yet) and the installers' embedded-wheel lockstep. Read each red job's OWN log line.
- **The split's proof** (each by command; written into ADR-0555's draft): the 37 blobs unchanged on `main` since `78685917`
  and here since `3262dfc`; one patch hash both ways; no stage-A name in them; red control on `main`'s untouched `src`:
  228 failed / 482 passed / 4 errors; the stand-alone battery on the frozen transfer commit: `tests/reports` 1,677 passed,
  2 failed (the two pdfdetach reds); its other shards were still running.
- **IN FLIGHT when this was written — uncommitted, in the session's container, LOST if it died before a third commit
  reached #744:** the close-out. Its parts: the sentences that still call the dates part of the label
  (`docs/DESIGN-SYSTEM.md` 7c, `docs/USER-GUIDE.md` 12c, `lodestar/README.md`, and whatever two docs sweeps found);
  ADR-0555's pending sections (an independent re-measurement of the stage's population figures and a 2.2.2 ↔ 2.4.0
  compatibility probe were running); `pyproject.toml` 1.0.306 → 1.0.307 and `pip install -e . --no-deps
  --no-build-isolation`; the state documents (HANDOFF rotation, SESSION-LOG, LESSONS Part VIII, the "fourteenth pull
  request" section of `docs/STATE/NEXT-SESSION-PROMPT.md` with the thirteenth marked MERGED as `2fe49955`); the archive;
  the wheel and nine installers LAST (`git fetch --depth 1 origin 163d1942030851cae63bbf6cb50e8ed37795bb5a`, then
  `SF_MPXJ_REF=` that sha); an adversarial audit; the full gate in sequential shards.
- **How to tell which it is:** `git log origin/claude/zealous-hamilton-4ldkzt` and the API's view of #744. SUPERSEDED by the
  UPDATE above (the third commit is an unfinished snapshot). The close-out is finished ON THAT BRANCH — do NOT
  cut another one; the facts are in #744's description and in ADR-0555's draft.
- **Owed records for the close-out's state documents:** #743 squash-merged by the operator 2026-12-03 14:35:37Z as
  `2fe49955` (parent `7c8a5c77`; tree `ad2620e1` = its green head `1f40535c`; CI #2087 and installer-smoke #872 success);
  `main`'s CI #2088 and installer-smoke #873: success. The operator was asked which model to use (ADR-0240) and answered:
  the strongest available one, for the lead and every agent.
- **NOT started — everything on THIS branch:** merging `main`, the retitle (the native-`.mpp` unit, LODESTAR 2.5.0),
  dropping the "format 3" reservations, the bridge's R10 fix (red first), stage B. Steps 3 and 4 of session 3's FINAL
  list below stand as written; step 3 waits for the operator to merge #744.
- **Trap paid:** this session's context wall was MEASURED at about 357 k tokens (the meter had assumed 920 k) and the
  fixed preamble alone is about 170 k — roughly 150 k of working room. Read these documents through an agent or in
  parts, push the reading and the writing into agents, and push work in progress EARLY.

## Session 3 (2026-12-02, from ~19:05Z) — what it did; where it differs from the sections below, THIS wins

Session 3 (Opus 5.5, the operator's ruling) checked the operator's kickoff against the tree and the API first.

- **#741 merged** (read through the API): squash-merged by the operator at 18:34:59Z as `b5c6aae5` (parent
  `92d64277`); squash tree `5f3543a6` identical to its green head `cdaa1842` (CI #2080, installer-smoke #868). `main`'s
  own runs for `b5c6aae5`: installer-smoke #869 **success** (18:41Z); CI #2082 **success**, all nine jobs (`check`
  green 19:51:33Z). `main` is green at `b5c6aae5`.
- **This branch's CI #2081** (workflow_dispatch on `72455d42`; GitHub dropped the pull_request event): `floor` failed on
  exactly ONE test, the installer lockstep (`1 failed, 7942 passed, 559 skipped, 104 xfailed`, read off the job's own
  log; the other `AssertionError` lines in it are the 104 xfailed red controls); cui-guard, browser, LODESTAR 3.10 x3
  green; `test (3.11)` and `test (3.13)` the same: `1 failed, 7942 passed, 559 skipped, 104 xfailed` each, the one
  failure the lockstep (coverage 96.21%) — so the real-JVM bridge tests are green on CI's image under the JDK step.
  The lockstep names the three new `src` files and stage A's `lodestar/__main__.py` (its signal handling): close-out.
- **Step 1 DONE — merged `main` @ `b5c6aae5`** as `424d7dbd`, a PURE merge (nothing else in it): `ci.yml`, the one
  file both sides changed, is the identical blob `a488cdc` on both; the archive stayed current. The follow-up commit:
  - **The red control is re-pinned BY NAME**: `test_red_control_the_products_substring_test_lets_utf16_through` →
    `tests/reports/test_schedule_read.py::test_a_utf16_declaration_the_keyword_test_cannot_see_is_refused_by_both`
    (both parameters). The precondition stays (the decoded text carries no keyword, so the keyword test can never make
    it green). Seen red against the product at `92d64277` (DID NOT RAISE ImporterError x2) and against a reader with
    its doctype hook removed (DID NOT RAISE ScheduleError x2); green on the merged tree.
  - **G14 re-run against the new `importers/mspdi.py`:** the in-tree differential (the 52 refused cases, the
    read-by-both twins, the tracked corpus): 388 passed + the re-pinned 2. AND an independent differential (scratch
    script, not committed): every tracked file (2,429) as-is, plus 8 byte-level variants of each of the 32 files the
    product reads (UTF-16 LE/BE with and without a mark, a DTD in UTF-8 and in UTF-16 without a mark, a comment and a
    CDATA section that spell a declaration) — 0 the product refuses and the reader reads, 0 the reader refuses and
    the product reads, 0 reader crashes, none dropped by size. Teeth: a reader without the keyword test → 64
    violations; without the doctype hook → 32; the OLD product with this reader → 0 violations and 32 extra refusals
    (the gap ADR-0550 closed). **So the reader's doctype hook is now G14-load-bearing, no longer "refusing more"**:
    the reader's docstring said otherwise (its "three more" list) — corrected ("two more"; the XML-guard paragraph
    says the product refuses with the same pair since ADR-0550).
  - **42 `mspdi.py:NNN` citations re-pointed** (the reader's docstrings and comments, its tests, the slack tests):
    #741 grew the importer by 53 lines; 39 mapped by difflib over the two blobs (each pair's cited text identical old
    vs new), the 3 citing the keyword test (old line 146) set by hand (`mspdi.py:307`). Citations into `web/app.py`
    and `importers/_common.py` are unchanged (neither file moved).
  - **The `_links_on_the_way` twin test** —
    `tests/lodestar/test_lodestar_mpp_bridge.py::test_the_walk_behind_c6_is_one_text_in_the_product_and_the_bridge`:
    the source byte-identical AND every name it reads (`os`, `errno`, `Path`, `_MAX_LINKS`, the builtins) bound alike
    (`inspect.getclosurevars`). Seen red by name under three mutants: a word of the product's docstring; the bridge's
    `_MAX_LINKS` 40 → 41 (the text then identical — only the second half catches it); one statement of the walk.
  - `lodestar/LODESTAR.pyz` rebuilt (the reader's docstring is a member): 1,394,380 bytes, 57 members, `--check` current.
  - Targeted battery on the result (the reader and slack suites, all of `tests/lodestar`, `tests/importers`, the
    census, the windowless guard, `tests/guards`, the state documents, `tests/installer`): **2,129 passed, 5 skipped**,
    the lockstep deselected and run alone (red for the reason above only). The skips are environment-gated: 2
    loopback URL-parse cases (`tests/guards/test_loopback_allowlist.py`) and 3 installer tree-equality legs that need
    the MPXJ pin `163d1942…` this shallow clone cannot dereference.
- **Step 3 DONE — the dates work is in the tree** (`3262dfc`): `git apply wip/dates-layout.patch` on the merged tree;
  the 37 files byte-identical to a fresh worktree of `424d7dbd` with the same patch, none touched by #741 or step 1;
  the patch file is removed (its content is the tree and `3262dfc`). `lodestar/LODESTAR.pyz` rebuilt once: 1,437,530
  bytes, 57 members. **N1 closed:** the glow test asserts all four kinds (start/finish x beside/inside) PER PAINTER on
  two new slides whose second bar closes the chart (`_both_ends_layout` / `_both_ends_compare`), plus
  `test_mutation_an_inside_finish_date_with_the_glow_is_named`. A PRODUCT mutant (`pptx._dates`: `glow=not inside or
  which == "Finish date"`) passes the pre-N1 test (the hole) and fails the new one by name ("Finish date: Closes the
  chart ('12/31/27'): glow True, wanted False"). Combined battery (`tests/reports`, `tests/lodestar`,
  `tests/web/test_onepager*`, `tests/guards`, the census, the windowless guard): **3,558 passed, 4 failed, 3 skipped**
  — the 4 all environment-only, each red on the tree BEFORE the change too and green on CI: the two `pdfdetach` tests
  (this image's `pdfdetach` permits `-list` only) and `test_onepager_caption_browser.py::…[3]` / `[40]` (this
  container's `sans-serif` is Inter; `main`'s CI browser job runs that file green — `769 passed, 2 xfailed` on #2082).
  ruff, format (1,498 files), mypy, bandit, `node --check`: clean. **`f16a165` got NO CI run — my error:** its
  commit message QUOTED the skip marker ("Pushed WITHOUT [skip ci]"), and GitHub reads the marker anywhere in the head
  commit's message. The CI run is on the next commit, whose message never spells it (see Traps).
- **AV2-01 is CLOSED by C6 — proven, no longer "very likely".** Its two forms rebuilt from `wip/notes/A-verify2.md`
  (scratch harness: root builds the layout, a forked attacker drops to uid 65534 and swaps the root-made link through an
  inherited folder descriptor the moment it sees the converter's JVM in `/proc`; a class that attacker wrote records
  `user.name` from INSIDE the JVM): against the PRE-C6 bridge (`810cbabe`'s `mpp_bridge.py` in a copy of this tree)
  both forms LAND — foreign code ran inside the converter as root (pin-is-link 6/6, nested-jar-link 6/6); against this
  bridge both are REFUSED BY NAME at judgment, naming the 0777 folder, with no JVM started (a monkeypatched-subprocess
  probe counted zero spawns in `capability()` and `convert()`; the same probe fires on pre-C6), under 3.13 and 3.10
  `-I -S`. Controls: the same layout at 0755 converts (845,299 bytes) on both with the swap denied (EACCES) — C6 does
  not over-refuse; the converter folder placed directly in the 0777 folder is refused by both (the hole was the LINK).
  An independent skeptic re-ran it and hunted a third form: a relative `..` through a nested link LANDS on pre-C6 and is
  refused by C6; a 0777 folder only transited by `..` is harmless (no name in it is consulted — the converter ran clean
  on both); a root link in a STICKY 0777 folder is accepted by C6 and the kernel denies the swap (G22's reading). The
  lead re-ran the four decisive cells: same verdicts. UNVERIFIED: the JDK's own `lib/` (C5 judges the `java` program's
  path, not its libraries — the documented "keep Java safe" limit); Windows / macOS; `/proc` hidepid (moot: no JVM).
- **G15–G17 reconciled with #741's product judgment** (session 2's list; the operator's kickoff did not name it). A
  read-only workflow paired the 17 judgment functions of `lodestar/mpp_bridge.py` and `importers/mpp_mpxj.py` (2
  byte-identical: the C6 walk and the Java globs), listed 15 behavioural differences, and sent a skeptic to each one
  outside the three stated on purpose. The three stated ones hold in code (the group rule: the RUNNING user's private
  group in the product, the judged place's OWNER's in the bridge — they split only on root-owned places for a non-root
  operator, neither opening a hole; the bridge passes over a refused UNPINNED Java and tries the next, the product names
  the one its order found; no `java -version` in the product's probe). **The bridge needs no change.** Two contract
  sentences overclaimed and are corrected in `CONTRACT.md` (G16: an unpinned Java is passed over, not named; G22: the
  bridge judges and runs the Java's REAL path, so no link is walked for it). **Five PRODUCT holes** survived their
  skeptics — places where `importers/mpp_mpxj.py` starts a JVM on something it never judged, each already refused or
  judged-and-run-as-one-path by the bridge: D6 a converter path containing `:` (the JVM splits the class path into an
  unjudged entry), D7 `lib` a link to a target absent at probe time, D8 a pinned `<link>/..` judged physically and run
  lexically, D9 the same for a Java pin, D15 a relative `SF_MPXJ_HOME` re-resolved at command time; plus D3 (a set but
  unusable `SF_JAVA` silently ignored). The lead re-ran D6, D7 and D8: confirmed. **Out of this unit's scope: filed as
  a separate task** ("Harden the product's .mpp converter judgment", for its own pull request and ADR).

- **CI #2083 on `5100f33`** (the merge, step 1 and the dates work): `test (3.11)`, `test (3.13)` and `floor` each
  `1 failed, 8306 passed, 605 skipped, 104 xfailed` — the one failure the installer lockstep (close-out); `browser`
  green (its census runs `test_onepager_caption_browser.py` green: this container's red there is its fonts);
  `cui-guard`, LODESTAR 3.10 ubuntu / windows green. **LODESTAR 3.10 on macOS was CANCELLED by GitHub** ("The job was
  not acquired by Runner of type hosted even after multiple attempts": macOS capacity) — it never ran, so macOS 3.10 is
  UNVERIFIED for this head; no re-run spent (the operator's rule: none without them).
- **Stage B's rulings: v1 (`b786871`) attacked, v2 written** (`CONTRACT.md`, "Stage B's rulings G23–G37, v2"). Three
  skeptics (Law 2, Law 1, architecture) with probes: **G29 REFUTED** — six-column rows written from a schedule do not
  re-parse to the same items off the corpus (tasks named "January 2027" restore as fabricated dated items;
  `guess_mapping` selects nothing on 29 of 29 fixtures), so a format-4 list is read back by a POSITIONAL reader with no
  heuristic; most other rulings changed (the pair's slack state as identical copies in both documents, `FORMATS = (1, 2,
  4)` with `FORMAT` still 2, RECORD_2_2 pinned from the 2.2.2 archive first, 11 per-row value columns per slot, milestones
  drawn at their finish with the stored dates kept, one schedule upload at a time, …); "What fell in the attack" at the
  end of the section lists each. **Four lead defaults are the operator's to confirm:** G23 — LODESTAR shows the engine's
  2-decimal driving slack while the product's Path page shows `int()` of it (a sub-day NEGATIVE slack shows as 0 there);
  G24 — sequencing against the unmerged 2.3 unit (whichever merges second reconciles); G28 — a Summary marked Milestone is
  a milestone; G34 — slack and the target leave the program only while "show driving slack" is on.
- **Two product findings filed as separate tasks (not this unit's):** the product's converter judgment (D3, D6–D9, D15 —
  the operator asked for it in session 3: built on branch `claude/zen-sagan-tjgge3`, its own pull request and ADR), and
  the Path page's whole-day driving slack (`web/driving.py:291`, `int()` truncation).

- **The product hardening shipped as its own draft pull request #742** (branch `claude/zen-sagan-tjgge3`, ADR-0553,
  **v1.0.305** — both numbers now TAKEN: this unit's close-out takes the next free ones, re-derived then). It fixes D3,
  D6–D9, D15 and R10 in `importers/mpp_mpxj.py`; the C6 walk stays byte-identical to the bridge's (this branch's twin
  test will hold it once both are on `main`). **This bridge owes the same R10 fix:** `capability()` raises
  `FileNotFoundError` when `LODESTAR_MPXJ` / `SF_MPXJ_HOME` is relative and the working folder is gone (measured twice
  on copies of `lodestar/mpp_bridge.py` @ `4bef108`) — refuse it by name, red first (stage E at the latest). The Java
  INSTALLATION judgment (SEC-F1/R11) was split out at the operator's ruling for its own pull request; it applies to the
  bridge too. When #742 merges: merge `main` here, rebuild nothing for it (no archive member changes), re-run the twin.
  **#742 MERGED** (read through the API): the operator marked it ready and squash-merged it at 2026-12-03 01:30:23Z as
  `7c8a5c77` (parent `b5c6aae5`); squash tree `b20d9a40` identical to its green head `80df454` (all 11 check runs
  success: CI #2084, which ran the whole suite on 3.11 / 3.13 / floor, and installer-smoke #870). `main`'s own runs for
  `7c8a5c77`, CI #2085 and installer-smoke #871, were IN PROGRESS at session 3's stand-down — read them first. **This
  branch merged `main` @ `7c8a5c77`** in the commit that writes this line: one conflict, `LESSONS-LEARNED.md` (both
  added a Part VIII entry; both kept, newest first: #742's (e), then this branch's (d)); the archive stayed current (no
  member changed); the twin test holds against #742's importer; 677 passed on the merged tree (state documents, the
  bridge, the hardening tests, the reader, the archive lockstep). (CORRECTION: `test/ch04-stability-oracle`, which a
  fetch showed then, is an OLD branch — last commit 2026-08-19 — not a session in flight.) This branch's CI #2086 on
  `48031500`: `test (3.11)`, `test (3.13)`, `floor` each `1 failed, 8326 passed, 605 skipped, 104 xfailed`, the one
  failure the installer lockstep (close-out). **`main` moved again:** #743 (`2fe49955`, ADR-0554, **v1.0.306**: the
  product's Path page shows driving slack to two decimals, as SSI does) — merge it here next; ADR **0555** and version
  **1.0.307** are the next free numbers (re-derive at close-out). **The operator ruled on three of the four lead
  defaults on 2026-12-03** (CONTRACT.md, rulings 6–8): two-decimal slack, a summary milestone is a milestone, and
  EVERY export carries the slack data whatever the switch; the 2.3 question and the scope of "all the data" were put
  back to the operator.

**Next, in order (session 3's FINAL list, after the operator's rulings 6-11 of 2026-12-03; it replaces every list below):**

1. `git fetch origin`; list the open pull requests; read `main`'s latest run. `main` is at `2fe49955` (#743) or later.
2. **The dates pull request (ruling 10), on a NEW branch from `origin/main`:** bring over EXACTLY the dates work — the 37
   files of `git diff 639840f 3262dfc` (the commit that applied the patch; N1 is in it) WITHOUT `lodestar/LODESTAR.pyz`,
   whose copy there carries stage A's members: rebuild the archive from the new branch's own sources
   (`python tools/lodestar/build_lodestar.py`). The dates work was built on a tree WITHOUT stage A (main @ 78685917), so
   nothing in it should need stage A — PROVE it: the combined battery (`tests/reports`, `tests/lodestar`,
   `tests/web/test_onepager*`, `tests/guards`, the census) on the new branch, then CI's browser census. Close-out as
   LODESTAR **2.4.0**: the next free ADR (0555 if still free) folding D1's flags (G1-G3, G9, G12, G19-G21) and the D1c
   re-check; the next free product version (1.0.307 if still free); README / USER-GUIDE section 12c / DESIGN-SYSTEM
   section 7c (three sentences still describe the dates as part of the label); the wheel and nine installers LAST
   (`SF_MPXJ_REF=163d1942030851cae63bbf6cb50e8ed37795bb5a` in a shallow clone); the state documents; a draft pull request.
3. **This branch (#738) becomes the native-.mpp unit, LODESTAR 2.5.0:** after the dates pull request merges, merge
   `main` here (the dates work then arrives identical — expect no conflict in those 37 files), retitle #738, and drop
   every "format 3" reservation (ruling 9). Then stage B BUILT from G23-G37 v2 as amended by rulings 6-11.
4. Still owed here: the bridge's R10 fix (a relative pin whose working folder is gone must be refused by name).

## Session 2 (2026-12-02, from 13:25Z) — what it did; where it differs from session 1's lists below, THIS wins

Session 2 (on Opus 5.5, the operator's ruling) audited this hand-off against the live tree before touching it.

- **`main` moved again:** #740 squash-merged at 13:01:42Z as `92d64277` (ADR-0552, v1.0.303, LODESTAR 2.2.2; tree
  `c7e3afd7` = its head `c9163d3d`); `main`'s CI #2077 for it: success. **Step 0 below is DONE:** this branch merged
  `main` @ `92d64277` (one merge, as step 0 asked). Its two conflicts: `tests/ai/test_txlog_law1.py` (main's
  name-reading census; the bridge pinned as `{subprocess.Popen, subprocess.run}` — exactly what the walk derives;
  shown to bite both ways) and `lodestar/LODESTAR.pyz` (rebuilt, never a side: 1,391,619 bytes, 57 members).
  Local checks on the merged tree (merge commit `810cbabe`): `tests/lodestar`, the reader and slack suites, the census,
  the windowless guard, `tests/guards`, the state documents and `tests/installer` — 1,476 passed and ONE red, the
  installer lockstep (expected until close-out: the three new `src/` files are not in the installers' wheel). A
  blocklist red in the same run was MY artefact (the resolved files not yet `git add`ed: `git ls-files` listed both
  unmerged paths three times) — staged, `tests/guards/test_precommit_blocklist.py` 98 passed. CI on the push: not
  read when this was written — read the run for the head that carries this line.
- **CI on `7a3cc6b4` (run #2079):** three reds on `test` ×2 and `floor` — the installer lockstep (expected until
  close-out) and two bridge real-JVM tests (`test_a_real_mpp_converts_…`, `test_a_real_refusal_leaves_no_copy_…`):
  G16 refused the runner's own Java, because GitHub's Ubuntu image ships every JDK under `/usr/lib/jvm` world-writable
  (`temurin-25`'s `bin/java` `-rwxrwxrwx`). Reproduced here by making this container's only JDK world-writable (the
  same `BridgeError`; restored, green). Fixed as #741 fixed it — `sudo chmod -R go-w /usr/lib/jvm` before the suite
  in `ci.yml`'s `test` and `floor`, the SAME step text (so the two merge cleanly); #741's run proved it on the image.
  (Session 2 had first assumed these tests skip on CI; they do not — `Project5_TAMPERED.mpp` is committed.)
- **The dates patch still applies cleanly** on `main` @ `92d64277` (`git apply --check`; none of its 37 files moved).
- **N2 is ruled — G21** in `CONTRACT.md` (the check belongs to its ITEM, per ADR-0526). **N1 is still owed** at the
  dates merge (step 2): the glow test's precondition pools start and finish runs, so no slide guarantees an INSIDE
  FINISH run; make the precondition per kind (`start`/`finish` × inside/outside), add a bar that ends at the slide's
  right edge, and show a finish-inside-glows mutant red BY NAME (`pptx.py`'s one line `glow=not inside` decides both).
- **#741 (the product's import path) was updated by session 2 and waits on the operator:** it merged `main`, closed
  four holes in its POSIX converter guard (another account's primary group — the review finding; POSIX ACLs; a
  link's real target; `.JAR` / jar-named folders) by porting THIS branch's bridge judgment, and now judges the
  product's Java runtime like the bridge (C5); v1.0.304. **When #741 lands, this branch must:** merge `main` again;
  **retire or re-pin its red control** `test_red_control_the_products_substring_test_lets_utf16_through` (both
  parameters, `tests/reports/test_schedule_read.py` — it pins the substring defect ADR-0550 fixed); re-run the G14
  refusal differential against the new `importers/mspdi.py`; reconcile G15–G17 — the product's judgment is now the
  bridge's, with three differences on purpose (group write trusted for the RUNNING user's private group, the bridge:
  the OWNER's; a refused Java named, not passed over; no `java -version` in the product's probe).
- **Stage B's "harden xlsx_read/pptx_read" item is DROPPED:** #740 did it (ADR-0552), and it is on `main` now.
- **Numbers taken:** ADR-0547–0552 (0550–0551 in #741); versions through **1.0.304** (#741). Next free: ADR **0553**,
  version **1.0.305** — re-check open pull requests first. The LODESTAR 2.3 unit (`claude/lodestar-app-updates-q4xos3`,
  no pull request, last commit 2026-12-02 02:36Z) holds no ADR yet; CONTRACT.md's sequencing note covers it.
- **C6, at the operator's request ("judge every link on the converter's path") — DONE in the bridge here and in the
  product in #741, ONE design** (`_links_on_the_way`, the same text in both modules): a jar that is a link through
  ANOTHER link kept in a folder another user can write (`lib/a.jar -> /srv/l/a.jar`, `/srv` world-writable, `l` a
  link to this user's folder) resolved to a safe real path and was TRUSTED by both — another uid really swapped `l`
  (kernel proof, on a copy). Now every link met while resolving is judged (its owner, then its folder with every
  folder above it) before the real path. Bridge: 3 tests red on `810cbabe` (one root-only, it skips where the suite
  is not root), their twins green, 219 passed after; four mutants caught by 2/1/1/1 named tests; the kernel tree
  refused; `LODESTAR.pyz` rebuilt (1,394,079 bytes). Ruling G22 records it. **AV2-01** (a link inside the
  converter's tree swapped between the judgment and the JVM's start) is very likely closed by it — UNVERIFIED:
  re-run AV2-01's own reproduction (`wip/notes/A-verify2.md`) before calling it closed. **When #741 and this branch
  are both on `main`:** add a test holding `_links_on_the_way` identical in the two modules.

## Read, in this order

1. `docs/STATE/lodestar-2.4-build/CONTRACT.md` — the operator's ask (verbatim), the operator's FIVE rulings
   (verbatim), flags G1–G20 (G12–G20 are lead rulings of 2026-12-02, each reversible by the operator), the design
   D1–D7, the stage plan and the re-planned order.
2. `docs/STATE/lodestar-2.4-build/STAGE-RULES.md` — how every stage works (ownership, no git writes by stages,
   `PYTHONPATH` in a worktree, one heavy process at a time, notes as you go, what to do after a restart).
3. `docs/STATE/lodestar-2.4-build/wip/notes/*.md` — every stage's notes (testimony, not findings).
4. ~~`wip/dates-layout.patch`~~ — applied by session 3 (`3262dfc`) and removed: the dates work is the tree now.

## State (session 1's last update — check it against the branch)

- Branch `claude/nice-fermi-vwsjau`, draft PR #738 (titled WIP — do not merge). Every head since `ff85d5f1` is a
  `[skip ci]` checkpoint except where a commit says otherwise; the last CI run (on `44c63ed1`) was red on exactly
  two tests, both since addressed in the tree: the Law-1 census (the bridge is now registered) and the installers'
  embedded-wheel lockstep (rebuilt LAST, at close-out). One PR comment says so.
- **Stage A (schedule core) — built, attacked three times, fixed twice; pushed for CI at the commit that adds
  this line.** `reports/schedule_read.py` (std-lib MSPDI reader; refuses every file the product refuses — G14),
  `reports/schedule_slack.py` (driving slack, a replica of `engine/driving_slack.py`: 0 mismatches over 75,338
  values on the 29 tracked fixtures), `lodestar/mpp_bridge.py` (Java 17+ and the vendored MPXJ converter in a
  private temp folder; G15–G17; its docstring's "Stated limitations" section is for the ADR and README), all in
  `lodestar/LODESTAR.pyz` (1,387,157 bytes, rebuilt by the third re-check) and in the Law-1 transport census.
  OPEN from the third re-check (`wip/notes/A-verify2.md`): **AV2-01 should-fix** — a link inside the converter's
  tree swapped between the safety judgment and the JVM's start ran another user's class (time-of-check /
  time-of-use; consider running a private COPY of what was judged, or judging that no other user can change any
  link or its folder). AV2-02 (the round-2 fixer overwrote one test) is FIXED by the lead: the test restored
  unchanged, red under a mutant that stops judging who can change a Java, green on the code. Notes for the README
  / G17 wording: the sweep removes only folders older than 300 s (a restart within 5 minutes keeps it); SIGQUIT
  and SIGUSR1 act as hard kills; after `kill -9` of the converter the message blames the file; the
  `java -version` probe child can outlive LODESTAR (no schedule data). The lead's own run on this tree: the bridge,
  census, windowless and archive tests — 258 passed; whole-tree ruff and format clean.
- **Stage D1 (dates at the bar) — DONE and independently re-checked, in the WORKTREE only** (`<scratchpad>/wt-dates`,
  branch `wip/dates-2-4`; the patch above is its copy in the branch). Layout + oracle + reconcile + both painter
  stages done and attacked; stage D1c (workflow `wf_0ab4f5c1-bfa`, notes `D1c-layout.md`, `D1c-paint.md`,
  `D1c-verify.md`) fixed what the attack found: ruling 5's fallback (never inside a bar), names kept by their own item
  (the Arial census cases), G19 contrast ink, G20 switch = whole slide, the four tests the attack found red.
  **D1c's independent re-check finished 2026-12-02 08:07Z and refuted none of it; it changed no file.** The lead then
  proved the saved patch current: on a fresh checkout of `78685917`, all 37 files differ from the worktree before
  `git apply` and 0 differ after. The re-check left four NOTES, none a product fault (`wip/notes/D1c-verify.md`):
  **N1** — the glow test (`tests/reports/test_onepager_links.py::test_labels_outside_their_bars_and_type_tags_glow_and_nothing_else_does`)
  never sees a FINISH date inside its bar, so a mutant that glows one passes it (a coverage gap; the product is right:
  one line, `pptx.py` `glow=not inside`, decides both dates); **N2** — timeline-056's milestone label stands nearer
  DESIGN's diamond than its own only if the label's check counts as part of the label (identical on `main`; the
  oracle and the PDF census read the check's role differently — this needs a ruling); **N3** — compare-058 takes a
  line of its own with ~470 pt free on its left, because 2.2's rule takes a side only where the row ends with the
  current bar (1 of 147; 2.2's rule, which D1c did not touch); **N4** — the attack's own pdfcheck/pptxcheck report
  false failures (checker artefacts, each opened; fix them before they ever become gates).
- (Obsolete since session 3: the dates work is merged into the tree, `3262dfc`; there is no worktree to recreate.)

## Next, in order (session 1's list — step 0 is DONE and N2 is ruled; session 2's section above wins where they differ)

0. **FIRST: merge `origin/main` into the branch (a merge commit, never a rebase).** `main` moved to `7b05064a`
   (Law-1 transport census reads names, ADR-0547; LODESTAR's 3.10 floor on Linux, Windows and macOS, ADR-0548;
   the windowless guard reads names, ADR-0549) — the PR is `dirty`, so GitHub creates NO CI run for any push until this is
   done (that, not only the skip marker, is why `b75e3803` and `5298a91a` got none). A dry merge names ONE conflict:
   `tests/ai/test_txlog_law1.py` — keep `main`'s name-reading census and register `lodestar/mpp_bridge.py` in its
   new form (the bridge spawns via `subprocess.run(` and `subprocess.Popen(`); `tests/lodestar/test_lodestar_pyz.py`
   auto-merges. Check `main`'s new 3.10-floor job against the three new archive members; rebuild
   `lodestar/LODESTAR.pyz` if `main` changed any member; ADR numbers up to at least 0552 are TAKEN (see "Other
   sessions in flight" below) — `git fetch` and list the open pull requests before numbering this unit's ADR. If #740
   or #741 has merged by the time you start, merge THAT `main` (one merge, not two). Then push without `[skip ci]`
   and read the run.
1. Stage D1c is finished and re-checked (above): nothing is left red. At the merge (step 2), close N1: give the glow
   test a slide with a finish date inside its bar and show it red under the re-check's `finish-inside-glows` mutant
   (`D1c-verify.md` names the mutant and its pytest plugin). Rule N2 as lead and record it as a flag in `CONTRACT.md`
   (reversible by the operator, like G12–G20). N3 and N4 need nothing now.
2. **Merge** the dates work into the main tree BEFORE stage B (B edits `reports/onepager.py` too): apply the
   worktree's diff, rebuild `lodestar/LODESTAR.pyz` once, run the combined targeted tests (tests/reports,
   tests/lodestar, tests/web/test_onepager*, tests/guards, the census), whole-tree ruff + format, mypy, bandit.
   Push WITHOUT `[skip ci]`; read the run's own log lines.
3. Stages B (the document carries its schedule, record format 4, actions, the server's sniff and 64 MB cap, the
   tables' columns, harden `reports/xlsx_read.py` / `pptx_read.py` against the UTF-16 DOCTYPE bypass — BUT PR #740
   does exactly that: if it has merged, take its guard and drop this item; if it is still open, do not duplicate it),
   C (the
   studio: load `.mpp` / `.xml`, field mapping, extras, the Compare driving-slack controls, disabled states for an
   Excel + `.mpp` mix; HTML-escape every BridgeError), D2 (progress shading, extras and slack on the slide, the
   five painters), E (whole-unit attack), F (close-out: LODESTAR 2.4.0 and the NEXT FREE product version — 1.0.302 and
   1.0.303 are TAKEN by #741 / #740, so re-derive it then, README / USER-GUIDE §12c /
   DESIGN-SYSTEM §7c — three sentences still describe the dates as part of the label — the ADR, the state
   documents, wheel + nine installers LAST).
4. **Owed in the first state-document commit:** PR #737's merge (squash `78685917`, tree identical to its head
   `73e85d77`, merged 83 s after its checks went green), `main`'s run #2062 = success, and `main`'s run #2064
   (46720873372) for `78685917` = SUCCESS, all six jobs, completed 2026-12-01 20:24:52Z.

## Other sessions in flight (seen 2026-12-02 ~08:20Z — re-list the open pull requests, this goes stale)

Both PRs were `clean` (mergeable) then, and both had merged `main` @ `7b05064a`. Whichever of them lands, THIS branch
lands after it: re-merge `main`, then rebuild `lodestar/LODESTAR.pyz` with `tools/lodestar/build_lodestar.py` (never
pick a side of a binary conflict) and, at close-out, the wheel and nine installers.

- **#741** `claude/happy-dirac-ni70ma` — ADR-0550 (the schedule import path hardened: a parser-level DTD guard,
  documented converter layouts, a private JVM folder) and ADR-0551 (PEP 639 licence metadata); v1.0.302. Changes
  `importers/mspdi.py` and `importers/mpp_mpxj.py` (this looks like session 1's spawned product task for the G14
  findings). After it merges: **re-run the G14 refusal differential** (`reports/schedule_read.py` must refuse every
  file `importers/mspdi.py` refuses, and the product may now refuse more), and reconcile `lodestar/mpp_bridge.py`'s
  converter layouts (G16) and private folder (G15/G17) with the product's now-documented ones.
- **#740** `claude/laughing-galileo-l1qboq` — ADR-0552 (the workbook and deck readers' DTD guard is the parser's,
  not a byte test); v1.0.303 and **LODESTAR 2.2.2**. Changes `reports/xlsx_read.py`, `reports/pptx_read.py` (stage
  B's hardening item), `lodestar/LODESTAR.pyz`, `lodestar/README.md`, `web/lodestar_shell.py`,
  `tests/lodestar/test_lodestar_launch.py` and `tests/lodestar/test_lodestar_surface_uid.py`. Expect conflicts with
  stage C (the studio) and stage F (the README).

## Still the operator's

- ADR-0545's F1–F6, the header price, R3, the D8 list; ADR-0546's "byte for byte" wording (the record vs the part).
- G7 (how ruling 3 on extra fields was read) has never been confirmed or corrected.
- Every lead flag G12–G20 is the operator's to reverse.

## Traps paid for in session 1

- **(session 3) A commit message that QUOTES the skip marker IS the skip marker.** GitHub skips the PR run when the
  head commit's message contains the bracketed marker ANYWHERE — `f16a165` said it was pushed "WITHOUT" it and got no
  run. In a commit meant for CI, never spell the marker; write "the skip marker".

- Commit identity: the environment's `GIT_AUTHOR_*` / `GIT_COMMITTER_*` override git config; commit with
  `env -u GIT_AUTHOR_NAME -u GIT_AUTHOR_EMAIL -u GIT_COMMITTER_NAME -u GIT_COMMITTER_EMAIL git commit ...` so the
  commit is `Claude <noreply@anthropic.com>` and signed (the stop hook checks both). No model name in any commit.
- The container restarted at 00:10Z and 01:24Z (cause not known; the kernel build changed across one). Keep every
  stage's notes current and the worktree's patch in the branch.
- Never commit scratch scripts into the tree: CI's whole-tree `ruff check .` failed on them once (368 errors).
- A mid-stage checkpoint the stop hook forces carries `[skip ci]`; a finished stage runs CI.
- **A `[skip ci]` push right after a CI push can swallow the CI run.** b75e3803 (stage A, pushed FOR CI) got no
  run at all: the docs-only `[skip ci]` commit pushed a minute later became the PR's head before GitHub processed
  the event, and the skip marker was read off THAT head. After a push meant for CI, push nothing until
  `gh api repos/<repo>/actions/runs?head_sha=<sha>` shows the run. Never an empty commit to kick CI.
- The previous model hit its usage limit mid-stage (it resets 2026-12-03 05:00Z); the operator ruled "continue
  using Opus 5.5". ADR-0240 asks for the strongest available model on parity / engine work: ask the operator which
  model to use if that question is open again.
