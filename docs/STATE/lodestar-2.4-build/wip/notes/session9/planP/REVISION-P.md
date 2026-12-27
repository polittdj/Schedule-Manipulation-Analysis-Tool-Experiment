# REVISION-P — stage P's plan after the two attacks (P-truth, P-build)

Reviser `P-revise`, session 9 (A175), 2026-12-06. Model: Opus (not the lead's Fable). PLAN ONLY: no product code; nothing written
to the main checkout. Tree judged: H = `1807d003`, my own copy `$B/scratch/P-revise/t` (`git archive 1807d003 src tests tools
pyproject.toml lodestar`; import proven: `…/scratch/P-revise/t/src/schedule_forensics/__init__.py`). B =
`/tmp/claude-0/s/015439778365/scratchpad/build`. Probes re-run from copies in `$B/scratch/P-revise/probe/` (t1-t9 of P-truth, b1 and
b3-b5 of P-build, my own r1-r3); outputs `pop.out`, `real.out`, `b5.out`, `r2.out`, `r3.out`, `r3.head`. Notes:
`$B/notes/P-revise.md`. The originals before this revision: `$B/scratch/P-revise/P-PLAN.orig.md`, `…/briefs.orig/`.

Folded into `$B/planP/P-PLAN.md` and `$B/planP/briefs/*` — every change marked `[PT-nn]` / `[PB-nn]` (`grep -n "\[P[TB]-"`).

## THE CHANGE THAT MATTERS MOST [PB-01]

CONTRACT rulings 25-28 reached the branch at `49dad5fc` (after H) and were not in the plan. Ruling 28 (the operator, "10.  B"): THE
TEXT STOPS SHRINKING AT A 5.0-PT LABEL. So the old O-P1 is answered and STRUCK; the deck's one-page try stops at `DECK_FLOOR` =
`FLOORS[0]` = (7.0, 5.0), never `EMERGENCY`. NUMBERS — the lead's model checks this: on the 648 population cases, 526 stay one page
byte-equal (Timeline 274, Compare 252), 122 paginate (37 leave rows off today, 85 more fit today only below 5.0 pt). Real files: L1
Event/Handoff (one slide today at 3.4 pt) now paginates, as do L2 Event/Handoff and L2 Event/Critical Path (4.60 pt).

## THE TABLE OF RULINGS

| id | sev | verdict | the line MY run printed (or why not run) | folded into |
|---|---|---|---|---|
| PT-01 | BLOCKING | IN PART — the contradiction is real; ruling 28 changes the remedy: the 7 chip-note cases are all at 3.4 pt, so they paginate anyway; LP4 flipped: chips never yield on the deck path, no chip note there, d.2/d.13 hold with no exception | t1: `CENSUS ('timeline', 'fits', 'chipnote') 4`, `CENSUS ('compare', 'fits', 'chipnote') 3`; t4: `FITTING cases whose page notes/subtitle say 'left off': 7 […]`, `pdf /Count: [b'2']`; r2: `CHIPNOTE fitting cases (ident, label_pt): [('timeline-014-…', 3.4), … ('compare-158-…', 3.4)]` | b.1, b.2, b.7, b.11, d.2, d.13, F2, LP4; Pa item 2-3 |
| PT-02 | BLOCKING | ACCEPTED — the bare name in the alt text, chosen by `Deck.continued` (not by stripping: a real "X (continued)" swimlane must survive); Px owns the two lines | t7: `marked lanes read back : ['Flight Manifests (continued)'] distinct 3`; grep: alt-text lane writes are pptx.py L1452, L1703 only | b.3, b.7, (c), LP2; Px head + red-first test; common names |
| PT-03 | GAP | ACCEPTED (= PB-04) | t3: `L2 Handoff lanes in view: 6 drawn lanes: 5`; t2: `SUB: Prepared 2026-12-06 · 186 items · 5 swimlanes · …` | b.5, b.12 `deck_lanes`, d.16; Pa item 3, Pb item 1 |
| PT-04 | GAP | ACCEPTED | t6: `fitting timeline risk cases 27; naive union-of-pages counts != headline counts in 27` | b.5, d.16; P0 mutant |
| PT-05 | GAP | IN PART — the density half is MOOT under ruling 28 (`size_notes` fires "Dense"/"Extremely dense" only below a 7.0 pitch, onepager.py L1952-1965, READ); which notes reach the studio/exports stands → `deck_notes`; the far-risk judgement UNVERIFIED (Pa reads it first) | t2: `NOTES: ['Extremely dense one-pager: 185 items in 92 rows — labels at 3.4 pt …']`; t1: `('timeline', 'fits', 'note-says-one-slide') 28`, compare 49 | b.2, b.6, b.12, d.17; Pa, Px, Pb |
| PT-06 | GAP | ACCEPTED (READ, as the finding says) | READ onepager_actions.py L1230-1231 / L1264-1268 `_with_links(ts, …, lay.links, lay.link_notes)`; lodestar_studio.py L469 / L586 `_link_notices(…, lay.link_notes)` | b.6, b.7, b.12 `deck_links`/`deck_link_notes`; Px, Pb |
| PT-07 | GAP | ACCEPTED | `grep -c "deck_pptx\|deck_pdf\|deck_workbook\|/export/" tests/reports/test_record_2_2.py` → `0`; server.py old-action calls → `6` | (c), F3; Px red-first test |
| PT-08 | GAP | ACCEPTED (merged with PB-07) | t8: `fields offered as extras: ['Swimlane (Text1)', 'Phase (Text2)', 'Phase (Text2)', 'Owner (Text4)']`, `UNSELECTED constant: 'SENTINEL-UNSELECTED-FIELD-VALUE'`, `five marks via tag: REFUSED ScheduleError The file is not well-formed XML` | common FIXTURES; P0 item 2 |
| PT-09 | NOTE | ACCEPTED (LAW 1 baseline) | t9: `unselected Owner: sentinel in pptx=False pdf=False record=False`; `RED TWIN selected Owner: sentinel in pptx=True pdf=True record=True` | common LAW 1; Pe |
| PT-10 | NOTE | IN PART — the counts hold; F2's 611 is superseded by ruling 28 (526); ZF-09's 400/285/115 still UNVERIFIED | t1: left_off TL 2+16 = 18, CMP 1+18 = 19; fits TL 306, CMP 305; t2: `L2.xml Handoff: items=186 drawn=169 left_off=17 lanes=5`; t4: `COMPARE L1->L2 Handoff: drawn rows 142 left_off 44 lanes 5`; r3 found no mapping near 400 items (largest 186) | F2, (g) |
| PT-11 | NOTE | ACCEPTED — and its caveat came true: L1 Event/Handoff fits only at 3.4 pt, so under ruling 28 it is no F3 case; F3's real-file probe is L1 Event/Plng Pkg, L1 Event/Honeycutt the boundary | t2: `pptx deterministic: b90d4b498842 b90d4b498842 equal=True`, `pdf … equal=True`; r3: `L1.xml include='Plng Pkg (Flag2)' items=46 left_off=0 label=6.02`, `… 'Honeycutt (Flag3)' items=75 left_off=0 label=5.00` | F3; Px |
| PT-12 | NOTE | ACCEPTED — U1 SETTLED | t5: `U1 compare prefix-stability: checked 81, differing 0`, twin `5 of 6` | (g) U1 |
| PT-13 | NOTE | ACCEPTED | grep: web/onepager.py L657 "exports the same slide"; lodestar_studio.py L817 "ONE SLIDE · ONE POWERPOINT", L2654 "hands back the same slide" | b.5; Pa item 5, Pb item 5 |
| PT-14 | NOTE | ACCEPTED (READ; pre-existing, not P's) | READ reports/onepager_links.py L425 `p_name = names.get(ln.pred) or ln.pred_label or "an item"` | b.11; common LAW 1 line scoped |
| PB-01 | BLOCKING | ACCEPTED | b3: `cases 648 left_off 37 label<5.0 122 both 37 fit-at-5.0-and-nothing-off 526`; r2: `F2 under ruling 28: 526 \| twin at 3.4: 611`; `FLOORS ((7.0, 5.0), (6.0, 4.6), (5.5, 4.2)) EMERGENCY (3.6, 3.4)`; CONTRACT at `49dad5fc`, ruling 28 | header, R4/R4b, b.1, b.2, b.3, F2, F3, d.12, LP13; common, P0, Pa, Px, Pe |
| PB-02 | BLOCKING | IN PART — the fault is real; the remedy changes: the chip carries the same marked name, so H's page oracle needs NO edit (none of D2b's files touched); P0's per-page Expect writes each item's lane as drawn | b1: `continued, chip bare: faults {'lane_line_outside_gutter': 1, 'legend_lane_cut': 1}`, `… Expect.lanes += mark: faults {'item_missing': 2, …}`; r1: `(ii) name+chip marked: {'label_on_glyph': 1, 'text_on_text': 1, 'lane_line_outside_gutter': 1}` (no `legend_lane_cut`; the rest is the probe's rename without re-layout), `(i) name bare, lines marked: {'lane_name_cut': 1, …}` | b.3, d.1, d.13, LP2; P0 item 1, Pa item 3 |
| PB-03 | BLOCKING | ACCEPTED — NOT re-run by me (my task allows no browser); my READ agrees: lodestar_studio.css L484-498 `.ls-root{position:fixed;inset:0;height:auto;overflow:hidden}`, `.ls-print-zone{position:fixed;inset:0;…}`; P-build's run line: `pdf pages 1`, DOM boxes all 3, twin `pdf pages 3` | b.6; Pb items 4 and red-first, mutant; Pe |
| PB-04 | GAP | ACCEPTED (= PT-03) | b4: `over-full timeline cases 18, slide lane count below the list's 18` (e.g. `timeline-006-many-lanes drawn lanes 35 list lanes 38`) | b.5, b.12 `slide_sentences(…, lanes=)`; Pa, Pb |
| PB-05 | GAP | ACCEPTED | grep: `test_lodestar_schedule_words.py:1562 def test_a_schedule_slide_that_leaves_tasks_off_names_them_by_unique_id` | (c), LP14; Px, Pb |
| PB-06 | GAP | ACCEPTED | `ls tests/web/test_onepager*.py \| wc -l` → `16`; `…*browser*.py` → `5` | (c); common; Px |
| PB-07 | GAP | IN PART — naming `_defs`/`_ext`/`_at`/`_mspdi(defs=)` is not enough: `_ext` does not escape and `_at` is March only; P0 writes its own escaping writer | READ test_onepager_schedule_tables.py L181-185 `_ext` (f-string, no escape), L188 `_at` = `2026-03-{day:02d}`; t8 line above | common FIXTURES; P0 item 2 |
| PB-08 | GAP | ACCEPTED | READ D2-PLAN b.4 L133-134: "a row with no current side (REMOVED, a duplicate's prior copy) carries none (LEAD Q4)" | d.14; P0 |
| PB-09 | NOTE | ACCEPTED | READ plan9/briefs/D2b.md L38 `page_space_population.schedule_cases()` | (c); P0 item 2 |
| PB-10 | NOTE | ACCEPTED | (definition; no run) | b.3; Pa item 3 |
| PB-11 | NOTE | ACCEPTED | READ web/onepager_common.py L180-196 `cached_layout`: "One entry per page" | b.12; common names; Pa item 5 |
| PB-12 | NOTE | ACCEPTED | b5: `compare prefix-stability: cases 60 checked 1484 differing 0; red twin lanes differing 237 of 276` | (g) U1 |
| PB-13 | NOTE | ACCEPTED (spot-checked: `settle_capacity` L2209, `size_notes`, `cached_layout`, `_with_links`, pptx L1452/L1703, the print CSS all found by name) | grep lines above | — |
| PB-14 | NOTE | ACCEPTED | READ plan9/briefs/D2e.md L1: "(group G4, alone)" | (c), LP12 |
| PB-15 | NOTE | ACCEPTED (testimony; not run) | — | (c) |
| PB-16 | NOTE | ACCEPTED as testimony, UNVERIFIED by me (the regression set not re-run; S9-lead's `4227 passed … in 1366.26s`); one population pass here: t1 `time 51.3s` | t1 | (c) |
| PB-17 | NOTE | ACCEPTED | (design) | b.6; Pb item 3 |
| PB-18 | NOTE | ACCEPTED — POLARIS² and plan10 are the lead's and the operator's to rule | READ CONTRACT at `49dad5fc` ruling 27, G11; S9-lead L54-58 (plan10 launched by session 8) | b.9, (c), LP15; operator question 1 |

COUNTS: 32 findings — 27 ACCEPTED, 5 IN PART (PT-01, PT-05, PT-10, PB-02, PB-07), 0 REFUTED. Not re-run by me: PB-03 (browser),
PB-15 and PB-16 (testimony) — each marked above.

## THE SUB-STAGE ORDER (unchanged in shape)

G1 {D2a (brief D2a-r2), P0} → G2 {D2b, D2t, D2c, Pa} → G3 {D2p, Px} → G4 {Pb} → G5 {D2e (RE-BRIEFED for G5), Pe}. Cross-group file
hand-overs: `test_lodestar_schedule_words.py` Px (G3, export half) → Pb (G4, `/api/state` half); pptx.py's two alt-text lines are
Px's (G3, after D2c). The regression set gains the 11 non-browser `tests/web/test_onepager*.py` from G2; the 5 browser ones at G5.
NUMBERS lines (the headline, the subtitle, the summary box, F2's 526) and LAW 1 lines (d.14, marking per page, the unselected
sentinel per page) are re-checked on Fable after the 2026-12-10 reset, before anything merges. Ruling 16 stays OUT.

## WHAT THE LEAD MUST DECIDE (each with my default)

1. LP13 [PB-01]: `DECK_FLOOR` = `FLOORS[0]` = (7.0, 5.0) is ruling 28's "5.0 pt" — DEFAULT yes. NUMBERS — the lead's model checks
   this (L1 Event/Honeycutt sits exactly ON it at 5.00 pt; D2a's Stop/extras may tip it: re-measure after G1).
2. LP4 REVISED [PT-01]: the chips never yield on the deck path — DEFAULT yes (cost measured: no F2 case).
3. LP2 REVISED [PB-02/PT-02]: a continued part's chip carries the marked name; the alt text the bare name, by `Deck.continued` —
   DEFAULT yes. (The other way — bare chip — needs D2b to add a rule to the page oracle in G2, beside Pa.)
4. Px's one exception to "containers only": the two alt-text `lane=` lines of pptx.py — DEFAULT yes.
5. LP14 [PB-05]: `test_lodestar_schedule_words.py` — Px (export half) then Pb (`/api/state` half) — DEFAULT yes.
6. F3's real-file probe = L1 Event/Plng Pkg (6.02 pt), boundary L1 Event/Honeycutt (5.00 pt) — DEFAULT yes.
7. The regression set + the 11 non-browser `tests/web/test_onepager*.py` from G2 [PB-06] — DEFAULT yes.
8. LP15 [PB-18]: P goes on, not plan10 — DEFAULT P; read plan10's findings for anything P lacks before P0 starts.
9. Re-brief D2e for G5 [PB-14] — DEFAULT yes.
10. Unchanged from the plan, defaults as written: LP1 (one size per deck), LP3, LP5-LP12.

## WHAT THE OPERATOR MUST ANSWER (plain words; recommended option first)

1. "Your older app, POLARIS², has its own One-Pager page. When a list is too big, it still leaves some rows off the slide. You froze
   POLARIS. Should it stay as it is for now?"
   (A) RECOMMENDED: Yes. Leave POLARIS² alone until you unfreeze it. Only LODESTAR gets extra slides now.
   (B) No. Give POLARIS² extra slides too, inside 2.5.0.
2. "When one swimlane does not fit on a slide, the rest of it goes on the next slide. There its name ends with '(continued)', in the
   swimlane column and in the colour key. Is that OK?"
   (A) RECOMMENDED: Yes, that is fine.
   (B) No. Tell me what it should say.
3. "Big paper (11 x 17 inches) as a choice: now or later?"
   (A) RECOMMENDED: Later. 2.5.0 stays on normal slides.
   (B) Now, inside 2.5.0.
