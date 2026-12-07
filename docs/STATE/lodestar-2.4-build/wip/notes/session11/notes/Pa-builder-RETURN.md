# Pa-builder RETURN — STOPPED (build complete; three oracle conflicts need rulings) — $B/wt/Pa @ e3c2e81; notes $B/notes/Pa-builder.md
BUILT: DECK_FLOOR, DECK_LADDER (19 pairs), CONTINUED, ON_SLIDE_REASON, slide_of, slides_note, Deck, _Pager (fill/L-9/top-down size/one gutter), paginate, build_deck/build_compare_deck, deck_*; web onepager_deck/onepager_compare_deck (own slots), _deck_trial pair, slide_sentences(slides, lanes); trial wired; six skips deleted.
RED/GREEN: new test_onepager_deck_layout.py on HEAD copy `19 failed, 1 passed` (missing names; U1 passes) -> `19 passed`; TIME RED: 3.43-4.88 s > 3 s (not loosened).
STOP (P0/D2b rules): compare-264 slide_pair — two rows share (lane, 'Structures'); d.19 keys (lane, name). deck23 A26/A17/A28/A19 page_fault on K=1 pages byte-equal to the old slide (d.1 vs d.12). schedule dates_not_once: OLD slide faults identically (extras after the dates).
OWNS-CHANGE REQUESTED: tests/reports/deck_population.py because `session RAISED AttributeError 'ScheduleCase' object has no attribute 'files'`; tests/lodestar/test_lodestar_schedule_words.py because `the census never reached reports.onepager.build_layout.draw` (+slides_note, _timeline.draw, _compare(.draw) untyped).
NUMBERS: census `one page 531 byte-equal 526`, five at 5.0; K≥2 117 (TL K2 41/K3 8; CMP K2 56/K3 12); schedule 18; F3 12+1; deck_lanes 38 (old 35); room_left 22/34/5/31, slide_minimal 0; GA-Pa-08 0; non-monotone 0 (1a UNVERIFIED); GA-Pa-06 cost 20+4; one-gutter cost 2 (timeline-176 3 vs 2, A14); fits shortcut 0/70234 disagree.
REAL: L1 Handoff K2/K4, L2 Handoff K3/K4 (0.66 s), L2 CPF K2/K2, L1 Honeycutt K1/K2 (0/4 extras).
MUTANTS: 22 (over cap by 2), all red by name except m14 (equivalent: old yields chips only <5.0; m14b red); time twin red.
FIXED own regressions: fill_and_fit, layout_rules (import-time defaults).
GATE: ruff/format clean; mypy no issues 195; bandit 0; 3.10 ok; record_2_2 22; date_runs 92+1s; POLARIS² 313. REBUILD NEEDED. pdf_export 2 red = HEAD (env).
LAW 1: five marks verbatim in note+JSON, sentinel nowhere; K-sentence counts. LAW 2: 3960 items equal reader's.
