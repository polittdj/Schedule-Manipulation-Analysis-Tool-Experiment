# RS-FIX1 (Opus 5.5) — tests only, tests/lodestar/test_lodestar_restored_shading.py
Added: test_each_page_says_it_only_for_the_document_it_draws (V6, both directions); test_a_setting_made_after_a_restore_keeps_the_sentence x8 (V7 window / empty window, V11 data date, title; timeline+compare).
Mutants re-created from RS-V1's descriptions in a copy (scratch/RS-FIX1/m): V6 (restored on either doc) red: only_for_the_document; V7 (hidden when onepager_window set) red: [timeline-window],[timeline-window-empty]; V11 (hidden when onepager_today set) red: [timeline-data-date],[compare-data-date]. Green on T. Compare-window variant of V7 not re-run (compare-window case is in the test).
Gate: file 57 passed; ruff check/format clean. No src edit, no existing assert changed.
