# Pb-fix-v1 RETURN — FIXED (D1-D5) · wt/Pb @ d20f393d · notes/Pb-fix-v1.md · 2026-12-07 15:58Z

Only file changed in wt: tests/lodestar/test_lodestar_deck_browser.py (Pb's NEW file). No src change. D5: notes/Pb-RETURN.md.

D1 NEW test_a_new_page_or_a_new_list_starts_at_slide_1 (cap130 + cap pair, K 3 both): tab both ways, swap, upload → "Slide 1 of K" + painted == pages[0]; example/clear → no pager, view.at 0, then Undo → slide 1. Ma: "1 failed, 12 passed" ('the Timeline -> the Compare page', 'Slide 3 of 3'). Mine: Ma_act_only red ('swap'), Ma_upload_only red ('upload'); test variants minus earlier steps red at clear (Compare), example pair, clear (Timeline), example list.
D2 test_the_preview_paints_the_page_shown: DD x1 == /api/preview pages[1].today_x, and that differs from the state's. Mb2 red: ('773.1920529801324', 805.333…, 773.192…).
D3 test_the_pager_walks_the_deck: Control/Meta+ArrowRight. Md red "Control+ArrowRight paged the deck"; a variant without the Control press: red "Meta+ArrowRight…".
D4 NEW test_the_keys_do_not_page_while_the_tour_or_a_demo_runs (+ control: after Escape → "Slide 2 of 3"). Mc red "…during the tour"; mine Mc_demo_only red "…during a demo".
D5 probe (boot /api/state held, K 3): beforeprint → 0 sheets, page.pdf 1 sheet; after landing 3/3. S.pages is ABSENT (popped), not null: same effect. Recorded in Pb-RETURN.md UNVERIFIED (grep was no match, now line 19). That file is now 304 words (it was 289).

Mutants: 4 of the verifier's + 3 of mine, run in scratch/Pb-fix-v1/b, restored each time.
GREEN (wt): deck_browser "13 passed in 21.79s"; deck_studio "13 passed in 81.05s". ruff clean; format "1974 files already formatted"; mypy "no issues found in 195"; bandit 0; node --check 0.
REBUILD NEEDED: unchanged from Pb (I touched no archive member).
UNVERIFIED: a real browser's print-menu timing (probe is headless page.pdf).
Noted: R-39..R-41 appeared in LEAD-RULINGS-A178 mid-run; none touches D1-D5.
