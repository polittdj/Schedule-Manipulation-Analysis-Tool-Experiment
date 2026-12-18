# Pb RETURN — PARTLY (R-32 STOPPED; all else BUILT) · wt/Pb @ d20f393d · notes/Pb.md

BUILT: studio models on the deck (`PageModel.deck` LAST; left-off notice gone; `_left_off_notices`/`_left_off_titled` + imports + TABLE line DELETED, R-30); headline/HUD `slides=K, lanes=deck_lanes` (R-27); link count = links drawn on no page (R-29); `deck_blob` → `/api/state`, `/api/preview` `pages/continued/more` LAST, null at K=1, HTML pops `pages`, boot fetch takes pages only (R-28); pager, keys (R-36), full screen, previews, `printPages` on beforeprint/printSlide; R-31 words ("every slide the page shows"; palette "Print every slide as PDF"; fine print "Print makes a page for each slide" — "one sheet" FELL to the sheet-word census).

STOPPED R-32: `model.prov` ≠ export source (q1: "SOURCE: long.xlsx · DATA DATE…" vs "Source: long.xlsx · 130 items · generated … by LODESTAR"); producer is local in onepager_actions.py. OWNS-CHANGE REQUESTED: web/onepager_actions.py (expose the source string). K=1 print pins unmoved.

RED→GREEN: deck_studio H "13 failed" → "13 passed"; deck_browser H "11 failed" → "11 passed"; re-pins surface_uid/card/page/words red on H, green (words 110). R-34: H's test on build "2 failed" [compare-dense|timeline-dense] → 76 passed.

PINS moved: surface_uid `test_rows_left_off_…` → `test_a_list_past_one_slide_is_drawn_on_every_slide_and_nothing_is_left_off`; card → `test_a_crowded_schedule_says_its_slides_in_tasks_and_leaves_none_off`; words `left-off-title`→`deck-sentence`, `panel-and-left-off`→`panel-and-deck-sentence`, census named set −size_notes/_timeline.draw, legend_chips_note `never:`.

MUTANTS (6; R-30's over cap 5): M1–M6 all red by name. M5 first SURVIVED (no Timeline doc.notes in sample) → hand-noted case added.

Tripwire 22 passed. Gate clean. REBUILD NEEDED: pyz 2, installer wheel 1.

NUMBERS: timeline-006 "38 … on 2 slides"/HUD 38; t3 "816 … 783 activities on 29 slides"; "1 of 3"; K=1 = H digest ×101; "Slide k of K"; sheets==K Letter/A4. LAW 1: sentinel nowhere (4 sinks, both kinds); strips every sheet; NO source line.

FINDING (perf): /api/swap SSI pair 5.95 s (H 2.36), --cov 14.8 s (H 6.99); deck K15 4.11 s. Test times only the form swap (0.09 s).

UNVERIFIED: 5 renders; R-28 print from the browser's own menu before boot /api/state lands (S.pages absent: no sheets; probe K3: 1).
