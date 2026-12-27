# JUDGE-P — more than one slide: plan10 (A174) against planP (A175), settled by runs

Judge `R-judgeP`, session 9 (A175's reconcile workflow), 2026-12-06. Model: Opus, NOT the lead's Fable. PLAN ONLY; nothing in
the main checkout was written. M = the main checkout at `1425f526` (src and tests identical to `1807d003`: `git diff --stat
1807d003 HEAD -- src tests` is empty). My copy: `$B/scratch/R-judgeP/t` (`git archive HEAD src tests tools pyproject.toml lodestar`;
import proven: `…/scratch/R-judgeP/t/src/schedule_forensics/__init__.py`). Probes `$B/scratch/R-judgeP/probe/j1…j4*.py`, outputs
`j1.out j1b.out j2.out j3.out j4.out`. Notes `$B/notes/R-judgeP.md`. Real files: the MSPDI of Large Test File / Large Test File2
already made at `$B/scratch/P-plan/x/L1.xml`, `L2.xml` (reference inputs, non-CUI per CLAUDE.md); counts only, no task name printed.

READ WHOLE: PLAN-10.md, REVISION-10.md, plan10 briefs `_COMMON-10.txt`, P1a, P1b, P1c, P2, P3, P4o, P5, P6a, P6b, P6c (P1/P6 are
superseded heads); S8-lead.md's last entry (A174's six points and its Q2/Q6/O4 advice); planP P-PLAN.md, REVISION-P.md, map-23.md,
map-now.md, briefs `_COMMON-P.txt`, P0, Pa, Px, Pb, Pe; CONTRACT rulings 1-28 (verbatim sections); S9-lead.md's last 50 lines.
NOT READ: the D2 side (D2-PLAN, D2a-r2, RECHECK, plan10's W/S/D2a1/D2a2) — judge-D's; the shelved 2.3 contract draft itself
(map-23's account of it is testimony).

PROTOTYPE CAVEAT (measured, j3c): my FIRST ruling-28 prototype set `FLOORS = ((7.0, 5.0),)` and `EMERGENCY = (7.0, 5.0)`. Then
`fit_rows`' first pass hits its `(row_min, label_min) == EMERGENCY` branch and EVERY list lands at 5.0 pt: 5 tasks of L2
Event/Critical Path → `unpatched: label 14.00 row_h 81.90` / `r28-proto: label 5.00 row_h 81.90`; `first 20: unpatched label 12.49 |
proto label 5.00`. Fit / no-fit (j1, j1b, j2, j3) is unaffected (the last check is at (7.0, 5.0) either way); every LABEL SIZE in
j2/j3b is an artifact and is not used below. j4 uses a corrected `fit_rows` (the floors only, the last check at the floor). THIS IS
A TRAP FOR THE BUILDER TOO (finding F-1).

## THE TABLE (point | plan10 | planP | the check RUN here | VERDICT)

| # | point | plan10 (A174) | planP (A175) | executed check → the line it printed | VERDICT |
|---|---|---|---|---|---|
| 1 | ONE PAGE FIRST, and what "fits at 5.0 pt" is (ruling 28) — NUMBERS, the lead's model checks this | b.1: the ladder ENDS at `READABLE = FLOORS[0]`; its last check AT (7.0, 5.0); "defined by the label" | d.12 / F2: K = 1 EXACTLY where the OLD seam has nothing off, `label_pt >= 5.0`, no chip note → 526 | j1: `OLD SEAM: cases 648 F2(planP) 526`; `R28 proto chips_yield=False: one-slide 531 … need-pages 117`. j1b names the 5: `timeline-228 …: old(… label 4.6, row 7.48 …) -> 5.0-ladder one-slide=True label 5.00`, and `compare-030`, `-066`, `-084`, `-282` the same (old 4.6 pt, one slide at 5.00) | plan10's DEFINITION. planP's d.12 would make a correct Pa split 5 lists that fit one slide at 5.0 pt ("keep it all on one page"). AMEND d.12: K = 1 iff the ladder whose last check is (7.0, 5.0) fits (531 with chips kept — the lead's model checks); F2's BYTE pin stays on the 526 (old label ≥ 5.0); the 5 are one page but NOT byte-equal (4.6 → 5.0 pt), pinned by name |
| 2 | WHAT ruling 28 binds — NUMBERS | Q2 default: the task label (lane names keep 4.5 pt, the legend its own sizes); A174's later ADVICE (S8-lead): "NOTHING drawn is under 5.0 pt — swimlane names and the legend included" | the label (d.12 reads `label_pt`) | j1: of the 526, `any text<5.0: 33; by kind {'lane_name': 2, 'subtitle': 31}`; at the 5.0 ladder `one-slide with {'lane_name<5': 7}` (chips kept), 9 with chips yielding (A174's "9" reproduced) | THE LABEL triggers pages (CONTRACT's bold text: "a label of 5.0 pt"). A174's wider reading cannot be met by pages: the SUBTITLE is the same text on every page and is under 5.0 pt in 31 one-slide cases (and "· slide k of K" lengthens it). If the lead takes A174's reading it is a NEW header/lane-name rule (wrap the subtitle; lane names to 5.0) beside pagination — NEITHER plan has it. LEAD question, NUMBERS |
| 3 | the legend's swimlane chips | yield first, per slide ("only if you have to"), a chips note | NEVER yield on the deck path [PT-01] (2.3 operator ruling 3, "never omit … the legend chips") | j1: chips yield → `one-slide 534 (of which by chips yielding 3)`; kept → `531` | planP. Cost measured: 3 of 648 lists take one more slide. The operator's own "(continued)" answer names "the colour key" — chips present. No chip note on any page |
| 4 | HOW the list splits | FEWEST slides (fill), cut only between whole swimlanes when that costs no slide (`SPLIT_KEEPS_LANES_WHOLE = "free"`) | NEXT-FIT by swimlane (2.3 D3 / 2.3 operator ruling 4); a too-tall swimlane split at its longest date-ordered prefix | j2 (48 Timeline lists needing pages): `K_lane>K_fill 1, equal 47` (`timeline-176 … K_fill=2 K_lane=3`). j3, REAL: `L2.xml lane=Event include=Handoff: n=186 lane sizes=[15, 90, 36, 13, 31, 1] FILL K=3 [75, 87, 24] \| LANE K=4 [15, 90, 80, 1]` — next-fit spends a whole slide on ONE task; L1 Handoff 2/2, L2 Critical Path 2/2 | plan10's COUNT (ruling 23: "go to two but only if you have to"; the real file the operator uses costs a 4th slide under next-fit). planP's MECHANICS for the cut (item 5). Refinement neither plan has: at that fewest K, place the cuts so the FEWEST swimlanes continue (plan10's "free" only compares all-whole-lane vs fill) — UNVERIFIED cost (a DP over lane boundaries; Pa measures) |
| 5 | order inside a split swimlane; risks | sheet order, never re-sorted; a risk rides on the slide of its lane's LAST row | date order (`pack`'s own `(drawn_dates, row)`), a risk packed as a milestone of its lane | planP's own runs (testimony, not re-run): q2 `prefix-stability: checked 81 … differing 0`, red twin `5 of 6`; b5 Compare `checked 1484 differing 0` | planP (a date-ordered prefix keeps page 1's rows exactly as the whole swimlane packs them). plan10's union rule that COUNTS RISK KEYS (P10T-03) goes into the oracle |
| 6 | the size of the text across the slides of one deck — NUMBERS | each slide its own ladder, down to 5.0 | ONE size per deck: the largest `DECK_LADDER` label keeping the fewest K (2.3 D2 / ruling 7) | j4 (corrected prototype, the fill count for both): `L2.xml Event/Critical Path: … K=2 pages=[65, 5] plan10 per-slide labels=[5.0, 14.0] \| planP one deck label=7.0`; `timeline-017 … plan10 labels=[5.0, 14.0] planP deck label=7.0`; `timeline-032 … [5.0, 14.0] … 8.5`; `L2.xml Event/Handoff … K=3 … plan10 [5.0, 5.0, 10.68] \| planP 5.0`; over the 12 population decks run: planP's deck label > 5.0 in 10 (awk over j4.out: `pop decks 12 planP label>5.0: 10`), plan10's page 1 at 5.0 in all 12. (planP's size rule emulated over the FILL count: only the SIZE rule is compared) | planP. At the SAME slide count it raises page 1 from 5.0 pt to 5.5-8.5 pt in most decks measured, where plan10 leaves page 1 at the floor and a light last slide at 14 pt. Cost: the size search (LP11 budget, Pa measures; j4's whole run in the notes) |
| 7 | "(continued)" | in `Lane.lines` only; `Lane.name` and the chip bare | in `Lane.name` AND the chip; every DATA write (the .pptx alt text, pptx.py L1452 / L1703) bare by `Deck.continued`, never by stripping | grep (my copy): the only data writes of a lane name are pptx.py `:1452 lane=lay.lanes[p.lane].name` and `:1703 lane_name = lay.lanes[p.lane].name`; the rest are shape names (`Lane: …`, `Summary: …`) and pdf tags. P-revise r1 (testimony): lines-only → `lane_name_cut` in H's page oracle | planP: the operator approved the words "its name ends with '(continued)', in the swimlane column and in the colour key" (S9-lead ~01:20Z) — plan10 leaves the colour key bare. plan10's caution kept: Px's alt-text test with a REAL swimlane named "X (continued)" |
| 8 | the seam | a `paged` switch on `build_layout` / `build_compare_layout`, `build_slides` → tuple, `LodestarState.onepager_paged = True` | a `Deck` (pages, size, continued, more) beside the old seam; `build_deck`, `onepager_deck`; `deck_lanes/links/link_notes/notes` | READ (both) | planP's `Deck` (it carries what every consumer needs once: continued/more, size, the deck's lanes, links, notes). The switch's reason (keep POLARIS² on one slide) is GONE (item 19); keep the OLD functions only as the home of their released pins (SWITCH_OFF_POPULATION_SHA256, `_MAIN_BYTES`, the 38 behaviour pins plan10 (f) lists) — no product caller left |
| 9 | the headline (ZF-09) — NUMBERS | NOTHING: `grep -rn "ZF-09\|slide_sentences\|headline"` over PLAN-10, REVISION-10, the P briefs, `_COMMON-10` → no hit | `slide_sentences(…, slides=K, lanes=deck_lanes)`; risks not counted as milestones [PT-04]; "on K slides" | the grep (left) | planP. With POLARIS² paginated the default path disappears: POLARIS²'s headline says "on K slides" too |
| 10 | the subtitle's counts — NUMBERS | the WHOLE list's (Q9) | the deck's distinct swimlanes [PT-03/PB-04] | READ; P-truth t3 (testimony) `lanes in view: 6 drawn lanes: 5` | agree; planP's `deck_lanes` |
| 11 | the words | `slides_note` ("This schedule needs N slides at a readable size (labels 5.0 pt): every flagged task is drawn once."), DEMOS' window line, `_from_shapes` "past what one slide holds", `<Slides>n</Slides>` | the three "one slide" sentences [PT-13], `deck_notes`, no left-off words | grep: `web/onepager.py:657 "⤓ POWERPOINT exports the same slide"`, `onepager_actions.py:613 held = "… past what one slide holds"` | UNION of both lists |
| 12 | links across slides | drawn on neither, named "<succ> is on slide k"; studio "drawn" = on ANY slide (P10B-04) | the same; `deck_links` / `deck_link_notes` into the Excel "Logic links" table and the studio (PT-06) | READ | UNION |
| 13 | the browser view (LODESTAR) | slides STACKED, every host interactive (P6b), print redesign (P6c) | ONE page at a time with a pager created only when K ≥ 2, keys, print every page counted by `page.pdf()` sheets | grep `lodestar_studio.js`: `#lsSlide` bound at L271, L340, L349, L363 (+ `view.slide`) | NOT the operator's yet (plan10's O3 / Q5 was never asked — S8-lead). DEFAULT planP's pager: one host, so pick/drag/hover/rings/scrub are untouched (plan10's stack must re-aim every handler). Ask the operator ONE question. Print: both are a redesign; take planP's sheet-count check AND plan10's re-pin of the one-sheet pins by name (P6c) |
| 14 | the deck and the PDF | n slides, rels appended so n = 1 is today's bytes; `docProps/app.xml <Slides>n</Slides>`; released 2.2.2 / 2.4.0 readers read a 2-slide deck (executed by A174's planner) | K slides / K pages, alt text bare, notes = cross-page links only, annex only for cross-page links | READ (both); `pptx.py:414 <Slides>1</Slides>` (REVISION-10 B-10) | UNION: planP's containers + plan10's `<Slides>n</Slides>` and its released-reader run (planP lacks both) |
| 15 | Excel lists | page too (ruling 27); Notes carry `slides_note` | page too; workbook tables unchanged, Notes without the left-off sentence | READ | agree; Notes get plan10's sentence |
| 16 | the record | nothing for pages | nothing for pages (`grep -c "left_off\|page_size\|slides" session_payload.py` → 0, testimony) | READ | agree. A restore re-lays the deck; a crowded 2.4.0 deck reopens on K slides |
| 17 | the oracle | `slides_faults` in `page_space_oracle.py` (P4o owns the three page-space files, then D2b' in sequence) | NEW `deck_oracle.py` (d.1-d.17), P0, G1; page oracle untouched | READ | planP's separate module (no file shared with D2b; it carries d.14 LAW 1 extras, d.16 counts, d.17 words) PLUS from plan10: `slide_small` (no page under 5.0 / 7.0 — planP has NO such rule: d.6 checks equality only), `slide_pair` (Compare), `slide_minimal` (fewest K by the layout's own trial, said not independent) in place of planP's next-fit `room_left`; d.12 amended (item 1) |
| 18 | the shelved 2.3 work (ruling 9: "rebuilt on top") | not read | read (map-23): 2.3 built NO product code (`git diff 88fd0cf8 580e652e -- src` empty); its instruments run on H (`229 passed, 444 skipped`) | map-23 testimony (not re-run here) | REUSE: `deck_oracle.py`'s shapes and `test_onepager_deck.py`'s twin pattern + skip-line census (P0), the 49 deck cases (re-typed), the names `Deck`/`build_deck`/`onepager_deck`, D2 (one size per deck — item 6), D4 (one timescale, "slide k of n"). NOT: the page-oracle port (6 conflict hunks, union merge `202 failed`), format 3, the 7-pt floor (ruling 28 is 5.0), 11 x 17 ("Later"), change-log slides (LP7 out), and 2.3's "break between swimlanes" where it costs a slide (item 4) |
| 19 | POLARIS²'s One-Pager | stays one slide behind the switch (b.10, LEAD Q1) | stays on the old seam (b.9, O-P2 default A) | the operator, ~01:20Z (S9-lead): "Give it extra slides too" | BOTH OVERTURNED. The work is below — neither plan has it |

## WHAT POLARIS²'s INCLUSION ADDS (in neither plan)

THE PAGES' SURFACE (READ in my copy): POLARIS² draws ONE `#opHost` / `#opcHost` from ONE `#opData` blob (`web/onepager.py`
`_onepager_body` L663-753; `web/onepager_compare.py` `_onepager_compare_body` L806-913); its painters boot one host
(`static/onepager.js:198 document.getElementById("opHost")`, `onepager_compare.js` the same); `SFOnePagerLinks.wire(host, "op")`
links two clicked items on that host (`onepager_links.js`); `chartframe.js` gives each `.chart-host` the ▦ DATA / ⤓ EXCEL / ⛶ ENLARGE
toolbar; the read-me says "What you see is the slide: 16:9" and "⤓ POWERPOINT exports the same slide" (`web/onepager.py:657`);
`left_off_block` / `#opLeftOff` "Rows left off the slide — N". Its routes (`web/app.py` L4312-4480) only call the SHARED actions
(`op_actions.onepager_pptx`, `compare_pptx`, `onepager_workbook`, `compare_workbook`); POLARIS² has no One-Pager PDF route.

1. FILES (src): `web/onepager.py` and `web/onepager_compare.py` page bodies (K pages in the blob; the left-off block gone; the read-me
   and button words; `links_list` "drawn" over the deck) — the SAME files Pa owns: a second owner in sequence (after Pa), or Pa's
   brief grows; `static/onepager.js`, `onepager_compare.js`, `onepager_links.js` (a pager or K hosts, linking on the page shown,
   print every page) — D2p owns the first two in plan9/plan10, so this comes AFTER D2p; `static/app.css` (the pager, print of K
   pages); `chartframe.js` only if one toolbar per page is wrong (READ first). `web/onepager_actions.py`: the OLD actions become the
   deck actions for BOTH programs (no `deck_*` twins), so `web/app.py` need not change — good, because the frozen POLARIS PRs #748 and
   #751 touch `web/app.py` (REST `pulls/{n}/files`, run here) and none touches the One-Pager files.
2. TESTS THAT MOVE (grep in my copy): left-off pins in `tests/web/test_onepager_surface_uid.py` (25 lines), `test_onepager_change_log_
   complete.py` (9), `test_onepager_window_page.py` (2), `test_gantt_consistency.py` (1); the headline pin `test_onepager_page.py:77`
   "… on one slide"; the one-blob readers (`opData`/`opHost`/`opcHost`): `test_onepager_browser.py`, `_caption_browser.py`,
   `_compare_page.py`, `_data_date.py`, `_links_browser.py`, `_page.py`, `_page_space_browser.py`, `_window_page.py`. Each moves BY
   NAME, red first. The 41 `tests/reports` pins ruling 28 moves on the SHARED default (plan10 (f)) HOLD only if the old functions stay
   as they are (item 8); they then pin code no product calls — the lead says keep or retire, by name.
3. NEW TESTS: POLARIS²'s page with K = 2 (both pages, the pager, linking on page 2, print = K sheets with the CUI banner on each —
   LAW 1, the lead's model checks this), POLARIS²'s .pptx of K slides through its own route, its headline "on K slides" (NUMBERS),
   the design system's DoD on the pager in all four themes (console / daylight / apollo / jarvis — not LODESTAR's four views).
