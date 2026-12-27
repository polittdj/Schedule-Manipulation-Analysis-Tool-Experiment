# ATK-Px RETURN (52435142): SOME-REFUTED
Copies/probes: `scratch/ATK-Px/` (imports printed).

1. ANCHORS — SURVIVED by name: every pptx/pdf anchor (lane writes now :1583/:1850; `/Count … 1 + len(annex)` :705); actions file `cmp` SAME as e3c2e81; server/app call sites as printed; `/export/pdf` 0; payload grep 0. Pa: `Deck` onepager.py:3555, `onepager_deck(st, today, prepared=None)` web/onepager.py:279, `onepager_compare_deck` :262, deck helpers :3892-3902, `ON_SLIDE_REASON`/`CONTINUED` :3524-3527. Words: "This list needs 3…", "This schedule needs 4…", "This comparison needs 7… every compared task". D2c: `Done part: Activity 1`, `Done mark: Activity 1`, legend `Legend: Shaded: work done through the Stop date` ×2 (box+tone) in pptx AND pdf.
2. K — record_2_2 T/C, s30-0, s30-6 (5.0): K=1, equal; s120-3-6 K=4 [40,39,1,40]; compare-300 K=7; cap130 K=3 (5.5 pt; Row 000 p1, Row 128 p3). Every-20th: 33 cases, 29 K=1 all equal, 4 K=2. All 761: K=1 597, equal 592 (not: the 5 AT_THE_FLOOR).
3. BARE LANE — SURVIVED: "agree 7887 disagree 0", first part in continued 0, real "(continued)" lanes 0.
4. REFUTED: `grep -rln render_onepager tests | wc -l` = 10 (+test_onepager_progress_exports.py).
5. P7 applied UNCHANGED. Reds: schedule_words "6 failed, 105 passed" (same six; pristine 111), deck_fallback 10, surface_uid 2, change_log_complete 1; window_page/page/gantt/record_2_2 green. NEW: test_session_payload_uid.py "4 failed" via `held`.
6. Q-Px1. KEEP: real 2.2.2/2.4.0 crowded decks (3.10 -I) restore 115 of 130 record-stripped, sentence needs the clause. DROP: the clause already prints for a FITTING stripped deck (4/4); the released slide's SUBTITLE says "15 rows left off (does not fit one slide)" (survives record+notes loss; 2.5 never writes it); no released pyz (92d64277, bb33bd23, main c04193ae) has `lodestar_schedule` (0) — schedule-marked decks are 2.5-only.
7. SURVIVED: both pyz, three decks "restored items 4"; P4 "69 item(s)"; P5 "format 4"; P8 "Pages: 2".
8. `carrying = settings is not None` (pptx :1499/:1736): settings=None on slides 2..K drops item alt text.

AMENDMENTS
1. Count 10 files.
2. "at K=1 every byte is HEAD's": except the 5 AT_THE_FLOOR; F3 cases = K=1 ∖ AT_THE_FLOOR.
3. Painter takes `carrying` apart from `settings` (a line moves).
4. `deck_link_notes` gives TWO notes per cross link ("is on slide 3" / "is on slide 1"): annex/workbook/test expect both.
5. Mutant 1: reader keeps FIRST settings — only `described_once` reds.
6. Mutant 2: `read_pdf_payload` takes the first → add a one-attachment count test.
7. Mutant 6: assert both end-notes + a link drawn on page ≥2.
8. Legend test counts two shapes.
9. K-slides sentence = `deck_notes(deck)[0]` (t3-ssi-timeline-window has 29 notes).
10. Q-Px1 drop moves 14 pins (session_payload_uid not OWNED). Options: keep; drop for schedule-marked decks; keep iff the subtitle says left off (pptx_read change).
11. Pa: s120's page 3 holds ONE item.

UNVERIFIED: THIS writer's decks under released readers; K=1 link-note bytes (no K=1 deck carries one); dev-pyz decks in the wild.
