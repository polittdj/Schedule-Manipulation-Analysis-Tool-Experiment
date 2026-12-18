# ATK-Pb RETURN — attack on the draft brief G4/Pb.md (at d20f393d), 2026-12-07 ~13:18Z

**Verdict: ALL-SURVIVED (every premise the brief printed came out the same when I re-ran it) + 9 GAPs to fold before launch. None is BLOCKING.**

Tree: `scratch/ATK-Pb/t` (`git archive d20f393d`). The import printed `…/scratch/ATK-Pb/t/src/schedule_forensics/__init__.py`. Probes are in `scratch/ATK-Pb/probes/a1…a8b.py` (my own code). Notes: `notes/ATK-Pb.md`.

## Re-run and SURVIVED
- P1 (a1): `cap130 K 3 items [45, 45, 40] old.left_off 15`. H takeaway: `… 130 activities on one slide`. Notices: `[('left-off', 'Rows left off the slide — 15')]`. Compare: K 3.
- P2 (a2, 235.6 s): `cases 761 {population 648, d2b 33, deck23 49, schedule 31}` and `K census {'1': 597, '>=2': 164}`. At K=1 only two things differ: `DIFF K1 layout 5` (the five AT_THE_FLOOR) and `DIFF K1 notes 1 ['compare-030…']`. link_notes, links, lanes, today_note and scrub_range are equal at K=1. At K≥2, today_note and scrub do not differ.
- P8 (a1): `deck_link_notes 2`. H drawn is `[False, True, False]`; over the deck it is `[False, True, True]`.
- P9 (a6): H says `35 swimlanes, 29 milestones and 40 activities on one slide`; the deck says `38 … on 2 slides`.
- BUILD 1 (a7): `layout None deck None` for an empty window (both kinds) and for an empty session.
- The brief's other claims:
  - `app.py` has no reference to the studio (`grep -c` → `0`).
  - Every anchor was found by name.
  - The slide's clip ids come from a module-level `serial`, so K paints cannot repeat an id.
  - Print: a Pb-like build with a 7.3 in page box gives `{'Letter': 3, 'A4': 3}`, with 2 marks shown on each page (a8b).

