# Ps-v1 RETURN — FIX-NEEDED · 2026-12-07 19:02Z · wt/Ps @ 584fba9b (read and run only) · notes/Ps-v1.md · scratch/Ps-v1/

PRODUCT: nothing wrong found. Every R-42 item built; all six files R-42's; every line read.

LENS A (the line READ FROM THE EXPORT BYTES)
- 96 exports byte-identical H vs build: Polaris² pptx/xlsx, 6 sessions (multipart upload, marks-named, window; population K1, K2); LODESTAR pptx+pdf, 33 schedule cases (19 windowed, SSI K 29 / 30). Released-reader run NOT re-executed (identical bytes; tripwire "22 passed").
- Page word == the pptx's line, both kinds, K1 and K2; `timeline_source` / `compare_source` == every slide's line (33/33 pptx, 33/33 pdf); the clock in all, a data date in none.
- Five marks: chromium `dataset.source` == export line; census marks == plain.

LENS B
- Red on H by name: 12 of 13; `test_a_page_with_no_slide_carries_no_source_word` is green on H and in no Ps mutant's list — my V3 reds it.
- Census: H code + new TABLE "1 failed, 108 passed"; build + H TABLE "1 failed, 109 passed".
- Mutants (4): V1 K>=2 page without the word KILLED `[compare-2]`; V2 `"` unescaped KILLED `test_law_1…[timeline]`; V3 KILLED; **V4 SURVIVES**.

DEFECTS
1. `onepager_pdf` handing `timeline_source(st.onepager, …)` (whole list, not the window's view) survives | source "13 passed", record_2_2 "22 passed", deck_exports "30 passed", progress_layout "99 passed", lodestar_server "197 passed" + five more; windowed LODESTAR pdf: build "· 2 items ·", mutant "· 4 items ·" | tests only: the `lodestar` fixture carries a date window on BOTH slots leaving an item and a row out, typed counts by hand; `[render_onepager_deck_pdf]` red under V4, `[render_onepager_compare_deck_pdf]` under its twin (`compare_source(change_log_doc(st), …)`; not run: cap); module docstring made true.
2. (minor) `PAGE_GENERATOR`'s comment "LODESTAR's studio … hands the functions below its own name" | grep: callers only `onepager.py`, `onepager_compare.py`, `onepager_actions.py` | say what is true at this head (the studio is D2e's, R-43).

RE-RUN: guards 17 files green; browser 4 / 9 / 45; pyz 2 + installer 1 lockstep reds = REBUILD NEEDED. GATE: ruff, format, mypy (195), bandit clean.

FOR THE LEAD (H's, frozen): "· 1 items ·" on a one-item slide.
