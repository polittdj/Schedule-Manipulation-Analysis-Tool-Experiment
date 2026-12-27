# Pb-fix-v1 notes — started 15:47Z 2026-12-07
- wt/Pb HEAD d20f393d OK; 9 M + 2 ?? (Pb's). No predecessor notes.
- Read: COMMON-R3, rulings A178/A177/A176, brief Pb, ATK-Pb/Pq/critic, Pb.md, Pb-RETURN, Pb-v1.md, Pb-v1-RETURN.
- Defects D1..D5 (Pb-v1). Plan: tighten/add tests in tests/lodestar/test_lodestar_deck_browser.py only (Pb-owned NEW file); D5 = Pb-RETURN.md record.
- 15:49Z scratch copy /tmp/claude-0/s/140378229121/scratchpad/build/scratch/Pb-fix-v1/b = tar of wt (src tests tools pyproject lodestar), diff -rq clean (COPY-OK).
- Anchors read in wt JS: view.at resets at act() (example/clear/swap), upload(), loadPage(), apply() page change; pager() clamps only when pages() exist; previewToday uses pageOf(res.data); keydown guard 'pages() && !mod && !ev.altKey && !ev.shiftKey && !view.tour && !view.demo'; printPages returns when pages() null.
- PLAN (QC-3): D1 new test test_a_new_page_or_a_new_list_starts_at_slide_1 (tab both ways, swap, compare clear+Undo, compare example+Undo, upload, timeline clear+Undo, example+Undo) — example/clear leave K<=1 so the reset is made visible by Undo bringing the deck back (Undo keeps view.at). D2 tighten test_the_preview_paints_the_page_shown (DD x1 == preview pages[1].today_x != state's). D3 Control/Meta+ArrowRight in test_the_pager_walks_the_deck. D4 new test test_the_keys_do_not_page_while_the_tour_or_a_demo_runs (+ control: after Escape the arrow pages). D5 Pb-RETURN UNVERIFIED line, after a probe (delay /api/state at boot, beforeprint -> 0 sheets).
- Mutants: verifier's Ma, Mb2, Mc, Md (re-used by name) + my own (<=3): Ma_act_only, Ma_upload_only, Mc_demo_only.
- Assumptions to attack: A1 Undo after example/clear restores the K3 deck (probe by running the test on wt); A2 swap of the identical cap pair keeps K>=2; A3 the demo 'links' leaves view.demo set long enough to press a key; A4 preview p2 today_x != state p2 today_x after scrub -20.
- 15:50Z wt: 4 changed/new tests "3 passed" + D1 first run failed on my selector (#lsMain has no compare example form: it is in the rail) -> ':visible' selector; D1 "1 passed in 9.86s". A1/A2 SURVIVED (Undo after clear/example brings K3 back; swap keeps K3).
- 15:51-15:53Z MUTANTS (scratch b, probes/mutate.py, restored True each; whole deck_browser file):
  Ma_at_never_reset: "1 failed, 12 passed" FAILED test_a_new_page_or_a_new_list_starts_at_slide_1 ('the Timeline -> the Compare page', 'Slide 3 of 3')
  Ma_act_only (mine): same test ('swap', 'Slide 3 of 3'); Ma_upload_only (mine): ('upload', 'Slide 3 of 3')
  Mb2: FAILED test_the_preview_paints_the_page_shown ('773.1920529801324', 805.3333333333334, 773.1920529801324)
  Mc: FAILED test_the_keys_do_not_page_while_the_tour_or_a_demo_runs "ArrowRight paged the deck during the tour" 'Slide 2 of 3'
  Mc_demo_only (mine): same test "…during a demo" 'Slide 2 of 3'
  Md: FAILED test_the_pager_walks_the_deck "Control+ArrowRight paged the deck" 'Slide 3 of 3'
- next: test-variant probes (same mutants, steps removed) to show the clear/example and Meta assertions have teeth of their own; D5 boot-print probe.
- 15:54Z test-variant probes (scratch b only; test files test_fixv_*.py, never in wt), same mutants:
  Ma_act_only on D1 minus swap -> "AssertionError: clear (Compare)"; minus clear(C) -> "the example pair"; minus example(C) -> "clear (Timeline)"; minus clear(T) -> "the example list". Md on pager walk minus the Control press -> "Meta+ArrowRight paged the deck". Every sub-assertion has teeth.
- D5 probe test_fixv_bootprint.py (b, /api/state route held at boot, cap130 K3): "S.pages undefined sheets 0 ls-paged False", page.pdf Letter 1 sheet; after landing "K 3 sheets 3", pdf 3. (S.pages is ABSENT — the boot block pops it — not null as the defect text says; same consequence.)
  Pb-RETURN.md: grep "first instant|own menu" before -> rc 1 (no match); after -> line 19. Words 289 -> 304 (the builder's own return was already 289).
- wt: deck_browser "13 passed in 21.79s"; deck_studio "13 passed in 81.05s"; ruff "All checks passed!"; format "1974 files already formatted"; mypy "no issues found in 195 source files"; bandit exit 0; node --check exit 0 (JS untouched). wt test file cmp == mutant copy's.
- No src change -> no must-hold beyond the stage's own files reached; no pyz member touched by me.
- DONE. No process running.
