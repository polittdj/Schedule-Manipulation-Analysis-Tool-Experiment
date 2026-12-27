# Brief Pe — THE DECK RENDER JUDGE: one deck, three painters, every page; LAW 1 on every page; the real-file look (group G5, beside D2e)

Your id: `Pe`. Group G5: AFTER G4 (Pb) is carried in; beside D2e (which owns `web/lodestar_studio.py`,
`tests/reports/test_onepager_painters_render.py`, its NEW `test_lodestar_progress_page.py` and the archive) — no file shared. Your
worktree `$B/wt/Pe` at G4's carried-in head. Read `$B/planP/briefs/_COMMON-P.txt` WHOLE (part of this brief), then `$B/planP/P-PLAN.md`
b.5-b.7, (d), (f), (g).

## You OWN (NEW, tests only)
`tests/reports/test_onepager_deck_render.py`, `tests/lodestar/test_lodestar_deck_page.py`.

## IN — anchors by name
`tests/reports/test_onepager_painters_render.py` (its way of rendering the five painters of ONE layout — read; reuse its helpers by
import, never edit); `tests/reports/page_space_painters.py` (`SVG_TEXTS`, `dom_scene`); `deck_oracle.judge`; Pa's `onepager_deck`,
`deck_json`; Px's `deck_pptx`, `deck_pdf`; Pb's `#lsPager`, `.ls-print-page`, `/api/state` `pages`.

## What you build
1. `test_onepager_deck_render.py`: for a K = 2 Timeline and a K = 2 Compare deck (the schedule family's over-full cases) and a K = 1
   list: LODESTAR's browser painter per page (through the studio's pager), the .pptx (rendered as the painters-render test renders a
   slide) and the PDF — per page: the same texts as the page's layout (`dom_scene` problems `[]`), the same item set per page across
   the three, `deck_oracle.judge` `[]` on the deck. LAW 1 — the lead's model checks this: every page of the three carries the marking
   (top and bottom) and the source line; the unselected sentinel appears nowhere (H's baseline: P-truth t9 [PT-09]). The printed
   studio gives K sheets (count `page.pdf()`'s pages, never the DOM [PB-03]); a continued swimlane's .pptx alt text holds the bare
   name [PT-02]; the subtitle and the headline name the deck's swimlane count on every page [PT-03].
2. `test_lodestar_deck_page.py`: the studio page end to end over the HTTP server (a port outside 8797-8813 and 47931): load the
   over-full schedule family case, read `/api/state`, export .pptx/.pdf/.xlsx through the routes, restore the .pptx — the same deck.
3. THE LOOK (the operator's question U7; at ruling 28's 5.0-pt floor [PB-01] L1 and L2 Event/Handoff both paginate): render the real L2 Event/Handoff deck (probe only, the MSPDI already made at `$B/scratch/P-plan/x/L2.xml`, never in a test) with 4 extras in Dark and print; LOOK at page 1 and page 2 and say in one line each whether a
   reader can tell there is a second page and where a split swimlane continues.

## Red first
Each test SEEN red in a scratch copy where (a) the .pptx drops slide 2, (b) the PDF's page 2 lacks its marking, (c) the studio's
print container holds page 1 only — three runs, each red by name.

## Pins that move
None (new tests only).

## MUST HOLD
`test_onepager_painters_render.py` (D2e's, one run), `test_onepager_deck.py`, `test_onepager_deck_layout.py`,
`test_onepager_deck_exports.py`, the two Pb files, `test_record_2_2.py`.

## Mutants
The three red-first scratch copies above (they are the cap).

## Gate
The common gate; your two files; the must-hold list. No src change.

## Return
The common block, plus: the two LOOK lines, the per-page LAW 1 lines, the three red-first summary lines.
