# G4-CRITIC RETURN — completeness critique of G4 = {Pb, Pq} at d20f393d (2026-12-07, ~13:27Z)

Tree: `scratch/G4-CRITIC/t` (`git archive d20f393d src tests tools pyproject.toml lodestar`); import printed
`…/scratch/G4-CRITIC/t/src/schedule_forensics/__init__.py`. Probes: `scratch/G4-CRITIC/probes/` (encl.py, owns.py, dense.py,
pairs_k.py, box.py; outputs *.out). Notes: `notes/G4-CRITIC.md`. `LEAD-RULINGS-A178.md`: absent (`ls`: No such file). No G5/G6
brief exists: their OWNS are PLAN-R's table rows. ATK-Pb's 15 findings were read; I do not repeat them except where my evidence adds.

## GAPS

1. **LODESTAR's own dense page-space pins go red under Pb, in nobody's hands (and CI runs them).**
   `pairs_k.py`: `compare-dense compare-005-… rows 82 K 2 page1 items 43`; `timeline-dense timeline-005-… rows 110 K 2 page1 items 58`
   (every other `_open` case K 1). `tests/lodestar/test_lodestar_page_space_browser.py::_open` returns `LSStudio.state().layout`
   (= page 1 after Pb BUILD 3); `test_the_slide_as_painted_keeps_the_page` asserts `len(layout["items"]) >= len(case.rows) and not
   layout["left_off"]` → red `[compare-dense]`, `[timeline-dense]`. File: D2p's in G3, NOT in Pb's OWNS, listed in Pb's MUST HOLD.
   CI: `tools/browser_modules.py` (the `browser` job's census) prints both page-space files; ci.yml jobs = test×2, browser, floor,
   cui-guard, lodestar-py310×3, check + installer windows/linux = 11 → the browser job is one of "all 11 checks".
   OWNER: Pb. AMEND Pb OWNS: "`test_lodestar_page_space_browser.py::test_the_slide_as_painted_keeps_the_page` dense cases ONLY: judge each
   page through the pager against `/api/state` `pages[k]`; the union of pages' items == the case's rows, each once; red first by name."
   AND the lead rules Q-Pq4 (the POLARIS² twin, 3 reds) BEFORE launch — otherwise G4's push leaves the browser check red.

2. **Q-Pq6 is no longer UNVERIFIED; both briefs delete its only carrier.** `box.py` (web change_log_complete's capacity pair):
   `K 3`; `page 1: lanes ['Guidance'] items 59 box 'slipped 75 …'`; `page 2: 'Guidance (continued)' 16 … box 'slipped 75 …'`;
   `deck_notes [K-slides sentence only]`; `SUMMARY_COUNTS_ALL in any deck note: False`. At H the POLARIS² warning
   (`test_onepager_change_log_complete.py` :409) and the studio's notice (`test_lodestar_schedule_words.py` :2642, :2725) say it.
   PLAN-R 5 names "the change-summary box per part" for stage E; neither brief lists it; Pb never mentions it.
   OWNER: lead (sentence = `deck_notes`, reports/, Pa's). AMEND both briefs' NUMBERS: "the change-summary box per part (box.py)";
   Pb's LEAD DECISIONS: "Q-Pq6 covers the studio too — one ruling".

3. **`continued` / `more` at K ≥ 2 are untested.** Pb asserts `continued == more == [[]]` only at K = 1; Pq's
   `…carries_every_page` asserts K entries + the union, not `#opPages == deck_json` (its own NUMBERS line). A mutant writing
   `[[]]*K` survives both. AMEND: Pb `test_a_k_slide_list…`: `state["continued"] == [list(c) for c in deck.continued]`, same for
   `more`; Pq: `json.loads(#opPages) == json.loads(json.dumps(deck_json(deck)))` (compare: `compare_deck_json`); one mutant each.

4. **Pq BUILD 5's aria-label ("Logic links on these slides" at K ≥ 2) has no test** (only BUILD 5 names it). AMEND
   `test_the_link_listing_reads_the_deck`: the K 2 label, and H's label at K 1.

5. **Stage-E marks incomplete.** PLAN-R 5 LAW 1 "cross-page link notes": in neither LAW 1 list (both pages/notices now show
   "is on slide m" notes). Pb NUMBERS lacks the K = 1 census (`597 / 164`, the five AT_THE_FLOOR moving); Pq NUMBERS lacks the
   read-me's K. AMEND both lists.

6. **Conditional in-group file clash.** `owns.py`: `OVERLAP Pb x Pq?Q-Pq3: tests/lodestar/test_lodestar_schedule_words.py`. AMEND: one
   dead-code ruling for Q-Pb3/Q-Pq3; any TABLE line is Pb's to write.

7. **Whole-tree censuses missing from MUST HOLD.** `VIEW_LAYER.glob("*.py")` in `tests/web/test_no_inline_event_handlers.py`
   (both write new markup), `web.glob("*.py")` in `test_scoped_population_contract.py`, `static/*.css` in
   `tests/audit/test_audit_20260923_{tst,doc}.py` (Pb's CSS). AMEND both MUST HOLD, one file at a time.

8. NOTE (words): `web/onepager.py::links_form` says "every link you add is drawn on the slide and exported to PowerPoint as an
   arrow". At K ≥ 2 a cross-slide link is drawn nowhere (timeline-017: 2 links, deck draws 1). It was already false at H for
   window and left-out ends. This name is outside Pq's owned list. AMEND: add it to Q-Pq words or record it for the operator.

## CHECKED AND COMPLETE
- (1) Every PLAN-R G4 item has a BUILD item and a red-first test: pager, keys, full screen, print, `/api/state`
  `pages`, headline K, notices and the PINS in Pb; the new blob, `#opData`/`#opcData` page 1, left-off gone, read-me, headline
  and export words, `links_list` and headline K in Pq. "Button words": the buttons read only "⤓ POWERPOINT" (grep); the
  export sentence is Pa's `slide_sentences`; Compare has none. Keys and full screen have a test but no mutant (cap 4).
- (2) G4 x G5 x G6 overlaps: only sequential ones. `lodestar_studio.py` (Pb → D2e) and `test_onepager_page_space_browser.py`
  (Q-Pq4 → Pj). Server path nit: `src/schedule_forensics/lodestar/server.py`.
- (3) Census: 79 lodestar/web hits and 128 hits in all of `tests/` were assigned. The full table is in
  `probes/encl_lw.out` / `encl_r.out`; each hit's assignment follows.
  - Pb owns: surface_uid ×2, schedule_card, schedule_page (page half), schedule_words (9 named + TABLE + `_crowded` fixture).
  - Pq owns: web surface_uid ×3, web change_log_complete ×2.
  - Q-Pq4: web page_space_browser ×3.
  - GAP 1: the lodestar page_space_browser dense pair.
  - Holds:
    - window notices (real reason) in both change_log_complete files and studio_api :341
    - the `#opData`/`#opcData` readers (K = 1 cases)
    - `onepager_page` :77
    - `left_off_notice` tests (POLARIS² keeps it)
    - `size_notes` / `words` helpers
    - every `tests/reports` hit (old seam L-11, or G2/G3 deck tests; G4 owns no `reports/` file)
    - "pages" in `tests/audit`, `engine` and other `web` files (the word in another sense)
    - docstrings (`lodestar_probe`, `progress_browser`)
- (4) Interim after G4, before G5:
  - LODESTAR is whole (D2e only adds a page line).
  - POLARIS² draws slide 1 with `#opDeckNote`. "▦ DATA lists every item" is true (`_data_table(view)`). Pj's brief must read
    `#opPages`/`#opcPages` and remove the note.
  - CI is green only with GAP 1 and Q-Pq4 closed. The pyz/wheel lockstep: REBUILD NEEDED at carry-in (all six files are
    members, printed).
- (5) Headline/HUD/link-count/sheets/`#opDeckNote` are marked; the misses are in GAP 2 and 5.
- (6) Both briefs name tests/guards and tests/installer. The guards they reach are the round ledger (no
  onepager/studio rows: `grep -c` 0), the static count 79 (no new asset) and the browser resolver (a new file is auto-covered).
  The released-reader run is unaffected (G4 owns no writer).

UNVERIFIED: no browser run (GAP 1's red is inferred from `_open` + page-1 counts, not observed); the dense title mutant (:494) on
page 1; how CI weighs the browser check for the lead's "green".
