# NEXT SESSION CARD (ADR-0564 decision 3) — pick these BEFORE you start the session
- MODEL: Opus 5.5 as the lead. FABLE IS SPENT until 2026-12-17 05:00Z (hit 2026-12-11 13:01Z): every agent Opus (Sonnet for
  chores) until then; ADR-0564's Fable verifier is then said in each ADR as not met. EFFORT high. Ultracode ON.
- FIRST: read `get_session` (max_tokens; ADR-0567's repo entry gave 1,000,000 on 2026-12-10 — settled).

# STATE AT 2026-12-11 14:31Z (A182's hand-off) — THIS FILE WINS over session15's
$B below = the old container's `/tmp/claude-0/s/194192913051/scratchpad/build` (scratch: gone with it). READ, in this order: this file · `session16/LEAD-RULINGS-A182.md` WHOLE (R-101 … ; it wins over every brief) · `session16/S16-lead.md`
from its last entry up. Everything is testimony; the tree and the API are the truth.

## Where each piece is
- **#738** (`claude/nice-fermi-vwsjau`; never build in the main checkout). Head 2cd680cd carries: lanes S + X (c0ecd6b2), the CI test
  fix (89e791a6, 10b88528), **C' (22614e19: a stopped task is drawn unshaded; the reader's calendar allowlist)**, and the early
  TEST build under `session16/test-build/` (R-130). CI #2236 on 10b88528: SUCCESS; installer-smoke #947 / #948 on 22614e19 /
  2cd680cd: success; CI #2239 on 2cd680cd was IN PROGRESS at the time above — READ IT FIRST.
- **THE OPERATOR RAN THE TEST BUILD** (R-131): the browser opened by itself (Windows opener: settled); Chrome kept its translate
  menu item but did NOT translate the page (opt-out holds). Their exported deck showed ALL EIGHT bars shaded; OPFILE2 (R-132)
  proved the TEST archive itself unshades the four on their file, and reproduced their deck only with an OLD converter (no
  TimephasedData): the test build was handed WITHOUT an `mpxj` folder and the bridge fell back to an older POLARIS install's
  converter — CONFIRMED on their machine by R-135: the bridge found AppData\\Local\\ScheduleForensics\\tools\\mpxj, the JULY 2026
  converter (sha256 1A2C05DC…, no work blocks); their JAVA_HOME is Java 11 (check what the current converter needs first). OWED FIRST: (1) the LAW 2 hole R-132 names — C' must never shade
  silently because the CONVERTER gave no work records (design by measurement: refuse a converter too old by name, or withhold
  and say so; attack; build; two verifiers); (2) a TEST bundle WITH its mpxj folder (zip at a pushed commit, sha256), handed
  again; ask again: the four bars on their file, and real PowerPoint.
- **POLARIS print hotfix** (worktree `$B/wt/HOT` at main a6e81648, all edits uncommitted there and in
  `session16/wip/HOT-*.patch`; the PR goes from `claude/gallant-carson-8qzjsc`): base.css (H Z B T U R G F), chartframe.js (exit
  fullscreen), printguard.js (scroll to top, R-125; clear the selection, R-128), the two print modules, the wiring guard, the
  `print-marking` CI job in `check`'s needs, session-close §8. HOT-V2 (Opus — Fable died) found S1 + six guard survivors ->
  R-128 -> HOT-FIX2 -> HOT-RV2 PASS: BOTH LOOPS CLOSED (R-136; one TEXT left, X-rv2-1). OWED NOW: close-out on the hotfix branch — version 1.0.319, the wheel + nine
  installers, ADR-0568 (+ dated amendments to ADR-0565 / 0566; Q7's disclosed list in its corrected words; rule Z's cost; CI
  simulation vs the headed dialog; Chromium 158 only; the second verifier ran on Opus), HANDOFF / SESSION-LOG /
  LESSONS-LEARNED (lessons: list GOOD inputs not bad ones — R-114; a test of PATH contents is a test of the machine — R-120;
  "page.pdf shows it" is a claim about page.pdf; the lead's own wording slips — R-123), the trial merge into #738's head
  printed (R-104), a draft PR, CI green, an independent review, then the lead merges (ADR-0564); #738 then merges main.
  Until it ships the operator prints POLARIS with: Margins "Default", Size 100 %, no full screen, scrolled to the TOP, never
  "Selection only".
- NOT STARTED: lane P (LODESTAR print sheets + guard: `session15/lanep/DESIGN-P-v2.md`, R-100 — after C' is in; it must now also
  take the hotfix's lessons: scroll offset, fullscreen, Size), lane R (E-08-F2 encoding refusal, E-11-F1/F2 Compare labels and
  day length, E-20-F1, plus R-110's D1 / D2 / H1 / N3), DD (data date from the file: `session15/dd/DESIGN-DD-v2.md`, R-88),
  the TEETH / TEXT backlog (stage E's costed list + every verifier's backlog notes), then stage F (R-48).
- NAMED LIMITS for stage F's ADR / README (R-121 N1-N3, R-102, R-110 X1 / P1 / H2, R-122/125 words if any part ships disclosed).

## The operator
- Their answers this session: Fable 86 %; the .mpp uploaded 2026-12-11 ~11:59Z (re-save, same counts); "Do whatever you
  recommend" on lowering the marking -> never (R-105). Workarounds told: POLARIS print with Margins "Default", Size 100 %,
  leave full screen, scroll to the TOP before printing — until the hotfix ships.
- Talk to them: open with "YOU DO:", times in ET, numbered yes / no questions with a default, never a tap dialog.

## Environment (this container, 2026-12-10/11)
- `pip install -e '.[dev,browser]'`, `pip install 'playwright==1.63.0'`, `uv python install 3.10`, `pip install build` (for the wheel).
- The lane-chain script (`session16/briefs/lane-chain-s16-*.js`) and the hotfix script take the lead's rulings as args
  (fix1Ruled, rv1Ruled, rv1More, ruledV2, fix2Ruled, fix2More; builderRuled, v1Ruled, rv1Ruled, rv1bRuled): a resume with the
  SAME args replays every finished agent from cache. A NEW container cannot resume them: re-make the worktrees from the patches
  and launch fresh chains for what is left.
- CI runner != this container: a test whose verdict depends on the machine's PATH folders is a test of the machine (R-120).
