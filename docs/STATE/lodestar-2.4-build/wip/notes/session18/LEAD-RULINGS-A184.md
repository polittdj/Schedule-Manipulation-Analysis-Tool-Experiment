# LEAD-RULINGS-A184 — session 18 (lead A184, Opus 5.5, Ultracode on), 2026-12-12 UTC. Wins over every brief of this session.
(R-1 … R-162 of A176 … A183 stand except where this says otherwise. Times are UTC, from `date -u`.)

## R-163 (14:51Z) — session 18's ground: a NEW container; what was measured at its start
- `get_session`: model claude-opus-5-5, effort_level "max" (the card asked high: the session runs at max), ultracode ON,
  `context_usage.max_tokens` 1,000,000. FABLE IS SPENT until 2026-12-17 05:00Z (R-128 / R-137): every agent Opus 5.5
  (Sonnet for chores); ADR-0564's Fable verifier is NOT met on any step of this session — each ADR says so in words.
- `add_repo` (access "push") answered `already_present` (not refused). Push to #738's branch is proved only by the first push.
- MAIN = ad6bfebe (#759, ADR-0568, v1.0.319). #738 head 35bb85e (lane RS 2a9e2f7 + notes + LESSONS entries); its CI #2258
  (run 48984650213) IN PROGRESS at 14:51Z: cui-guard, print-marking, lodestar-3.10 x3 green; test 3.11 / 3.13, browser, floor
  running; installer-smoke #967 success. CI #2256 (16e742d) and #2257 (16b9496) were CANCELLED by later pushes, so #2258 is
  lane RS's FIRST full run. No push to #738 until it ends (a push cancels it).
- Open PRs besides #738: #748, #750, #751, #752, #753 (POLARIS, December 4-5; POLARIS is paused — R-142). None is touched.
- THE TREES: S = `/tmp/claude-0/s/670510468272/scratchpad`, B = `$S/build`, `wt/b738` = #738's head 35bb85e (detached).
  Every earlier session's scratch is GONE (new container).

## R-164 (14:52Z) — THE OPERATOR: delete the backup branch `claude/a183-backup` ("You delete it", typed ~14:50Z)
- MEASURED BEFORE DELETING (the card said "it mirrors the notes; it can be deleted once this card is read" — testimony): the
  backup (4531f06, 4 commits forked from daee665, NOT an ancestor of #738) changed 37 files; on #738's head 35bb85e 27 are
  byte-identical, 4 are strict supersets (only lines added on #738: LEAD-RULINGS-A183, S17-lead, lanes/JOIN.md, notes/CONV-V2.md),
  and SIX PIECES EXISTED ONLY ON THE BACKUP: notes/CONV-FIX2.md, CONV-FIX2-RETURN.md, CONV-RV2.md, CONV-RV2-RETURN.md (lane CONV's
  loop 2 — R-146 / R-147 cite them by name), wip/CONV-final.patch (90,861 bytes, text only, 7 src/test files), and lanes/CONV.md's
  21-line CARRY-IN section (the CONV-CR / CONV-OP briefs; #738's copy = the backup's minus those lines). The card's claim was FALSE
  for these six; deleting first would have destroyed them.
- RULED: the six are carried onto #738 byte for byte (blob hashes equal to the backup's), pushed after CI #2258 ends; the lead
  then re-runs the 37-file comparison against the PUSHED head (0 missing, 0 lines lost) and only then deletes the backup.

## R-165 (14:52Z) — THE OPERATOR: "Let me know when we have a newer build to replace it" (their Desktop LODESTAR shortcut)
- Their Desktop "LODESTAR" shortcut starts the SECOND TEST build (LODESTAR-2.5.0-TEST-CONV, R-158) until a newer one replaces it.
- OWED: when a newer build exists (the next TEST build carries lane RS, R-162; or the 2.5.0 release), the lead TELLS the operator
  in plain words, with the PowerShell steps, that it replaces the shortcut's build. Every hand-off carries this until done.

## R-166 (15:01Z) — the backup's six pieces are ON #738 (2345414, pushed [skip ci]); the branch delete is REFUSED by this session's proxy
- PUSHED 2345414 (notes only, 13 files, 0 outside the notes folder) with `[skip ci]` in the head commit: no run was created, so CI
  #2258 on 35bb85e (the same code) kept running (concurrency cancels only when a new run joins the group). Measured after the
  push: the run list shows #2258 in_progress and no run for 2345414. RULE FOR THIS BUILD: a notes-only push to #738 carries
  `[skip ci]` while a code run is in flight; every code push runs CI as before (workflow_dispatch is the fallback).
- PROVED on the PUSHED head before deleting: of the backup's 37 changed files, 33 identical, 4 strict supersets, 0 missing, 0 lines lost.
- DELETE REFUSED, three routes, measured: `git push origin --delete claude/a183-backup` twice ("unexpected disconnect while
  reading sideband packet"; ls-remote still lists 4531f06) and `gh api -X DELETE …/git/refs/heads/claude/a183-backup` (HTTP 403
  "Write access to this GitHub API path is not permitted through this proxy"). The operator deletes it in GitHub's Branches page
  (optional: it duplicates notes now on #738 and harms nothing).

## R-167 (16:19Z) — CI #2258 on 35bb85e (lane RS's FIRST full run): EVERY context GREEN
- Read through the API at 16:18:56Z: print marking, test 3.11, test 3.13, browser, floor, cui-guard, lodestar 3.10 x3, `check` —
  all success (check 16:18:36Z); installer-smoke #967 linux / windows success. #738's head 2345414 differs from 35bb85e ONLY under
  the notes folder (git diff outside it: 0 files), so lane RS (R-160 … R-162) is CI-green as carried. The head itself has no run
  ([skip ci], R-166): the next code push runs CI on its own head.

## R-168 (~16:20Z; first written "16:33Z" from memory, corrected from the clock-stamped launch at 16:21Z) — P-A2's STOP (N4, LAW 1 class on MAIN's LODESTAR 2.4.0 and on #738): RULED — no main hotfix; lane P closes it
- MEASURED by P-A2 (`$B/lanep/ATTACK-P2.md` N4): text selected in the studio (`#lsTakeaway`) + a real Ctrl+P -> the dialog offers
  "Selection only" -> ONE sheet, NO marking, blank but for Chrome's own header / footer ("Timeline — LODESTAR", the loopback URL,
  date, 1/1) — on T and on main ad6bfeb's LODESTAR "2.4.0". The prototype's served `printguard.js` clears the selection on
  `beforeprint`: the box is not offered and the whole print is marked.
- THE LEAD'S OWN CHECK of "no schedule content can reach it" (by reading T, QC-1's attempt to refute): the page title is
  `frame(label, …)` from the fixed `PAGES[page]` label (web/lodestar_studio.py) or a fixed page name (server.py's refusal page),
  and no LODESTAR script writes `document.title` (grep: 0) — so Chrome's header never carries a file or project name; the URL is
  a fixed path. In print only `.ls-print-zone` / `#lsPrintPages` are visible, and on screen every text node they hold is either
  `display:none` (`.ls-print-mark,.ls-print-source{display:none}`) or unselectable (`.lss{user-select:none}`), so a selection that
  reaches them must span the whole zone, strips included. That last step is the lead's READING, UNVERIFIED by execution: lane P's
  verifier runs Ctrl+A (select all) + "Selection only" on K = 1 and K = 3 (T and the build) and reads the paper.
- RULED: NO hotfix on main (content-free; R-100 Q5's class — the launch page's unmarked sheet is the same, already lane P's).
  Lane P closes N4 by serving `printguard.js` (R-100 Q3); its ADR names the selection that is not given back. N4's witness: the
  EVENT in CI (the selection empty inside `beforeprint`'s own evaluate, as ADR-0568's) + the paper in the headed battery.
  Operator: told plainly that LODESTAR 2.4.0's "Selection only" prints a blank unmarked sheet (no schedule text), fixed in 2.5.0.
- NOTE (times): P-A2's notes carried "15:25Z" while `date -u` read 15:08Z — a time not taken from the clock. P-F2 re-takes every
  time it writes from `date -u` and treats P-A2's times as testimony.
- P-A2's questions (a)-(f) (ATTACK-P2 §9) go to P-F2 to word in DESIGN-P-v3 §10 with their measured reasons.

## R-169 (~16:39Z; first written "16:58Z" from memory — later than the clock — corrected from the build launch at 16:40Z) — lane P: DESIGN-P-v3 RULED (Q-a … Q-j all YES); BUILD it — P1 + P2 by ONE builder, ONE verify loop
- Read by the lead WHOLE: `$B/lanep/DESIGN-P-v3.md` (P-F2) and ATTACK-P2's N4 / §9 (P-A2). What the lead attacked before ruling:
  every premise v3 builds on was RE-RUN by the folder (not carried), R-168's select-all case was EXECUTED (T: marked sheets, strips
  + source only; the build: box not offered, whole deck marked), N1 FELL in the safe direction (LODESTAR's document cannot
  scroll), and the one shape left open (scripting off + a PARTIAL selection -> one blank unmarked sheet) is measured content-free.
- Q-a YES (the ADR: the scroll block is a no-op for LODESTAR; loaded for the brand rule and the selection clear). Q-b YES (the
  POLARIS header comment untouched; LODESTAR's ADR says why). Q-c YES (W12 the event in CI + D7 / D8 the paper). Q-d YES (W4 =
  same words, same order, same K). Q-e YES (the joined reader; A6 200 % stays in the matrix). Q-f YES (the twin's K = 2 deck, a
  Java-gated P1 witness; a CI skip of it is a finding). Q-g YES, ADR AND README. Q-h YES (8b: an exact list naming printguard.js).
  Q-i YES (the README's Print sentence and limits are the operator's words to change; the hand-off marks them). Q-j YES (told
  now). R-100 Q2-Q12 stand.
- AMENDED SHAPE (the lead's, for cost with no loss of teeth): P1 and P2 are built by ONE builder in ONE worktree (P1 first, then
  P2, each witness seen RED on the untouched tree first), and verified as ONE unit. R-97: the README's Print sentence and limits
  ship IN the build (the patch's text, the operator's words marked); the lane's ADR is written at close-out with the others.
- ROUTING (ADR-0564; Fable spent until 2026-12-17 05:00Z): builder P-B Opus high; first verifier P-V1 Opus high; LAW 1 lane, so a
  SECOND verifier after loop 1 — Opus (Fable NOT met; the ADR says so in words). The lead rules V1's findings before any fix.
- P-V1 MUST, beside v3 §6-§8: the three mutants v3 left owed (mInkZone; the id-boosted and the layered hide copies removed one at
  a time under a hostile page rule), D1-D8 in the real dialog on the BUILT archive (built in a copy, served under python3.10 -I),
  R-168's select-all (D7), the scripting-off partial row (D8: still blank and unmarked = the disclosed limit, not a pass), an
  anti-weakening read of every moved pin (13 entries, 8b included), and the 3.10 py310 module.
- THE LEAD'S OWN SLIP, recorded (as R-120's and R-139's were): R-168 and R-169 were first stamped 16:33Z and 16:58Z from memory —
  the second LATER than the clock (date -u read 16:40:13Z after it was written). Corrected from the clock-stamped launches
  (16:21Z, 16:40Z) and the RETURN files' mtimes. From here every lead time is `date -u` in the same command that writes it.

## R-170 (16:41Z, from date -u) — THE OPERATOR: "1. No" — they do not print LODESTAR slides on postcard / 4 x 6 in paper at 200 %
- Asked (the lead's question, v3 §11 / R-100 Q8): "Do you ever print LODESTAR slides on very small paper (postcard or 4×6 cards)
  at 200% size? … Default if you don't answer: NO." Their answer, verbatim: "1. No".
- So R-100 Q8 stands as measured in DESIGN-P-v3 §4: A6 at 200 % with a Compare source at the names' cap (the bottom strip's second
  line cut, the top strip whole) is a README / ADR limit, not a build item. Nothing in lane P's build changes.

## R-171 (17:45Z, from date -u) — THE WEEKLY LIMIT WARNS: get_session rate_limit_info seven_day / "allowed_warning", resets 2026-12-17 05:00Z
- Read from get_session at ~17:44Z: rate_limit_info {rateLimitType seven_day, status allowed_warning, resetsAt 1797483600 =
  2026-12-17 05:00Z = Thu 00:00 ET} (the same instant Fable resets); context 440,934 of 1,000,000 (threshold 901,600); cost so far
  USD 133.83. On 2026-12-04 the same warning preceded the limit by ~2 h, and the limit killed every running agent mid-stage.
- The design round is DONE (lane R: DESIGN-R-v2 Q1-Q16, R-proto-v2.patch; DD: DESIGN-DD-v3, DD-v3.patch; lane P: v3 ruled, P-B
  building). Spent: design round 2.80 M subagent tokens (6 agents), P-F2 0.47 M.
- HELD until the operator answers (their meter shows the percentage; the session cannot see it): NO new fan-out. P-B (already
  running) continues; P-V1 follows it in the same chain. Lane R's and DD's builds wait. Every agent keeps notes on disk, so a
  limit hit loses only the agent's in-flight turn (resume after 2026-12-17 05:00Z).

## R-172 (17:57Z, from date -u) — THE OPERATOR: "1. 85%" (their weekly meter); the spend plan until the 2026-12-17 05:00Z reset
- Their answer to "What % does your weekly usage meter show?": "1. 85%". Question 2 (only lane P's builder + checker run; lanes R
  and DD held) was not answered: its default (YES) stands, as the question said.
- RULED (about 15 % left for 4.5 days): lane P's P-B and P-V1 finish (the chain already running); NO other agent starts this week
  unless the operator says so; lanes R and DD are built after the reset. The lead keeps its own turns few (a 440k context re-read
  per turn costs usage too). Everything of the design round is now COMMITTED under session18/ (lanep, R-design, dd, notes, the
  harness lanep/dlg2 without .pyc; 48 of 48 harness files, 15 agent notes) with a hand-off card (session18/NEXT-LEAD-PROMPT.md),
  so a limit hit or a lost container loses no design.
- AFTER P-V1: its diff and notes are saved (session18/wip/P-B*.patch) and pushed; the lead rules V1's findings; the fix loop and
  the second verifier wait for the reset unless the operator's meter allows.
