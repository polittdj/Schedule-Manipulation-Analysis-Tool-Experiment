# LEAD-RULINGS-A186 — session 20 (lead A186), 2026-12-17 UTC. Wins over every brief of this session.
(R-1 … R-187 stand except where this says otherwise. Times are UTC, from `date -u`.)

## R-188 (21:05Z) — session 20's ground, measured; ROUND 2 re-run whole
- `get_session` (20:57Z): configured model claude-opus-5-5, SERVED claude-fable-5-2 (`user_switched_model`), effort medium,
  ultracode ON, context max 1,000,000 (autocompact threshold 901,600, source "settings"); rate_limit_info seven_day "allowed".
  The session was created 20:55:52Z — the same minute as A185's hand-off.
- NEW CONTAINER: A185's round-2 trees and scratch are gone; no round-2 RETURN reached session19/lane-notes/ (only ICON-B.md's
  two start lines). So ALL of round 2 is re-run from S19-ROUND2.md (wf_81b792cb-f9b, launched 21:04Z).
- Rebuilt: /home/user/b738 = #738's branch @ 6c9e0d1 (worktree); $B = /tmp/claude-0/s/633146967856/scratchpad/build (the
  briefs' old $B path symlinked to it); $B/wt/{PB,R12,DD} = f197e16 + session19/wip/*-build-on-f197e16.patch — each applied
  CLEAN (17 / 14 / 18 files); $B/wt/ICON = 8771201d. Editable install from /home/user/b738; python playwright 1.63.0 driving
  chromium 158.0.8127.88 (launch proven); Python 3.10.20 (uv); mypy 2.3.1; ruff 0.16.10; JDK 21; pdfdetach present.
- Routing (ADR-0564), as R-187: ICON-B / ICON-V Opus high; P-FIX4 Sonnet, P-RV4 Opus high; DD-FIX1 Sonnet, DD-RV1 Opus high,
  DD-V2 FABLE high; R12-FIX3 Opus high, R12-V2 FABLE high. Two agents at a time on this machine (4 CPUs).

## R-189 (23:32Z) — ROUND 2's returns RULED (wf_81b792cb-f9b: 7 of 9 agents ran; DD's chain stopped at DD-FIX1 for a ruling)
- ICON (ICON-B Opus, ICON-V Opus): 0 PRODUCT, 0 TEETH. The lead READ side-by-side.png: a compass instrument (bezel, 4 + 4
  ticks, N, red-north / pale-south needle, pivot) at 256 / 128 / 64 / 32; a ring with a red / pale needle at 16; not a star.
  The preview was SENT to the operator at 23:33Z (their yes / no; default YES). Shortcut premise, measured twice on two real
  archives: a new archive put in the old one's place writes NOTHING (the star stays); `--shortcut`, or a first run from a new
  folder, writes LODESTAR-compass.* — so the delivery's steps MUST run `py -3 LODESTAR.pyz --shortcut`. ICON-V's two TEXT
  (README states the icon-cache premise as fact; a docstring's "by size") are fixed by the lead at the icon's carry-in.
  UNVERIFIED (no Windows host): that the .lnk is rewritten and Explorer shows the new picture at once — the operator's test.
  NOT changed, the operator asked (default: leave): the in-page mark is still "✦ LODESTAR" / "Take a star fix".
- LANE P (P-FIX4 Sonnet, P-RV4 Opus): loop 4 holds, 0 PRODUCT. print-marking runs four modules, floor 411 in ci.yml AND
  MIN_PASSED (measured 89 + 122 + 18 + 182, twice). LANE P IS DONE -> carried first. Stage E backlog: P-RV4's W13 link-check
  twin, the "both" test name, the wiring regex's node-id hole (the job's floor catches it). HANDOFF's "two modules / 211"
  sentence is rewritten at stage F.
- R1 + R2 (R12-FIX3 Opus, R12-V2 FABLE second verifier): 0 PRODUCT; X1 words fixed (words only: 3,000 workbooks, 0 decisions
  moved). R1 + R2 ARE DONE -> carried second. Stage E backlog (tests only): T-A (Compare slots' row refusals unwitnessed —
  FIRST), T-B, T-C, T-D, T-E; TEXT X-2, X-3 (X-1 is in a design note: kept out of the ADR). DISCLOSED in the ADR:
  N-2 (a workbook row number of 4,301+ digits or a non-decimal digit answers 500 "LODESTAR hit an unexpected error" at three
  doors, no echo, session untouched — A0923-IMP-005's strict xfail; R-184 N8's "both refuse" is corrected to "a 500"),
  N-1 (session_payload echoes 20 characters of a record key — pre-existing), N-5.
