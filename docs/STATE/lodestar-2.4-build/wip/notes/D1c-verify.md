# D1c-verify — independent verification of the D1c fixes (notes, written as I go)

Started 2026-12-02 06:26Z (date -u). No predecessor (agent_tail: only my own transcript).
Checkout under test: worktree scratchpad/wt-dates (branch wip/dates-2-4). Pristine: scratchpad/wt-pristine.
I edit NO repository file. Probes and reproducers live under scratchpad/build/D1c-verify/.

## Plan (claims to refute)
1. Ruling 5 / G2: no fallback label inside a bar; each beside (right first, then left) or own line; both dates in it.
2. No name nearer another item's shape than its own: PDF, deck, browser; shipped faces and Arial.
3. G19: >= 4.5:1 for every inside text on every hue x view, colours as actually painted.
4. G20: switch off == main, geometry AND fills, all eight views/themes and exports.
5. Operator ask #1 on a fresh sample of 20 slides.
6. The four tests the attack found red now pass, for a reason (open each).

## Steps done
(none yet)
- 06:28Z [done] start hashes (build/D1c-verify/hashes-start.txt, 37 files) == the fixers' final hashes (onepager
  cdd3368d, compare 79ac8474, pptx b9bed81a, pdf 6f6ccd5a, 3 JS + 4 CSS as D1c-paint lists); oracle d1c41631 and
  page_space_painters 56e92805 UNCHANGED since the attack's start (the 0-fault verdicts are not a loosened oracle).
- 06:29Z [done] my own src-off = wt-dates/src with the ONE line DATE_RUNS = False (build/D1c-verify/src-off; diff -rq
  names only onepager.py). No other module binds the switch by value (grep: onepager_common reads _layout.DATE_RUNS at
  call time; compare reads date_runs_on(); pptx/pdf read lay.date_runs).
- 06:31Z [done] FRESH SAMPLE scripts/vsample.py, seed "D1c-verify-2026-12-02", 10 Timeline + 10 Compare, excluding the
  attack's and D1c-paint's 40+40: timeline 032 076 087 091 096 098 139 203 212 225; compare 042 063 086 222 242 251 265
  273 300 306(template). Built ON (wt-dates), OFF (src-off), PRISTINE (wt-pristine), through the export actions.
  G20 exports: 40 files (deck + PDF) OFF == PRISTINE byte for byte: 0 differ; CONTROL ON: 40 of 40 differ.
  G20 layouts: OFF == PRISTINE once exactly the 11 ADDED_2_4 keys are stripped (date_runs + 10 item keys): 0 differ;
  the OFF layouts add exactly those 11 keys, carry no run, date_runs False; CONTROL ON: 20 of 20 differ.
- 06:32Z [done] the ATTACK'S OWN checkers on my fresh sample (ON): pdfcheck.py -> 482 bars with runs, 40 G2, 363
  milestones, 5 REMOVED with runs, 142 inside / 822 outside runs, PROBLEMS 0, inside-run min ratio 4.79, BELOW 4.5 [];
  pptxcheck.py -> same counts, PROBLEMS 0, spill 0, BELOW 4.5 []. (Their G19 check covers the date RUNS only; the
  inside NAME and the G2 label's placement are judged by my population script next.)
(stamps above corrected to date -u at 06:33Z; from here every stamp is read from date -u)
