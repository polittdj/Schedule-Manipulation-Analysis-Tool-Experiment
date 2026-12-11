# NEXT SESSION CARD (ADR-0564 decision 3) — pick these BEFORE you start the session
- MODEL: Opus 5.5 as the lead (the operator's Fable week was at 86 % on 2026-12-10 evening and resets 2026-12-17 05:00Z; ASK them
  for the number). EFFORT high. Ultracode ON. Fable only for a LAW 1 / NUMBERS second verifier, Opus fallback in the script.
- FIRST: read `get_session` (max_tokens; ADR-0567's repo entry gave 1,000,000 on 2026-12-10 — settled).

# STATE AT 2026-12-11 12:29Z (A182's hand-off, DRAFT kept current; the last block written wins) — THIS FILE WINS over session15's
$B below = the old container's `/tmp/claude-0/s/194192913051/scratchpad/build` (scratch: gone with it). READ, in this order: this file · `session16/LEAD-RULINGS-A182.md` WHOLE (R-101 … ; it wins over every brief) · `session16/S16-lead.md`
from its last entry up. Everything is testimony; the tree and the API are the truth.

## Where each piece is
- **#738** (`claude/nice-fermi-vwsjau`, worktree convention: never build in the main checkout). Head carries lanes S + X (c0ecd6b2:
  server doors, start-up PATH rule, restore never lowers the marking (operator's R-105), absent / unreadable marking = CUI, the
  workbook header follows the marking) + the CI test fix (89e791a6, 10b88528). CI #2236 on 10b88528: SUCCESS. LODESTAR.pyz
  rebuilt (da5aeb8b…), wheel 1.0.318 and nine installers regenerated (SF_MPXJ_REF=163d1942…; `pip install build` needed).
- **C' — a stopped task is unshaded** (worktree `$B/wt/SPL` at e0a0c215 + staged/unstaged work; patches in `session16/wip/SPL-*.patch`):
  loop 1 closed after R-99/102/109/111/114/117 (an ALLOWLIST of calendar shapes, ONE validated traversal); the Fable second
  verifier found F1 (year 9999 raise) and F2 (overlapping exceptions) -> R-121, R-123 (worded too wide: the lead's error),
  R-124 (FORM B: two DIFFERENT exception entries over one date -> not allowed; census 0 committed tasks moved). Fixer 2 DONE.
  RV2 (Opus) was RUNNING at the time above. OWED: RV2's verdict -> carry C' into #738 (three-way with lodestar_studio.py: lane X
  changed its tour sentence, C' its notice function) -> rebuild the archive, regenerate the installers, gate, push, CI.
- **THE EARLY TEST BUILD (R-87)** — owed right after C' is carried in: `session15/briefs/mk_test_build.sh.txt` (a labelled archive
  "LODESTAR 2.5.0 TEST <date> <commit>" from a scratch copy), run on the OPERATOR'S FILE (R-126: `$B/scratch/operator/mpp/`,
  Text4 = swimlane, Flag13 = include; 6997, 5541, 5540, 5543 unshaded; 6530 / 6531 / 5542 / 6998 shaded), under Python 3.10 too,
  render and LOOK, then hand over as session 8 did (PowerShell one step at a time, a raw address at a pushed commit, SHA-256).
  Ask them to look at: the Desktop shortcut and the browser opening (Windows), real PowerPoint, Edge's print dialog, Chrome /
  Edge translate offer, MS Project's bars for 621 / 7376 (optional).
- **POLARIS print hotfix** (worktree `$B/wt/HOT` at main a6e81648; branch for the PR: `claude/gallant-carson-8qzjsc`):
  base.css rules H Z B T U R G + F (fullscreen), chartframe.js exit-fullscreen, printguard.js scroll-to-top on beforeprint (R-125:
  a page scrolled at print time lost its bottom line at Margins None), two print modules + `tests/guards/test_print_marking_ci_wiring.py`,
  a `print-marking` CI job in `check`'s needs (passed floor 202), session-close skill §8 = twelve / ten (lead's edit, R-118).
  HOT-RV1C (Opus) was RUNNING at the time above; then the SECOND verifier (Fable, Opus fallback) and its fix / re-verify.
  OWED AFTER: close-out on the hotfix branch — version 1.0.319, the wheel + nine installers, ADR-0568 (+ dated amendments to
  ADR-0565 / 0566; the disclosed limit Q7 in its corrected words; rule Z's cost: Size 90 % /standards column; CI simulation vs
  headed dialog; Chromium 158 only), HANDOFF / SESSION-LOG / LESSONS-LEARNED, the trial merge into #738's head printed (R-104),
  a draft PR, CI green, then the lead merges (ADR-0564) — and #738 merges main again afterwards.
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