4. SUB-STAGES (proposed): `Pq` (POLARIS² page model: the two page bodies, after Pa in the same group order as Px — owns
   `web/onepager.py`/`web/onepager_compare.py` after Pa) and `Pj` (POLARIS²'s three JS + `app.css` + its browser tests, after D2p,
   beside Pb — no shared file); Px's brief changes (the old actions become the deck for both); Pe's render judge covers POLARIS²'s
   painters too (the five-painter agreement per page).
5. A RULING OWED (NUMBERS): does POLARIS² take ruling 28's 5.0-pt floor? "Give it extra slides too" answers pagination, not the
   size; one deck function for both programs means the same floor (DEFAULT, cheap to reverse: one constant per program). Also owed
   at close-out: POLARIS²'s own release (product version, ADR, wheel and installers — the `session-close` skill) since a shipped
   POLARIS² behaviour changes in LODESTAR's PR, and ADR-0545's F4/F6 reversed for POLARIS² too.

## FINDINGS FOR THE LEAD (outside the two plans' disagreements)
- F-1 (the prototype trap, j3c): a ruling-28 ladder written as `EMERGENCY = FLOORS[0]` lands every list at 5.0 pt (5 tasks: 14.00 →
  5.00). Pin it: a 5-task list keeps its 14-pt label on the deck path; a mutant with that equality goes red by name.
- F-2 (pre-existing, made common by deck-wide colours): the LODESTAR band hue is `PAL[index % 6]` (`lodestar_slide.js:56`) and the
  chip `PAL[(color % 6)]` with `color = li % LANE_COLORS` (= 10, `onepager.py:1563`, `:3523`) — they differ for lane index ≥ 10 (10 →
  band 4, chip 0). Both plans give later pages deck-wide indexes; a many-lane deck's page 2 would show wrong chip colours. UNVERIFIED
  by eye (no render here) — Pe renders it. (map-23 named it; neither plan fixes it.)
- F-3: plan10's one-page measures (59 / 54 rows, 114/117 need pages) and planP's (526/122) disagree only by the 5 cases of item 1 and
  by the 3 chips cases of item 3 — j1 reconciles them.
- F-4 UNVERIFIED here: Compare's split counts (j2/j3 are Timeline only); risks and links in the split trials (ignored by my probes);
  every render; the size search's time on the real L2 Handoff with 4 extras (LP11).
