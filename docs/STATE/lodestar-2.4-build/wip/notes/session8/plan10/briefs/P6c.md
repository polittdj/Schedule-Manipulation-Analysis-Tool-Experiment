# Brief P6c — PRINT of n slides (a redesign of the print CSS) and the stacked page's CSS (PLAN 10; P6 SPLIT by [P10B-09]; REVISED [P10B-03]; browser)

Your id: `P6c`. Group G8, ALONE; after G7 (P6b, D2p) is carried in. Read `$B/plan10/briefs/_COMMON-10.txt` (part of this brief) WHOLE
first; then `docs/DESIGN-SYSTEM.md`. Design: `$B/plan10/PLAN-10.md` b.8. Never end your turn on a run; ONE browser at a time.

## You OWN
`src/schedule_forensics/web/static/lodestar_studio.css`; `tests/lodestar/test_lodestar_studio_browser.py` (D2p owned it in G7 — you
own it now); NEW `tests/lodestar/test_lodestar_slides_print.py`.

## IN (anchors by name, READ by P10-revise: `@media print` — `body.ls-app .ls-root{position:fixed;inset:0;height:auto;overflow:hidden}`,
## `.ls-print-zone{position:fixed;inset:0;display:grid!important;…}`, `.ls-print-zone #lsSlide svg{…}`, `@page`; the tests
## `test_print_is_the_slide_alone_marked_on_white_on_one_sheet` (one `.ls-print-zone`, `{"Letter": 1, "A4": 1}`),
## `test_mutation_a_frame_left_in_the_print_flow_prints_two_sheets` (it pins `.ls-root{position:static}` as a DEFECT),
## `test_full_screen_opens_and_closes` (`#lsFullBox svg` count == 1); P6b's host class)
1. THIS IS A REDESIGN, NOT A LINE (the attack `build` rendered it: `$B/scratch/P10-build/probes/print_stack.py` — 3 cloned
   `.ls-print-zone` blocks with `break-after:page` printed `Pages: 1` under today's fixed print CSS (the blocks overlaid), and `Pages: 4`
   with items 0/1/14/0 when the root was forced static; NOT re-rendered by P10-revise). Today's print takes ONE fixed sheet out of the
   flow; n slides need n sheets in the flow, each the slide alone, marked, on white, the frame never printed. Design it; one slide must
   still print ONE sheet on Letter and A4.
2. The three tests above are pins of the ONE-sheet design: re-pin each BY NAME for the reason "rulings 23/26: n slides print n
   sheets" — the one-slide case keeps `{"Letter": 1, "A4": 1}`; the mutation test keeps a mutant that puts the FRAME back in the flow
   and is red by name (choose the mutant that is a defect under the new design — never a deleted test).
3. The stacked page's CSS: the hosts, their captions, the full-screen box with n slides — tokens only (DESIGN-SYSTEM), every view.

## OUT
The script (P6b), the model (P6a), every per-item drawing (D2p's CSS classes in this file are carried in — do not change them).

## Red first (`test_lodestar_slides_print.py`)
- A 180-row Excel list → print media → `page.pdf()` on Letter and A4 → 3 pages each; `pdftotext` of each page = that slide's item texts
  (and no frame text); a 4-row list → 1 page (today's). MUTANT: the frame back in the flow → red by name.
- RENDERS (LOOK at most 2): the print preview of 3 slides; full screen of 3 slides. Write what you saw.
- Tripwire: `tests/reports/test_record_2_2.py`.

## Gate
Your files (one browser file at a time); `test_record_2_2.py`; `tests/lodestar/test_lodestar_page_hygiene.py` (every CSS variable
defined); `test_lodestar_slides_browser.py` (P6b's, green); ruff, format. REBUILD NEEDED.