- DD (DD-FIX1 Sonnet, tests only): every DD-V1 survivor now red by name (V4 first: Compare pptx + pdf draw CURRENT's status
  date; the xlsx draws no data date — byte-identical under V4, pinned as an equivalence). Its two open items RULED:
  (1) E8 TEXT — FIX, words only, Opus (src): with nothing typed and no status date the restore toast says "… (this page:
  the computer's date), or the computer's date." New default words: "No data date was set in the export: each page draws
  its schedule's status date, or the computer's date when its schedule has none (this page: <date | the computer's date>)."
  (2) the F4 census instrument was lost with DD-F2's container AGAIN (never committed): DD-FIX2 rewrites it, clock pinned,
  and it is committed as *.py.txt this time. Chain: DD-FIX2 Opus -> DD-RV1 Opus -> DD-V2 FABLE (wf_ea6cb309-2db, 23:33Z).
- CARRY-IN mechanics, measured: PB-final and R12-final patches (built on f197e16) apply with `git apply -3` on #738's head
  (main merged) with no conflict. The rebuild needs `git fetch --depth 1 origin 163d1942…` first in a new shallow clone
  (the tool refuses an override it cannot resolve); then 9 of 9 installers pin 163d1942, 0 the graft.

## R-190 (2026-12-17 23:40Z) — TWO ROUND 2s RAN (A185's container was alive); R1 + R2 REOPENED on A185's F-MEM (PRODUCT: BUILD)
- THE LEAD'S ERROR: A185's container did not die at the hand-off; its wf_67bbbd87-b5b finished and A185 pushed its results at
  23:04Z (session19/lane-notes/*RETURN.md, wip/*-round2-*.patch, icon/). A186 re-ran the whole round without first reading
  A185's status with list_sessions (it read "blocked", not gone). Cost: about 2.1 M subagent tokens of duplicate work.
  RULE from now: before re-running a predecessor's in-flight workflow, read the predecessor's session status and fetch the
  branch once more; a card's "IF THIS IS A NEW CONTAINER" does not say the OLD container is gone.
- What the duplicate bought: two BLIND runs of the same round. They agree on lane P (0 PRODUCT; floors 411 here / 397 there —
  different TEETH-2 witnesses) and on the icon's premise (--shortcut replaces; in-place does not). They DISAGREE on R1 + R2:
  A185's Fable R12-V2 found F-MEM, this run's Fable R12-V2 did not (n = 2 for "one Fable second verifier is not exhaustive").
- TREES: this session's trees are the base (live, verified here). From A185's run are taken: F-MEM, its TEETH-1 / TEETH-2
  (= this run's T-D / T-E), DDV1-X1 (two reports/onepager.py docstrings say "else the computer's date": the lead fixes them
  at DD's carry-in — comment-only), DDV1-X2 (= E8, already ruled), its ICON-V TEETH-1 (16-px frame in the not-star witness:
  this run's witness already holds all five sizes, ICON-V V0 "not_the_old_star[256..16] 5 FAILED").
- F-MEM RULED PRODUCT -> BUILD (R12-FIX4 Opus, then R12-RV3 FABLE; wf_8af54c7c-45f): the depth scan R1 / R2 added keeps one
  regex repeat frame per escape — a 31 KB PDF peaks the server at 2,065 MB where pristine uses 137 MB, and under a 1,500 MB
  limit a named refusal becomes a 500. A regression this lane created is not "accept and disclose". The fix must move no
  decision and no sentence. Both verifiers' TEETH (T-A … T-E) ride the same loop (tests only).
- THE ICON: two drawings exist (A: this run, upright needle, N on the bezel; B: A185's, tilted needle, N inside). Both sent
  to the operator (23:33Z, 23:42Z); question 1 = which (default A), question 2 = leave the in-page star mark (default yes).

## R-191 (2026-12-18 00:45Z) — lane P CARRIED (d02bbcb); the container RESTARTED at ~00:10Z; DD-FIX2 + DD-RV1 hold
- Lane P's carry-in: `git apply -3` clean; pyz 1,962,306 B / 60 members; 9 of 9 installers pin 163d1942. Local gate: statics
  clean after one fix (below); 1,152 passed, 6 failed, none PRODUCT: 3 x converter-pin guard = the lead's own
  `git fetch --depth 1` of 163d1942 made it a graft boundary (the guard was RIGHT; `--depth 2` -> 3 passed); 2 x .mpp route
  + 1 x print sheet = timeouts under two agents' load (3 passed alone). CI on d02bbcb at 00:42Z: 8 of 11 jobs success
  (print marking, browser, cui-guard, linux, windows, lodestar 3.10 x 3), test 3.11 / 3.13 and floor still running.
- ruff 0.16 would re-flow two of session19/CP-AUDIT's notes (fenced python in verbatim evidence) and turn CI red on the next
  code push: pyproject's format exclude gains that folder (2 files "would be reformatted" -> 0), with the audit/*.md reason.
- Restart: /tmp, the worktrees, the installs and Python 3.10 survived. DD-FIX2 (E8 words as ruled, AST-proved words only;
  census instrument rewritten, clock pinned, DD-B's NUMBERS line reproduces EXACTLY: 72/72/67/67/0/10375/274) and DD-RV1
  (0 PRODUCT, 0 TEETH open; DD-final-on-f197e16.patch == T) were done; DD-V2 (Fable) and R12-FIX4 were cut and RESUMED
  00:41Z (same run ids). census_dd.py.txt is committed this time (session20/dd-instr).

## R-192 (2026-12-18 03:00Z) — lane P CI 12/12; R1 + R2 DONE and pushed; DD DONE (second verifier + its teeth); R3 + R4 launched
- CI on d02bbcb (lane P): 12 of 12 success at 02:48Z (test 3.11 / 3.13 took about 3 h). Read off the check-runs API.
- R1 + R2: R12-FIX4 (Opus) fixed F-MEM by capping the string token at 256 escapes per match (`_ESCAPES_PER_MATCH`), the
  rest continued by `_JSON_STRING_REST`. It REJECTED the other verifier's remedies (B) and (E) on measurement: each moves a
  decision on damaged texts. R12-RV3 (FABLE): HOLDS — 0 decisions / sentences moved on 12,093,235 exhaustive texts + 246
  door cases, 3.13 == 3.10; a 32 KB PDF's restore peak 2,069 MB -> 121 MB (= f197e16); under RLIMIT_AS 1,500 MB the pre-fix
  tree answers 500, T answers 200 by name. T-A … T-E witnessed (H13c, D14, D14b, S6c, H12e, X7 red by name). Carried:
  f135412, pushed 02:48Z. Stage E backlog: RV3 TEETH-1 (nothing holds the REST pattern's chunk size; cost only), TEETH-2
  (the reader-side budget edge, pre-existing), TEXT-1 (W15m's docstring cites a scratch probe). Disclosed in the ADR:
  text outside a string that is no bracket scans 3.1-3.6x slower per byte than before (never the worst family).
- DD: DD-V2 (FABLE second verifier): 0 PRODUCT; R-178 holds by independent oracles (72 files' drawn date vs ElementTree's
  StatusDate; 576 restores 0 bad; the committed census reproduced on both trees; LAW 1 differential byte-identical).
  ITS T-1 REFUTES R-189's "the xlsx draws no data date": the workbook's Notes sheet states the deck's slide count, which
  moves with the date (the product is right; the lead's ruling and one docstring were wrong). RULED: T-1, T-2, T-4 are
  survivors on the NUMBERS seam -> fixed NOW (ADR-0564), T-3 + TEXT-1 with them: DD-FIX3 (Sonnet, tests only, 11 witnesses,
  module 73 passed) and DD-RV2 (Opus): X1, X2, X4a, X4b, X14, X15, Z2a each red by name; DD-V2's surviving list is EMPTY.
  DD's final tree = f197e16 + session20/wip/DD-final2-on-f197e16.patch. DDV1-X1's two onepager.py docstrings fixed by the
  lead at the carry-in (comment-only). Carried LOCALLY (not pushed while R1 + R2's CI runs): `git apply -3` clean, 18 files.
- THE .mpp "LODESTAR is stopping" FLAKE (local, combined runs under load; 2 in lane P's gate, 27 in R1 + R2's; each passes
  alone; CI's full suite on d02bbcb did NOT show it): `mpp_bridge._STOPPED` is process-global and never cleared by design;
  tests/lodestar/conftest.py swaps in a fresh Event per test. The lead's HYPOTHESIS (UNVERIFIED): a Quit's stop() that runs
  after its test's teardown sets the NEXT test's Event (or the real one, for tests outside tests/lodestar). Six bisect pairs
  (intake, restore_api, pyz, py310, installer, state_docs + the failing test) did not reproduce it. Also measured by DD-FIX2:
  a process with a moved clock sweeps other processes' in-flight conversion folders in a shared /tmp (agents now use a
  private TMPDIR). Stage E: find the leaking test or disprove the hypothesis.
- R3 + R4: tree $B/wt/R34 = local 0b4dac7 (P + R1+R2 + DD); the prototype patch applies with -3, no conflict (8 files).
  R34-B Opus high -> R34-V1 FABLE high (wf_2012b73c-c99, 02:58Z). A second verifier (Fable) follows the fix loop.

## R-193 (2026-12-18 05:50Z) — R1 + R2 CI 12/12; DD pushed (9ac9c8b); R3 + R4 built and first-verified (0 PRODUCT): its teeth RULED
- CI on f135412 (R1 + R2): 12 of 12 success (read 05:45Z). DD's local gate, re-run on a settled tree (the first run was
  spoiled by the lead's own `git reset` under it): statics clean, 918 passed, 2 skipped. DD pushed 05:45Z as 9ac9c8b.
- R34-B (Opus): built on 0b4dac7 (P + R1+R2 + DD); STEP 1 reproduced the lane's failures on the pristine tree (DD alone: 35
  route 500s + one entry 500; through the record key 40 route 500s, session touched; /api/today 500 at 9999-03-01).
  TWO PREMISES FELL: "the lower edge 0001-12-31 crashes" (it drew; rows of 0001-03-01 crash) and "a 9999 finish on any task
  crashes" (task 0, the summary, is never drawn) — the witnesses were moved to what is true, the ruled bound kept.
  THE CARD's "applies with -3, no conflict" did NOT hold for the builder (the lead's --check passed, the real apply did not:
  the page_model hunk was placed by hand after DD's W6 block). 47 witnesses, 41 of 42 mutants red (1 equivalent).
- R34-V1 (FABLE first verifier): 0 PRODUCT. 23 hostile dates x 72 doors: HEAD 159 of 1,656 cases answer 500; T 0 — 495
  refusals, 8 fixed sentences, nothing echoed, session untouched; the archive on 3.13 == 3.10 (662 of 662). LAW 2: 72
  schedules, 360 exports byte-identical by member. DD's census on T == the committed one.
- RULED: T1 (seven surviving mutants that answer HTTP 500 at the real door: one operand / slot / page of a bound
  unwitnessed) reopens the stage for a tests-only loop NOW (ADR-0564); T2 … T6 and TEXT X1 (a src comment that says what the
  code does not do) ride it. R34-FIX1 Sonnet -> R34-RV1 Opus -> R34-V2 FABLE second verifier (wf_4939646c-c30, 05:50Z).
  X2 for the ADR: POLARIS behaviour changes through FOUR shared modules (reports/onepager.py, onepager_risks.py,
  web/onepager_actions.py, reports/session_payload.py), not the two the ruling named.
- N1 — THE COST OF THE RULED Q3, not in front of R-180 when it ruled: a chosen duration extra's label gains the day's length
  ("Duration (d = 8 h) 9.5 d"), the slide is laid out again, and the slide count moves 2 -> 3 on 3 of 58 files (24Hour
  Calendar, Hard_File_updated3 x2); placement differs on 53 of 58. Decks with no duration extra are byte-identical.
  NOT re-ruled by the lead (the alternative, "table headings only", is a src change + a re-verify): ASKED of the operator
  (question 3, default: keep as ruled); their test shows it on their own file.
- Stage F drafting started beside the loop (one Opus agent, read-only on the trees, drafts under $B/stageF/).

## R-194 (2026-12-18 06:30Z) — THE CLOSE-OUT's SCOPE measured (stageF/EF-SCOPE.md: 111 open rows); THE BYTE FREEZE; in / out RULED
- Two read-only Opus agents: STAGE-F-DRAFT (session20/stageF/: ADR drafts 0569-0574, STAGE-E-BACKLOG, README-CHANGES,
  STATE-DOCS-DRAFT, VERSION-PLAN) and STAGE-EF-SCOPE (EF-SCOPE.md). What the card did not say: #738 carries NO ADR over main
  (`git diff origin/main HEAD -- docs/adr` empty) — not for lanes S, X, C', stages A-D or JOIN either; CONTRACT.md:1040-1074
  is stage F's list ("the ADR folds this file in"); lodestar/README.md never names .mpp / Java / the converter; the archive
  still prints "LODESTAR 2.4.0". ADR numbers 0558 / 0560 / 0561 / 0562 are claimed by open POLARIS PRs: next free = 0569.
- THE ORDER (the operator's: the program on their computer, their test, then merge) and THE BYTE FREEZE: the LODESTAR.pyz the
  operator tests must be the one that merges, so EVERY archive-member byte (a comment included) is settled BEFORE the cut.
  WP-1 (src freeze) and WP-2 (the 16 LAW 1 / NUMBERS teeth — a witness can expose a product defect) run before the cut;
  then the cut + delivery; WP-3 (other teeth), WP-4 (user docs), WP-5 (ADRs), WP-6 (state docs, installers, CI) while the
  operator tests. A src change forced by their test or by a later witness re-opens WP-1 and the build is cut again.
- RULED IN (before the cut): R3 + R4's carry; the icon (drawing A if the operator has not answered: the stated default);
  VERSION 2.5.0 with its three pins re-pinned by name; the src docstrings / comments / sentences stage E's verifiers found
  false (E-07-F3, E-08-T3, E-09-F1, E-12-F4, E-13-X1, E-14-F6, E-21-T1's src half) + the lead's own awkward re-wrap in
  onepager.py's subtitle docstring — one Opus text fixer AFTER R3 + R4's carry (same files), an Opus re-verify (AST equal
  for comments; a red-first witness + by-name pins for any DISPLAYED sentence).
- RULED OUT of 2.5.0 (a follow-up PR; each DISCLOSED in the ADR as a named limit): OLD-1 (register cell quadratic), OLD-2
  (a POST with neither fetch metadata nor Origin — A182's ruling stands), OLD-3, OLD-4, OLD-5 (crafted-record / upload
  edges, pre-existing; OLD-5 measured first in the follow-up), OLD-7 + E-16-T1 (grammar), OLD-9, R-7, R-8, R-9, R-10,
  R34-4 and left_off_block (dead code), P-7, X-2 (README limit: one LODESTAR per temp folder when clocks differ).
  Reason: none is a regression of 2.5, each is reachable only through a crafted file or is cosmetic, and each is a src
  change that would cost a verify loop and a re-cut; the operator's priority is the working program first.
- WP-2 launched 06:28Z (wf_f055c8b3-905): two Sonnet fixers on disjoint test folders, tree $B/wt/WP2 = 781091f, an Opus
  re-verify of all 16 rows. A witness red on the tree itself = PRODUCT -> the lead rules before the cut.

## R-195 (2026-12-18 07:40Z) — R3 + R4's SECOND verifier found 2 PRODUCT; WP-2 found 1; ONE last src loop before the freeze
- R34-FIX1 (Sonnet) + R34-RV1 (Opus): V1's teeth witnessed, holds. R34-V2 (FABLE second verifier): R4's bound holds at
  every door it found (0 HTTP 500 in 4,700+ cases; pristine red first). FINDINGS RULED:
  P1 (R3 CREATED it): an oversized <MinutesPerDay> (6e27 and up) makes duration_day raise -> HTTP 500 at the mapping and
  upload doors where the pristine tree answers 200 / 303. BUILD remedy (a): "" on ArithmeticError (no new refusal).
  P2 (pre-existing, NUMBERS): Date.UTC maps a year below 100 to 1900 + y, so the data-date scrubber commits a date 1,900
  years off on a slide of years 0002-0099 — inside the range R4's new sentence names. BUILD: fix the JS date construction
  (not "raise FIRST_DRAWN": that would move a ruled sentence to hide a defect).
  X1 (R4 created: a skipped row keeps a "drawn across the whole month" note) and X2 (R3 created: an empty Prior column
  headed with CURRENT's day) — BUILD. T1-T6 — tests now (T1-T3's mutants answer 500 at the door).
- WP-2 (two Sonnet fixers, Opus re-verify; 16 rows): 15 WITNESSED, 1 OPEN = E-10-F1 PRODUCT (pre-existing, NUMBERS):
  shade_shows decides "half up" on a float product, so an exact decimal tie falls a day low (part 0.58 of 25 days, cut at
  day 14: no span, no legend entry). Reach: a part off the k / days grid = a hand-edited record. RULED BUILD (LAW 2: the
  docstring, the ruling and the tests' own oracle all say half up; the loop is open anyway), with the REQUIRED proof that
  no on-grid decision moves. WP-2's tests patch (14 files, tests only) is carried with the freeze.
  P-6 was a TEST-HARNESS defect (emulate_media(media=None) does not reset; "null" does): fixed in two harness calls.
- The false src texts ruled IN by R-194 ride the same loop. SRC-FIX Opus -> SRC-RV FABLE (wf_6f84439f-cc4, 07:38Z).
- Q3's cost, measured twice now (R34-V2 N1): +10 characters per duration extra on EVERY bar label; the slide count moves
  only under one mapping (3 files), not under another (122 uploads, 0 moved). The lead's stated default (keep) stands
  until the operator answers question 3; a "headings only" answer re-opens the freeze.
- CI on 9ac9c8b (DD) was CANCELLED as a whole at 07:12Z, 87 minutes in (three jobs at once; no push at that time — the
  last was 06:30Z, notes, [skip ci]; cause UNKNOWN to the lead). NOT re-run by the lead (a run that started and stopped
  goes to the operator first); DD's CI is the next code push's. REVISED: no per-carry CI from here (3 h each) — the freeze
  head gets the full CI 12/12 before the cut, which covers DD, R3 + R4, the icon and the version together.

## R-196 (2026-12-18 07:55Z) — THE LEAD RULED R-195 FROM A DRAFT; corrections, and X2 RE-RULED
- THE LEAD'S ERROR: at 07:24Z R34-V2-RETURN.md was on disk but R34-V2 had NOT returned (its workflow notified at ~07:50Z).
  R-195 was ruled from that draft. RULE: a RETURN file is read only after its agent's notification; a file on disk is a
  draft until then. What the final return changed:
  (1) "0 HTTP 500 in 4,700+ cases" is WRONG -> 2,734 sessions and restores (404 + 672 + 650 + 1,008).
  (2) X2 is WITHDRAWN as a TEXT finding (its NOTE N6): the heading "Prior <CURRENT's label>" over an empty PRIOR column is
      a PINNED pre-lane contract (G34: test_lodestar_schedule_card.py::test_what_the_tables_do_with_an_extra_the_other_
      slot_lacks_is_said_on_each_card; V2's m20 is RED there by name). What R3 ADDED is only the DAY in that heading.
  (3) T5 is m32 alone. Totals: 35 mutants, 21 red by name.
- X2 RE-RULED: remove ONLY the day R3 added from an empty Prior column's heading ("Prior Work", not "Prior Work
  (d = 10 h)"): a day borrowed from the other file is a false statement; the label contract G34 STAYS as pinned.
  SRC-FIX read V2's final note itself and is building exactly that (its notes, 07:5xZ: "strip the day only, keep the
  label"; the brief's "or the CURRENT file's label" half NOT built) — the brief's item D is hereby narrowed to it.

## R-197 (2026-12-18 09:10Z) — SRC-FIX's three open items RULED; the freeze candidate assembled and pushed (aba695c)
- SRC-FIX (Opus): A-G built, 27 of 27 mutants red by name; F: Decimal(repr(part)), 0 of 2,670,668,000 on-grid decisions
  move, 100 of 5,200 exact ties were a day low before. It STOPPED on three: (1) D's label half -> KEEP THE BUILD (only the
  borrowed day goes; G34 stays); (2) E-08-T3's DISPLAYED refusal (a hostile PATH names a java that does not exist "can be
  changed by another user") -> NOT changed in 2.5.0: it refuses, the safe direction; follow-up, DISCLOSED; (3) E-21-T1's
  rail words -> the earlier L-d ruling stands (R-194 over-included them): not changed.
- THE CANDIDATE (local, then pushed 10:17Z as aba695c): 0b4dac7-equivalent + WP-2's tests + the icon (drawing A — the
  operator had not answered; the stated default) + FREEZE-on-0b4dac7.patch + VERSION 2.5.0 (three pins re-pinned by name).
  LODESTAR.pyz 2,014,061 B, sha256 8d19fd5a1c9a27ef…, answers "LODESTAR 2.5.0"; 9 of 9 installers pin 163d1942.
  Local gate: statics clean; tests/guards + installer + desktop + state docs + ALL of tests/lodestar + tests/reports:
  6,999 passed, 2 failed (this image's pdfdetach), 3 skipped, 67 min.
- A pushed commit carries the lead's scratch title "WIP-LOCAL icon A + WP2 tests (not pushed)" (29c0f22): contents right,
  title stale; the squash-merge replaces it.

## R-198 (2026-12-18 10:45Z) — SRC-RV (FABLE) holds, 0 PRODUCT; its NUMBERS survivor fixed now; CI's print-marking job RED on a NEW witness
- SRC-RV: A-G hold as built; A 25,056 requests 0 x 500 (pre-loop 522); B real Chromium years 0002-9998 right (pre-loop
  394 wrong steps); F 9.0e9 on-grid decisions unmoved against its own exact oracle; LAW 2: 144 uploads byte-identical;
  DD's census == the committed one. T-1 (a mutant rounding the part to three places survives; 34 tasks of the Large Test
  File family are long enough to move) is a NUMBERS guard survivor on tracked files -> tests now, with T-2, T-3
  (RVT-FIX Sonnet -> RVT-RV Opus, wf_ba05dda7-d58). Tests only: the freeze holds.
- CI on aba695c, "print marking (Law 1, every sheet)": 1 failed, 444 passed —
  test_the_sheets_the_page_prints_are_landscape_by_its_own_rule[pair]: "Letter: prints 1 sheets, not 3" (WP-2's E-12-F3
  witness; green locally). THE LEAD'S HYPOTHESIS FELL (QC-3): "printed before the slides were held" — with CPU throttled
  x6 the page holds 3 pages and prints 3 sheets. The lead's wait hunk is therefore UNPROVEN (kept uncommitted).
  Because one sheet where three are expected is a LAW 1 question (what IS that sheet?), an investigator (Opus) and an
  adversarial check (Fable) are diagnosing it (wf_c6c07513-f3e) before anything is called a test defect.

## R-199 (2026-12-18 11:30Z) — CI's red witness DIAGNOSED: the lead's hypothesis was RIGHT, its refutation was WRONG; a PRODUCT defect: THE FREEZE REOPENS
- PW-DIAG (Opus) + PW-CHECK (Fable, three forcing methods of its own): a deck page arrives WITHOUT its slides and fetches
  them from /api/state at boot; `window.LSStudio` exists before the answer. A print before the answer finds no slides and
  prints the one-slide zone: ONE sheet, slide 1 of K. A 150 ms delay of the answer reproduces CI's exact signature
  ("Letter: prints 1 sheets, not 3", A4 clean, [pair] only: Compare's /api/state takes ~10x Timeline's).
- THE LEAD'S ERROR (R-198): the refutation throttled the RENDERER's CPU; the answer comes from the in-process Python
  server, which throttling does not slow — the check could not refute the claim (QC-1's last bullet). The hypothesis stood.
- TEST half (carried locally as 96097ce): open_page waits for the boot fetch to settle (the predicate
  test_lodestar_page_space_browser.py already uses); red -> green under the forced delay; 20 of 20 green three ways; four
  @page mutants still red by size; 7 exposed tests + 58 guard tests that passed without measuring the deck are closed.
  CI's "browser" job on aba695c: 1,796 passed, the SAME one test failed — nothing else red there.
- PRODUCT (created by 2.5's paged deck), RULED BUILD in 2.5.0: the browser's own print (Ctrl+P) before the answer lands
  prints 1 marked sheet of K with slides 2..K silently missing; a LOST boot answer is never asked again, so every print
  from that page (the Print button too) is 1 sheet. Measured /api/state on a Compare: 56-69 ms at 130 rows, ~0.5 s at
  1,000, ~0.9 s at 2,000 — an operator-sized file opens that window for most of a second. Every sheet that prints IS
  marked, so the marking holds; but lane P's own rule is "every sheet marked, or ONE sheet that says so", and a deck that
  prints short without a word is the silent wrong answer this project refuses. Remedy ruled: while a 2+-slide deck is not
  held, any print gives the guard's ONE marked sheet saying the slides are not loaded; a failed boot fetch is asked again
  (bounded); once held, the print is what it is today. PRT-B Opus -> PRT-V FABLE (wf_101d9dd3-982, tree $B/wt/PRT).
- RVT (Sonnet + Opus): SRC-RV's T-1 / T-2 / T-3 witnessed (rvF5b, the four- and five-place cuts, rvD5, rvC1 red by name;
  the 2,762-day bar is Large Test File2's UID 7376). Three docstring wordings (X-a/b/c) -> WP-3.
- aba695c is NOT the build: the freeze head will be 96097ce + PRT + rebuild, with a new full CI run.

## R-200 (2026-12-18 12:20Z) — THE OPERATOR asked "Is this stuck in a loop?"; offered A / B; they typed "A"
- Asked ~12:13Z. The lead's answer: not a loop (five different PRODUCT defects found and fixed in five rounds), but the
  lead's time estimates were wrong each time and the operator has held no build for ~15 hours. Offered: A = finish the
  print fix (PRT), then cut; B = cut a test build now from aba695c with the Ctrl+P short print disclosed (not the bytes
  that merge). THE OPERATOR: "A" (verbatim). So: PRT-B -> PRT-V -> rebuild -> one full CI -> the zip.
- "A" answers THAT question only. Questions 1 (compass A / B), 2 (the in-page star) and 3 (the day on duration labels)
  are still UNANSWERED: the stated defaults stand (compass A is in the candidate; star left; day kept).
- STOPPING RULE from here (the lead's, said to the operator): after PRT-V, no NEW verifier is launched before the cut. A
  PRODUCT finding by PRT-V on PRT's own change is fixed; anything else it notes goes to the follow-up list, disclosed.

## R-201 (2026-12-18 14:50Z) — PRT built and FABLE-verified (0 PRODUCT): THE FREEZE; the repo audit the operator asked for
- PRT-B (Opus): while a 2+-slide deck is not held, every print is the guard's ONE marked sheet with the fixed sentence
  (JS constant NOT_LOADED; default words, the operator's); a failed boot fetch is asked again 3 times and once more on each
  Print press; a held deck prints byte-identical PDFs to 96097ce (28 of 28). A premise FELL as worded (the Print button
  already WAITS for a slow answer: kept; its not-loaded sheet is witnessed in the LOST case) — confirmed by the lead.
  print-marking floor 411 -> 456 in ci.yml AND MIN_PASSED (measured 97 + 133 + 38 + 188).
- PRT-V (FABLE): 0 PRODUCT. 656 headless PDFs + 176 through the real print pipeline (headed Chrome, kiosk printing) + 12 by
  a real Ctrl+P + 96 in guard mode: 0 faults; red on pristine 96097ce (72 of 82). An answer landing while the dialog is
  open still gives the not-loaded sheet. Held decks byte-identical (75 of 75, incl. a 1,000-row Compare). Retry bounded:
  4 asks at 0 / 1 / 3 / 6 s, then none. 3.13 == 3.10 on the rebuilt archive.
- BY THE STOPPING RULE (R-200): no new verifier before the cut. PRT-V's 8 TEETH (T1 a TWO-slide deck unwitnessed; T2 / T3
  guard mode unheld; T4-T6 the not-loaded sheet's position / visibility force — LAW 1 force, unreachable on LODESTAR's own
  stylesheets today; T7 a not-OK answer's retry; T8 one-slide pages stay quiet) are TESTS ONLY and go into WP-3 with
  PRT-V's own witnesses (its instr folder) BEFORE the merge — they do not move an archive byte. TEXT 3 (a JS comment's
  "a second later each time": measured 1 / 2 / 3 s) fixed by the lead before the freeze (comment only; node --check ok).
  TEXT 1 / 2 (README's Print bullet, ADR-0569's limits: the not-loaded sheet is two sheets on A5 at 200 % / A6 from 140 %)
  -> WP-4 / WP-5. DISCLOSED: after the three retries only the Print BUTTON asks again (a browser print keeps printing the
  not-loaded sheet until the button is pressed or the page reloaded); an answer that never comes leaves the button waiting.
- THE FREEZE HEAD (local, gate running 14:45Z): 96097ce + PRT + the comment; LODESTAR.pyz 2,016,613 B,
  sha256 4f34c4f2e4e2b186e234f0bb6815053b8711f69e6b569e402268a35b5c55cf1b, "LODESTAR 2.5.0"; 9 of 9 installers pin
  163d1942. Push after the local gate; the cut after CI 12 / 12.
- THE OPERATOR's question (~12:40Z, with a screenshot of the six open PRs): "Do a read only audit". Done read-only through
  the API and reported: #738 live; #748 / #750 / #751 / #752 / #753 = the POLARIS queue frozen 2026-12-04 (7-8 behind main,
  four red, #752 conflicts, two claim one ADR number) — to be merged in order when POLARIS resumes, not closed; 17 branches
  without an open PR: 1 provably safe (loving-euler, 0 ahead), 6 with all PRs merged but commits ahead, 7 whose PR closed
  unmerged, 3 that never had a PR — a CONTENT check is owed before any delete (after 2.5.0 is delivered); this session's
  proxy refuses branch deletes (R-166), so the operator deletes from the proven list.

## R-202 (2026-12-18 17:30Z) — THE OPERATOR's TEST PASSES ("2.5.0 passes"); the hand-over; the probe's two findings ruled OUT
- HANDED OVER at their word ("Yes, hand me the zip and PowerShell steps now", ~16:25Z) while CI on 419c1e0 was running:
  session20/test-build/LODESTAR-2.5.0.zip (sha256 5fc11513…a9ec4; LODESTAR.pyz 4f34c4f2…5cf1b = the frozen archive), fetched
  by their PowerShell from raw.githubusercontent at commit 26a9ba58 (the lead downloaded it back: 200, 16,435,907 B, same hash).
- THEIR RESULT (verbatim, ~17:20Z): "I ran the PowerShell commands you gave me and everything loaded fine if that is what you
  were asking. The program did have the known issues you already stated." Asked for an explicit pass / fail with the two
  known issues counted as accepted, they typed: "2.5.0 passes" (~17:28Z). THE MERGE GATE'S FIRST HALF IS MET.
  NOT said by them: whether the Desktop icon shows the compass on Windows; their own file with Text4 / Flag13 beyond "loaded
  fine" — recorded as not reported, not as verified.
- DELIVERY-PROBE's two pre-existing findings: OUT of 2.5.0, DISCLOSED (README, ADR-0570 / 0571 / 0575): (1) a data date typed
  digit by digit commits a wrong date (in the released 2.4.0 too, measured) — the operator's next-build request item 6;
  (2) a list cell's year 0002-0099 drawn with an m/d/yy label that reads like 20yy; "3/28/0026" read as 2026 (2.4.0: one
  spelling measured by WP4, two UNVERIFIED — the lead's "both also in 2.4.0" to the operator was corrected to them).
- Package version 1.0.321 at WP-6; the build folder stays; questions 1-3 on their defaults (the next build moves added
  fields to Excel only, which removes the day from bar labels).
- WP-3 (Sonnet), WP-4 (Opus), WP-5 (Opus) returned (tests 26 files, floor 456 -> 485; four user documents; ADR-0569 … 0575 +
  three amendments); applied locally as 323e2c1, src untouched (pyz --check current, 4f34c4f2). Three Opus verifiers, then
  WP-6 (state docs, version): wf_ef7817a8-71a. Nothing of it is pushed while CI on 419c1e0 runs.
- THE OPERATOR's NEXT-BUILD REQUEST (13 items) and their answers to the lead's seven questions: session20/NEXT-BUILD-REQUEST.md.
  They defer the plan and the session boundaries to the lead, and ask for VERY CLEAR instructions (when to close this
  session, when to open the next, its model and effort).

## R-203 (2026-12-18 19:00Z) — the close-out verified (three Opus verifiers) and assembled; what stays; the final head
- WP3-RV: WP-3 holds, 0 PRODUCT; 84 removed lines read one by one (re-pins kept, renames, harness fixes, texts); 41 mutants
  red by name; CI's own command over the four print modules: 485 passed, 0 skipped = ci.yml's floor = MIN_PASSED; the 83
  new browser witnesses green 5 runs in a row; two test-only fixes of its own. Whole runs on the close-out tree:
  tests/lodestar 3,024 passed; guards + desktop + installer 598 passed, 2 skipped.
- WP4-V: every sentence WP-4 added re-derived on the frozen archive and the released 2.1.0 / 2.2.2 / 2.4.0; five false or
  overreaching sentences fixed; the two known issues ADDED to the README's "Limits of 2.5" with their workarounds. It also
  SETTLED R-202's unverified clause: the released 2.4.0 reads the ISO and "Mar 28 0026" years as year 26 with "3/28/26"
  labels, exactly as 2.5 (the lead updated ADR-0570 limit 14, ADR-0575 §7 and HANDOFF's sentence to the measurement).
  MEASURED, and now said in the README: another OS user on the same computer can read the state, download the deck,
  switch the marking and stop LODESTAR over loopback (a cross-site form is refused, 403) — OLD-2's class, DISCLOSED,
  follow-up.
- WP5-V: over 150 figures traced to their RETURNs; the floor 456 -> 485, one unsourced figure, two mis-credited rows and
  the sentences WP-4 made stale corrected; R-202 applied; the lead's own errors stated plainly; no ADR claims CI's final
  word, the operator's result or the merge.
- WP6: HANDOFF rotated (the 2026-12-17 section moved verbatim to the archive's top; the new one names ADR-0575, 1.0.321, the
  next-session card: Opus 5.5, effort high, PLAN MODE, the four efficiency rules); SESSION-LOG; 11 LESSONS entries;
  NEXT-SESSION-PROMPT's line; pyproject 1.0.321. The lead's typo in R-202 (the pyz hash's tail) corrected: …5cf1b.
- RULED: CONTRACT.md, STAGE-RULES.md, NEXT-SESSION.md and NEW-SESSION-PROMPT.md in the build folder STAY (ADR-0575 cites
  CONTRACT.md by line; CONTRACT's own "deleted at close-out" line is superseded by this ruling). DELIVERY-PROBE's TEXT 3
  (the stopped page names launchers the zip does not hold) and its notes 7 / 8: follow-up list (ADR-0575 §7).
- THE FINAL HEAD (local): 419c1e0's src and LODESTAR.pyz UNCHANGED (sha256 4f34c4f2…5cf1b re-read after the rebuild);
  wheel + nine installers regenerated at 1.0.321, 9 of 9 pin 163d1942. Then: the local gate, the push, CI, an independent
  review, the merge (the operator's "2.5.0 passes" is on record, R-202).

## R-204 (2026-12-18 19:20Z) — CI on the FROZEN program 12 / 12; the final head's gate; REVIEW-A approves with notes; the push
- CI on 419c1e0 (the archive the operator tested, sha256 4f34c4f2…5cf1b): 12 of 12 success, read off the check-runs API at
  18:56Z (test 3.11 took about 3 h 20 min).
- The final head's local gate (statics; guards, installer, desktop, state docs, standing rules, tests/audit, the pyz + py310
  + version pins, the four print-marking modules): statics clean, 1,213 passed, 2 skipped, 103 xfailed. With WP3-RV's whole
  runs on the same tests + docs (tests/lodestar 3,024 passed; guards + desktop + installer 598 passed).
- REVIEW-A (Opus, independent, its own clone): APPROVE-WITH-NOTES, nothing blocking: 0 commits behind main (16368b22),
  merge-tree clean; HANDOFF true to the tree on every point checked; no placeholder left; ADRs 0569-0575 unique; the archive
  == a fresh build (a mutant turns --check red) and == the hand-over zip's; nine installers embed the 1.0.321 wheel and pin
  163d1942; the CI CUI guard clean over the PR's diff and its self-test refuses a .mpp. Its four TEXT notes fixed by the lead
  (HANDOFF's card wording — PLAN MODE is the operator's order, the model and effort the lead's choice; "each read by a
  verifier"; the rulings' range; a comment ending mid-sentence). ITS WARNING, kept for the next lead: the lead's brief gave a
  copy command (`git ls-files -z | xargs -0 tar …`) that copies 2,000 of 3,891 files — use `tar --null -T -`.
  Kept as they are: the two superseded test builds under wip/notes (session16 / session17; housekeeping after the merge).
- BEFORE THE MERGE (the lead): CI 12 / 12 on the pushed final head; REVIEW-B's (Fable) verdict; the PR's title and body
  replaced (the body is false today: "still reports 2.4.0", "deleted at close-out", "NOT in it yet"); marked ready; squash.

## R-205 (2026-12-18 19:30Z) — REVIEW-B (FABLE, the shipped archive): APPROVE-WITH-NOTES, nothing blocking; one README clause
- On 3.13 and 3.10: every sheet of 78 print PDFs marked top and bottom; 36 exports marked; every browser request to
  127.0.0.1, the server made no outside connection, stderr 0 bytes; its own ElementTree reader agrees with the slide, the
  record and the Excel export on every start, finish, percent, done part, delta and data date (22, 112 and 25 tasks); both
  known issues behave as the README says; 41 hostile submissions: HTTP 200, fixed words, the session unchanged.
- N1 RULED FIX (documents true before a merge; a README clause, no src): the year limit was narrower than the behaviour
  (the year 0226 is labelled "3/28/26" too) — the README's bullet now says "a year before 1000", with what was and was not
  tried on 2.4. The push restarts CI on the final head (about 15 minutes of the run lost).
- N2 (an in-progress task with no Stop date drawn unshaded, no word) and the rest: the next plan (NEXT-BUILD-REQUEST.md,
  "the lead's additions"). Print evidence is headless Chromium (plus PRT-V's headed runs): a human's Ctrl+P in Edge is the
  operator's own test.