## Findings
| id | kind | the brief's claim | PRINTED evidence | amendment (exact words) |
|---|---|---|---|---|
| 01 | GAP | Q-Pb2: the boot fetch of `/api/state` "applies it" | a3: `HTML has banner text: True True`; `second state banner None main has lsBanner False` | "The boot fetch takes `pages` only (`S.pages = r.pages` when `r.continued` equals `S.continued`). It never calls `apply`/`swap`. Test: a K≥2 list uploaded by the no-JS route (303) and then opened keeps its `#lsBanner`." |
| 02 | GAP NUMBERS | Q-Pb2 "keeps the bound" | a4 (SSI pair, the weight test's steps): `H HTML bytes 1349436 H /api/state bytes 1342432`; `K 15 pages bytes 1233855 estimated /api/state with pages 2576327` | "Q-Pb2's default moves 1.23 MB onto every `/api/*` answer (≈2.58 MB > WEIGHT_BYTES): the lead bounds `/api/state` too, or `pages` drops page 1 (send `layout`)." |
| 03 | GAP | KEYS: PageUp/PageDown page the deck whenever focus is not in a field | a5 (H, cap130): `main scrollHeight/clientHeight [1316, 561]`; `after PageDown main scrollTop 490`. The operator's answer: "One at a time, arrows" | "← / → page the deck. PageUp/PageDown page it only with focus in `#lsSlideBox`, `#lsPager` or full screen. 'No modifier' = no Ctrl/Meta/Alt/Shift. Test: PageDown from `body` still scrolls `#lsMain` at K≥2." |
| 04 | GAP | PRINT: build on `beforeprint` AND in `printSlide` | a8b: `built twice (no idempotency): 3 containers 6 {'Letter': 6, 'A4': 6}`. `page.pdf()` never calls `printSlide` | "One builder that removes any `#lsPrintPages` first. The test calls it twice and then prints → K sheets. In tests reset with `emulate_media(media=None)` (`"screen"` forces screen in `page.pdf`: measured 1 sheet)." |
| 05 | GAP | MUST HOLD / PLAN-R 3 cover the change | Whole-static-JS and view-module guards that nobody runs: `test_terminal_catch_conflations.py` `8 passed` (census `27` `.catch` text sites), `test_accessibility.py` (setInterval census), `test_dd_line_ledger.py` `35 passed` + 1 env red (no `docs/`), `test_r11_panel_contract.py`, `test_bar_drill.py` and `test_presentation_fixes.py` (they read `lodestar_studio.py`) | "MUST HOLD adds these six `tests/web` files, one at a time." |
| 06 | GAP G5 | D2e owns `lodestar_studio.py` after Pb | PLAN-R row: D2e owns `web/lodestar_studio.py` but NOT Pb's new files. Pb pins ~100 state digests (regions included) and the P10 DOM literals. Which bytes D2e moves: UNVERIFIED | "The lead grants D2e Pb's K=1 digest and DOM literals by name, now." |
| 07 | GAP twin | `test_a_fitting_list_is_the_old_studio_plus_three_keys` | Its digest equals H's by construction. It goes red at H only on `pages`. | "Add M5: the 'assumed' notice built from `deck_notes` without `doc.notes` → red by case name." |
| 08 | GAP | the `schedule_words` `[timeline\|compare]` pins: "take the witness from the OLD seam" | Those cases assert the studio's left-off notice, `· N tasks left off` and WV-1 `LEFT_OFF_TASKS_REASON` on page and api. a1: the deck note reads `is on slide 3`; the old one reads `is left off the slide` | "[timeline\|compare]: the V3 words are judged on `onepager_layout` / `onepager_compare_layout`. The state has no left-off notice and carries the K-slides sentence; the link reason is `ON_SLIDE_REASON`. [workbook-notes] alone takes the old seam's witness." |
| 09 | NOTE | drop `[legend_chips_note]` | The test asserts `seen.calls[function] > 0` for HELPER entries. Deleting the case loosens the census. | "Re-type it `never:` (handed == 0), red first by a mutant that hands it a schedule." |
| 10 | NOTE | `view.at` survives `apply` | `apply` sets `view.page = st.page` (loadPage shares it) | "`at` = 0 on a page change and on upload / example / clear / swap." |
| 11 | NOTE | Q-Pb3 deletes dead code | Pq's Q-Pq3 default KEEPS `left_off_block`. `left_off_notice` is then used only by tests (`test_onepager_legend_caption.py`, `schedule_words`) | "One dead-code rule for both briefs (the lead)." |
| 12 | NOTE LAW 1 / G6 | Q-Pb6: no source line on the printed sheets | a3: the subtitle is `Prepared 2027-05-01 · … · slide 1 of 3` (no source). COMMON and PLAN-R 5 require "the source line on EVERY … printed sheet" | "Rule on Q-Pb6 before G6 (Pe will be red by design)." |
| 13 | NOTE LAW 1 | the sentinel test covers `/api/state` and the HTML | The `/api/preview` and `/api/<action>` answers and Compare's `pages` are not covered | "Add those sinks, both kinds." |
| 14 | NOTE NUMBERS | the NUMBERS list | a6: `816 swimlanes, 86 milestones and 783 activities on 29 slides` (t3; H `39`) | "List t3-ssi-timeline-window for stage E." |
| 15 | NOTE words | Q-Pb5 covers TOUR only | "Print the slide as PDF" (palette); "Every export carries the slide" (`_export_section`) | "Add both to Q-Pb5." |

## Lead decisions
- **Q-Pb1** (send page 1 inside `pages`):
  - Including it duplicates page 1 (a4: `layout 273592` in an answer of `1342432`).
  - Leaving it out keeps the answer lighter (02).
- **Q-Pb2** (where `pages` travels):
  - Inline: the HTML is 2,298,498 B (the brief's P4).
  - Fetched: every `/api` answer is about 2,576,327 B (a4), and the banner trap (01) applies.
  - A pages-only fetch would need `server.py`'s `_get`, which Pb does not own: `OWNS-CHANGE`.
- **Q-Pb4** (the link count): the count of undrawn links (1) beside two items, against `2 of 3` for one undrawn link (a1).
- **Q-Pb6** (source line on printed sheets): 12.
- **Keys** (PageUp/PageDown): 03.
