# PLAN-R (LODESTAR 2.5.0) — ONE plan from plan10 (A174), plan9-L6 and planP (A175), as the two judgements ruled

Planner `R-merge`, session 9 (A175's reconcile workflow), 2026-12-06 from 01:40Z (`date -u`). Model: Opus, NOT the lead's Fable —
every NUMBERS and LAW 1 line below stays marked for the lead's Fable check (stage E). PLAN ONLY: no product code, nothing in M
edited, no git write. B = `/tmp/claude-0/s/015439778365/scratchpad/build`. Tree: `$B/scratch/R-merge/t` = `git -C $M archive HEAD src
tests tools pyproject.toml lodestar` at HEAD `1425f526` (import proven: `…/scratch/R-merge/t/src/schedule_forensics/__init__.py`;
`git diff --stat 1807d003 HEAD -- src tests tools lodestar pyproject.toml` → empty, so every line the plans printed on `1807d003`
is about this tree). Notes `$B/notes/R-merge.md`; probes `$B/scratch/R-merge/probes/`.
INPUTS (read whole): `$B/planR/JUDGE-D.md`, `$B/planR/JUDGE-P.md`; plan10 = `docs/STATE/lodestar-2.4-build/wip/notes/session8/plan10/
PLAN-10.md` (+ `_COMMON-10.txt` head); A175 = `$B/plan9/REVISION-D2a-L6.md`, `$B/plan9/briefs/D2a-r2.md`, `$B/planP/P-PLAN.md`,
`$B/planP/briefs/P0.md`, `_COMMON-P.txt`, `$B/plan9/briefs/_COMMON-D2.txt`, `D2t.md`; CONTRACT rulings 19-28 and D6; S8-lead's
last entry, S9-lead's last entries. Briefs of G1: `$B/planR/briefs/` (`_COMMON-R.txt`, `D2a.md`, `P0.md`, `D2t.md`).
AMENDED by R-fold (2026-12-06) after R-attack: every change is marked `[RA-nn]`; the rulings are section 8, the lead's
decisions after the attack section 9.

## 1. THE MERGED DESIGN (what stands, by name; only the deltas are written out)

### 1.1 The finished part of a bar (stage D2) — JUDGE-D rows 1-12
- MECHANISM = plan10 PLAN-10 b.2's FRACTION, computed once per task: `done_part = (Stop − Start) / (Finish − Start)` of the file's
  INSTANTS (wall-clock), 6 places; `≤ 0` → none; `≥ 1` → `1.0`. NO `"walk"` branch, no `PROGRESS_END`, no `walk_through`, no
  sub-stage W (JUDGE-D row 3: the operator chose "At the Stop date"). Set ONLY for a non-summary, non-milestone task with
  `0 < % < 100` and a stored Stop (JUDGE-D rows 4, 8). Computed in `web/lodestar_schedule.py` (`_done_part`, beside
  `_stored_dates` — the place A175's `_stop_date` stood), never in the layout. NUMBERS.
- IN-SUITE WITNESSES (NEW, executed here — `probes/wit.py` on the COMMITTED SSI pair `_ssi()`, which IS Large Test File and its
  leveled twin; no Java): UID 4593 `1.0 % … Stop 2025-02-07 17:00 … 0.002597` (A175's date rule draws it NOT STARTED, the fraction a
  sliver: JUDGE-D row 1's case, now a test); UID 6997 `51.0 % … 0.737582` (prior) / `49.0 % … 0.712773` (current) — the legend case;
  UID 4136 `80 % 0.275048` / `83 % 0.276462`. Census: `non-summary with Stop 108`, `summaries in progress 162` (TASKS; 161 of them
  are ITEMS — UID 0, the project summary, is left out [RA-06]), `complete summaries 117 items 117` [RA-03], `frac min 0.002597
  max 0.996289`, none `≤ 0` or `≥ 1`. [RA-01] Two more COMMITTED fixtures carry the cases the SSI pair lacks (R-fold `ra01.py`): the
  24-hour `golden/ssi_hardfile_24h_uid155/Hard_File_updated4_24h.mspdi.xml.gz` — UID 267 at 99 % with Stop == its Start → fraction
  `0.0` → NOTHING shaded; UIDs 302 / 385 at 99 % with Stop == Finish → `1.0` (whole bar, no mark, no check); UID 389 `0.75` — and
  `golden/fuse_ltf/Large_Test_File2.mspdi.xml.gz` — UID 6997 at 52 % → `0.091498` (A174's "52 %, 9 % shaded"). D2a tests them.
- THE LAYOUT (A175's exactness and time-space decision applied to the fraction — JUDGE-D rows 1, 7): `shade_part(milestone, percent,
  done_part)` = None for a milestone / no percent / `≤ 0`; `1.0` at `≥ 100`; else `done_part`. `shade_shows(start, finish, part,
  window)` decides in DAYS, scale-free, in `scene()` (the legend) and again in `draw()` (the span) — one function, the same inputs.
  `progress_x(part, a, b, drawn)` = `drawn[1]` EXACTLY when `part >= 1.0`; else `a + part·(b − a)` on the UNCUT bar `a = x_of(start)`,
  `b = max(x_of(finish), a + 3)`, clamped to `[drawn[0], drawn[1]]`. A one-day (3-pt) bar is shaded `a + part·3` (RECHECK row 67
  does not arise). THE ONE CORNER: a 3-pt-floored bar cut at a window's left edge, where days and points can disagree — ONLY as "days
  say hidden, points a sliver" (the floor only widens the bar); the days decide (nothing drawn). It never occurs on the SSI pair (0 of
  29,376 windowed bars — R-attack, re-run by R-fold) — a HAND-BUILT test (a two-calendar-day bar starting the day before a 365-day
  window, part 0.9) [RA-07] (L-2).
- 100 % SUMMARIES (a collision NEITHER judgement saw — `notes/R-merge.md`): with the record cell only on rows that carry a fraction
  (JUDGE-D row 9) the restore cannot tell a complete summary from a complete task (the record has no summary flag), so the layout
  shades `≥ 100 %` from the PERCENT for every item (A175) and an in-progress summary draws nothing (plan10). L-1. COUNT [RA-03]: 117
  complete summary items in EACH SSI file are shaded whole under this default — where MS Project's Gantt Chart view draws NO progress
  on any summary (JUDGE-D row 4; only Tracking Gantt does, to `Summary Progress`).
- FIELDS: `OnePagerItem.done_part: float | None = None` (LAST); `CompareRow.current_percent`, `current_done_part` (LAST, the matched
  row BY KEYWORD, a test on a MATCHED row — L6A-F1); `Placed` / `PlacedCompare` gain LAST `progress`, `progress_x`, `slack`,
  `done_part` = `ADDED_2_5_ITEMS` (A175's Q-L6-1 shape with plan10's value: the oracle D2b recomputes `progress_x` from it).
- THE RECORD (plan10's VALUE in A175's FORM — JUDGE-D row 9): `VALUES_WIDTH = 12`, header `"Done part"`; the 12th cell ONLY on a row
  whose item carries one (`repr` of the float), every other row ELEVEN cells as today (the Z1/Z2/Z3 export digests and the operator's
  test build hold — L6A-01); refusals by name: L5's range, L6A-08's "no export writes", a done part that is not a number in `(0, 1]`,
  one no export writes, one on a row not `0 < % < 100`, one on a milestone row, a thirteenth cell. The cell is parsed by `float()`
  in a `try` (not the percent's `_NUMBER`, under which `".5"` would be refused as "not a number") [RA-05]. LAW 1 (D-3 as A175 ruled it):
  the cell travels for every in-progress task of BOTH documents, PRIOR's included.
- THE WORDS: `PROGRESS_LEGEND` — NEITHER plan's "Shaded: % complete" (JUDGE-D row 6: UID 6997 51 % done, 74 % shaded); default
  `"Shaded: work done through the Stop date"`, the OPERATOR's to change (question 1); CONTRACT D6's literal is the lead's to amend.
  A175 L6A-02's `_from_shapes` sentences for a deck that lost its record (finished parts instead of Stop dates; LAW 1: words only) —
  on a Compare deck ONLY when CURRENT is a schedule (Compare shades CURRENT only; a PRIOR-schedule / CURRENT-Excel deck's sentence
  stays HEAD's: `SAID_MIXED_THE_OTHER_WAY` does not move — R-fold prototype `3 failed, 22 passed`) [RA-09].
  plan10 b.6's no-Stop sentence FELL here (QC-3, `notes/R-merge.md`): a schedule document's notes are written ONLY from what the
  record carries so that a restore says what the live document said (`schedule_sentences`' docstring, G35), and the record cannot
  tell a task with no Stop from an in-progress summary (161 items in each SSI file) — L-6.
- UNCHANGED from plan9 as both sides keep it (JUDGE-D row 11): `extras_text`, `slack_run`, `slack_legend` + L3 (WITH plan9 b.5's
  "target_name non-empty" clause, which PLAN-R's first brief dropped: an undrawn target read "driving slack to  (working days)"
  [RA-04]), `format_value_days`,
  the day-length sentence, the done MARK (L2), the tone rule (`_COMMON-D2.txt` "THE TONE RULE"), plan9 D2-PLAN (b.4)-(b.7).
- UNVERIFIED and load-bearing (JUDGE-D row 2): whether MS Project rounds its PROGRESS bar to whole days (all 32 Gantt views of the
  three files round bars; Learn says the default is True). Default: unrounded. If one screenshot shows rounding, ONE function
  (`_done_part`) changes; nothing else.

### 1.2 More than one slide (stage P) — JUDGE-P rows 1-19, built on planP P-PLAN (b) with these amendments
- THE SEAM = planP b.1 / b.12 (`Deck`, `build_deck`, `build_compare_deck`, `deck_json`, `onepager_deck`, `onepager_compare_deck`,
  `deck_lanes/links/link_notes/notes`, `CONTINUED`, `slide_of`, `DECK_FLOOR`, `DECK_LADDER`, `ON_SLIDE_REASON`) — for BOTH programs
  (JUDGE-P row 19: the operator, "Give it extra slides too"). plan10's `paged` switch and planP's "POLARIS² keeps the old seam" both
  FALL. The OLD functions (`build_layout`, `build_compare_layout`, `settle_capacity`) stay unchanged as the home of the released pins
  (`SWITCH_OFF_POPULATION_SHA256`, `_MAIN_BYTES`, the 38 behaviour pins plan10 (f) lists) and of the deck's one-page trial (L-11).
  The OLD export actions (`onepager_pptx`, `onepager_pdf`, `onepager_workbook`, `compare_*`) BECOME the deck's for both programs —
  no `deck_*` twins, so `web/app.py` does not change (open PRs #748 / #751 touch `app.py`, none the One-Pager files — JUDGE-P).
- ONE PAGE FIRST (JUDGE-P row 1, plan10 b.1's DEFINITION): one page iff the size ladder whose LAST check is exactly `(7.0, 5.0)`
  fits with the chips kept → 531 of 648 one page, 117 paginate. planP F2's byte pin stays on the 526 (old seam fits at ≥ 5.0 pt);
  the 5 lists drawn at 4.6 pt today that fit at 5.00 (`timeline-228`, `compare-030`, `-066`, `-084`, `-282`) are ONE page, NOT
  byte-equal, pinned by name. TRAP F-1 (JUDGE-P): a ladder written `EMERGENCY = FLOORS[0]` lands every list at 5.0 pt — pinned
  (a five-task list keeps its 14-pt label). NUMBERS.
- THE COUNT AND THE CUT (row 2): FEWEST slides (plan10 b.3's fill); when cutting only between whole swimlanes gives the SAME count,
  cut there (plan10's `"free"`; `"always"` not built). Inside a cut swimlane: planP's longest DATE-ordered prefix (b.3, prefix-
  stable: `differing 0` / Compare `1484 … 0`). Risks ride with their swimlane. No "fewest continued swimlanes" search (L-9).
- ONE TEXT SIZE PER DECK (row 3, planP b.3 "ONE SIZE PER DECK", `DECK_LADDER` from 5.0 pt up). CHIPS NEVER YIELD (row 4, planP
  [PT-01]). "(continued)" on `Lane.name` AND its chip, every DATA write bare by `Deck.continued` (row 7, planP b.3 [PB-02/PT-02]) +
  plan10's caution test (a real swimlane named "X (continued)"). Colours by DECK index (both). Same timescale on every page (both).
- WORDS AND COUNTS: headline `slide_sentences(…, slides=K, lanes=deck_lanes)` (row 9, planP b.5 — ZF-09 for both programs; NUMBERS);
  subtitle counts = the deck's (row 10); the UNION of both GONE lists (plan10 b.6, planP [PT-13]) and plan10's n-slides sentence as a
  deck note and in the Excel Notes, worded for one size per deck: "This schedule needs K slides so that its labels stay readable (at
  least 5.0 pt): every flagged task is drawn once." (list / comparison variants; the operator's to reword).
- LINKS, DECK, PDF, EXCEL (rows 12, 14, 15): planP b.3 LINKS / b.7 + plan10 b.7's `docProps/app.xml <Slides>n</Slides>` and its
  released-reader run (2.2.2 / 2.4.0 read a K-slide deck). The record does not change for pages (row 16).
- THE ORACLE (row 17): planP's separate `tests/reports/deck_oracle.py` (d.1-d.17) with d.11 `room_left` re-worded for FILL and
  ADVISORY on the population, d.12 AMENDED (531 / 526 / the 5 by name), PLUS plan10's `slide_small`, `slide_pair`, and
  `slide_minimal` (the layout's own trial, said NOT independent, wired by Pa).
- THE BROWSER (row 13): planP b.6's PAGER, one page at a time (DEFAULT — the operator's question 2); print every page counted by
  `page.pdf()` sheets AND plan10's re-pin of the one-sheet print pins by name. POLARIS²'s page: `#opData` / `"layout"` stay page 1,
  a NEW page-list blob only when K ≥ 2, so a page whose script is not yet paged still draws page 1 (no broken step between Pq and Pj).
- 2.3 (ruling 9; JUDGE-D row 12, JUDGE-P row 18): REUSE planP's list (deck oracle shapes, twin pattern, skip-line census, 49 deck
  cases, names); NOTHING for D2 (2.3 drew no progress).
- OUT: ruling 16; 11 x 17 ("Later"); change-log continuation slides (LP7); A174's "nothing under 5.0 pt" reading (L-7).

## 2. THE ORDER — 13 sub-stages in 6 groups (one owner per file per group; a file owned in two groups is owned in sequence)

| group | id | one line | OWNS (src; tests) | after |
|---|---|---|---|---|
| G1 | D2a | the finished part as a fraction; extras; slack run; record cell; lost-record words | `reports/onepager.py`, `reports/onepager_compare.py`, `reports/schedule_slack.py`, `reports/session_payload.py`, `web/onepager.py`, `web/lodestar_schedule.py`, `web/onepager_actions.py` (`_from_shapes` only); `tests/reports/test_onepager_date_runs.py`, `test_onepager_window.py`, `test_onepager_schedule_model.py`, `test_session_payload_schedule.py`, `test_deck_fallback_schedule.py`, NEW `test_onepager_progress_layout.py`, NEW `test_session_payload_done_part.py` | HEAD |
| G1 | P0 | the deck oracle, twins, deck population (tests only) | NEW `tests/reports/deck_oracle.py`, `deck_population.py`, `test_onepager_deck.py` | HEAD |
| G1 | D2t | the done tones (CSS tokens) | `web/static/lodestar_tokens.css`, `web/static/sf-themes.css`; `tests/web/test_onepager_bar_ink.py` | HEAD |
| G2 | Pa | `Deck`, `build_deck`, `build_compare_deck`, the 5.0 ladder, fill + lane-whole cut, one size per deck, chips kept, "(continued)", deck colours, deck notes/links, `slide_sentences(slides=, lanes=)`, the seams; wires `slide_minimal`; K census per case | `reports/onepager.py`, `reports/onepager_compare.py`, `web/onepager.py` (the seam + `slide_sentences` only), `web/onepager_compare.py` (the seam only); `tests/reports/test_onepager_deck.py` (skip lines only), `tests/reports/deck_population.py` (the `trial` wiring only), NEW `test_onepager_deck_layout.py` | D2a, P0 |
| G2 | D2b | the page oracle's progress rule from `Placed.done_part` (uncut bar from the item's dates and `t0/t1/x0/x1`; window left from `t0`, D-5; shading past the data date no fault) | `tests/reports/page_space_oracle.py`, `page_space_painters.py`, `page_space_population.py` (NEW `schedule_cases()`), `test_onepager_page_space.py`, NEW `test_onepager_progress_oracle.py` | D2a |
| G2 | D2c | the exporters' span, mark, run, legend (plan9 KEPT) on the fraction fixtures | `reports/pptx.py`, `reports/pdf.py`; `tests/reports/test_onepager_painters.py`, NEW `test_onepager_progress_exports.py` | D2a, D2t |
| G3 | Px | K slides / K pages for BOTH programs through the OLD action names; `<Slides>n</Slides>`; restore of a K-slide deck; bare lane in the alt text; Excel Notes sentence; `_from_shapes` "past what one slide holds" gone; the export halves of every left-off pin (LODESTAR and POLARIS²) | `reports/pptx.py`, `reports/pdf.py`, `reports/pptx_read.py`, `web/onepager_actions.py`, `lodestar/server.py` (export routes); `tests/lodestar/test_lodestar_schedule_words.py`, `tests/reports/test_deck_fallback_schedule.py`, the POLARIS² files whose EXPORT halves move (`tests/web/test_onepager_surface_uid.py`, `_change_log_complete.py`, `_window_page.py`, `_page.py` — the builder greps and lists), NEW `tests/reports/test_onepager_deck_exports.py` | Pa, D2c |
| G3 | D2p | the browser painters' span/mark/run (plan9 KEPT) + F-2 (band hue = chip hue for lane index ≥ 10) | `web/static/lodestar_slide.js`, `onepager.js`, `onepager_compare.js`, `lodestar_studio.css`, `app.css`; `tests/lodestar/test_lodestar_page_space_browser.py`, `tests/web/test_onepager_page_space_browser.py`, `tests/lodestar/test_lodestar_studio_browser.py`, NEW `tests/lodestar/test_lodestar_progress_browser.py` | D2b, D2c |
| G4 | Pb | the LODESTAR studio on the deck: pager, keys, full screen, print every page, `/api/state` `pages`/`continued`/`more`, headline K, notices, the page halves of the LODESTAR left-off pins | `web/lodestar_studio.py`, `web/static/lodestar_studio.js`, `web/static/lodestar_studio.css`, `lodestar/server.py` (`/api/state`, `/api/preview`); `tests/lodestar/test_lodestar_{schedule_words,surface_uid,schedule_card,schedule_page,change_log_complete,studio_api,studio_browser}.py`, NEW `test_lodestar_deck_studio.py`, `test_lodestar_deck_browser.py` | Px, D2p |
| G4 | Pq | POLARIS²'s page model: K pages in a NEW blob (page 1 stays `#opData`), the left-off block gone, read-me and button words, `links_list` "drawn" over the deck, headline K | `web/onepager.py` (page body), `web/onepager_compare.py` (page body); the POLARIS² non-browser page pins (`tests/web/test_onepager_surface_uid.py`, `_change_log_complete.py`, `_window_page.py`, `_page.py`, `_compare_page.py`, `_data_date.py`, `test_gantt_consistency.py`), NEW `tests/web/test_onepager_deck_page.py` | Px |
| G5 | Pj | POLARIS²'s scripts: the pager, linking on the page shown, print of K pages | `web/static/onepager.js`, `onepager_compare.js`, `onepager_links.js`, `app.css` (`chartframe.js` only if READ shows one toolbar per page is wrong — then owned too); the five POLARIS² browser files, NEW `tests/web/test_onepager_deck_browser.py` | Pq, D2p |
| G5 | D2e | plan9's page line + the five-painter judge per slide | `web/lodestar_studio.py`, `tests/reports/test_onepager_painters_render.py`, NEW `tests/lodestar/test_lodestar_progress_page.py` | Pb |
| G6 | Pe | the deck render judge (five painters per page, both programs, all LODESTAR views and POLARIS²'s four themes), LAW 1 per page/sheet, F-2 by eye, the real-file look; then the full gate, the 3.10 file, the archive `--check` | NEW `tests/reports/test_onepager_deck_render.py`, NEW `tests/lodestar/test_lodestar_deck_page.py`, NEW `tests/web/test_onepager_deck_render.py` | Pj, D2e |

WHY THIS ORDER (each a claim the shared-file script below checked): D2a before Pa (the same `scene/pack/draw` lines; one merge
direction — planP's argument); P0 and D2t beside D2a (tests only / CSS only). D2's per-slide painting before P's containers in the
same file (D2c G2 → Px G3; D2p G3 → Pj G5): no painter reworked twice. Px before Pq / Pb: the POLARIS² and LODESTAR test files that
pin left-off on BOTH an export and a page are owned for their export halves by Px (G3), then for their page halves by Pq / Pb (G4),
by name — planP [PB-05]'s pattern. Pq before Pj (the scripts need the page list). D2e after Pb (both own `lodestar_studio.py`); Pe last
(it judges every painter of both programs). plan10's G1/G2 "paging first" argument (D2's population tests written twice) does not
bite here: D2's population is the page oracle's (D2b), which judges per page and is reused by d.1 unchanged.
SHARED-FILE CHECK (by hand over the table above; the lead re-runs it over the briefs' OWNS blocks as each group's briefs are
written): G1, G2, G3, G4, G5, G6 — no file twice inside a group.

## 3. THE REGRESSION SET, per group (after the carry-in; one pytest at a time; LODESTAR_PYTHON310 set)
- EVERY group: `python -u -m pytest tests/reports tests/lodestar tests/web/test_monolith_split_contract.py -k "not pdfdetach" -q -p
  no:cacheprovider` (S9-lead on `49dad5fc`: "4227 passed, 1 skipped, 2 deselected in 1316.71s") PLUS the twelve POLARIS² non-browser
  files (`tests/web/test_onepager_{bar_ink,change_log_complete,compare_page,data_date,file_name_cut,links_page,matching_notice,page,
  resume_review,surface_uid,window_page}.py`, `tests/web/test_gantt_consistency.py`) — D2a already edits `web/onepager.py`, which
  POLARIS²'s page imports. The tripwire `tests/reports/test_record_2_2.py` ("22 passed") is inside it; red = STOP. Run it in a
  WORKTREE (it carries `00_REFERENCE_INTAKE/`): in a `git archive` copy `tests/lodestar/test_lodestar_server.py` reads `34 failed, 162
  passed, 1 skipped` on HEAD itself — environment-only there, never in a worktree [RA-08].
- G1 also: `SWITCH_OFF_POPULATION_SHA256` unmoved; Z1/Z2/Z3's six export digests unmoved (D2a's test); the archive rebuilt by the lead
  (`python tools/lodestar/build_lodestar.py`, then `--check`) — D2a changes seven members, D2t one.
- G2 also: the 648 deck population through P0's oracle (skips deleted by Pa) and F2 (526 byte-equal); `test_onepager_page_space.py`.
- G3 on: the five POLARIS² browser files (`tests/web/test_onepager_{browser,caption_browser,compare_browser,links_browser,
  page_space_browser}.py`), one at a time (environment-only reds: `caption_browser …[3]` / `[40]`); the released-reader run (2.2.2 /
  2.4.0 under 3.10 `-I`) on a K-slide deck of THIS writer.
- G6: CLAUDE.md "Commands" whole (ruff, ruff format, mypy, bandit, pytest -q, node --check), `pytest -m parity`, the Python 3.10
  file, `build_lodestar.py --check`.

## 4. WHAT THE LEAD MUST DECIDE (each with the default the briefs build)
- L-1 a COMPLETE SUMMARY is shaded whole from its percent (and checked, as HEAD already checks it); an in-progress summary draws
  nothing — DEFAULT yes. COST of the default [RA-03]: 117 complete summary items per SSI file shaded whole, where MS Project's Gantt
  Chart draws no summary progress (ruling 24 "match how Microsoft project does it" pulls the other way). (No-shade-at-100 % needs a
  record carrier for "summary": the record's shape cell holds only `milestone` / `task` — `lodestar_schedule.py` `shape=` — so a new
  cell, or a third shape word, on every complete-summary row; how the 2.2.2 / 2.4.0 readers take a third shape word is UNVERIFIED.)
- L-2 the window decision in days, `progress_x` clamped to the drawn bar; the floored-bar corner named in a HAND-BUILT test (0 on
  the SSI pair; the only disagreement is days-hidden / points-a-sliver, and the days win: nothing drawn) [RA-07] — DEFAULT yes.
- L-3 `PROGRESS_LEGEND = "Shaded: work done through the Stop date"` until the operator answers question 1 — DEFAULT yes; CONTRACT D6
  amended by the lead.
- L-4 the record's "Done part" cell as in 1.1 (only when set; the six refusals); LAW 1: PRIOR's rows carry it (A175 D-3) — DEFAULT
  yes; CONTRACT G10 / G26 / G44 ("eleven cells") amended by the lead. NUMBERS / LAW 1 for Fable.
- L-5 a deck that lost its record NAMES the lost finished parts (A175 D-1 (a)) — on Compare only when CURRENT is a schedule
  [RA-09]; the alt text gains nothing — DEFAULT yes.
- L-6 plan10's no-Stop sentence: DEFAULT DROPPED (it cannot be restored — G35; see 1.1). Alternative: a derivable sentence ("N
  in-progress tasks are drawn without shading: the file stores no Stop date for them, or they are summary tasks"), which counts every
  in-progress summary too.
- L-7 ruling 28 binds the TASK LABEL only (lane names keep 4.5 pt, the subtitle its size: 31 one-slide subtitles under 5.0 pt cannot be
  mended by pages — JUDGE-P row 2) — DEFAULT yes. NUMBERS.
- L-8 POLARIS² takes the same 5.0-pt floor (one deck function) — DEFAULT yes; one constant per program if reversed.
- L-9 the cut: fewest slides; whole swimlanes when free; no "fewest continued swimlanes" search — DEFAULT yes (Pa measures its cost
  and reports; adopt only on the lead's word).
- L-10 d.12: 531 one page, F2's byte pin on 526, the 5 by name — DEFAULT yes. NUMBERS.
- L-11 the old seam and its 41 `tests/reports` pins kept unchanged (no product caller but the deck's one-page trial) — DEFAULT keep.
- L-12 F-2: `lodestar_slide.js`'s band hue reads the same number as its chip (`color`), red-first on an 11-lane slide (D2p); Pe looks
  — DEFAULT yes. UNVERIFIED by eye.
- L-13 POLARIS²'s own release at close-out (version, ADR, wheel and installers; ADR-0545's F4/F6 reversed for POLARIS² too) — stage F.
- L-14 [RA-02] POLARIS² DAYLIGHT's done tone: THE TONE RULE gives a DARKER tone on 7 of 10 hues (1, 3, 4, 7, 8, 9, 10 — white inside
  ink), against ruling 22's "a lighter shade" (every LODESTAR view and the other three POLARIS² themes: lighter). DEFAULT: the rule as
  written (the inside ink keeps 4.5:1; D2t pins the census so a change moves one named pin) until the operator answers question 3.
  Alternatives (R-fold `ra02.py`): (b) 35 % toward white + BLACK ink over the done part (6.44-8.32:1; the painters split a label's
  ink at the done point — D2b/D2c/D2p cost); (c) the largest whitening per hue that keeps white ink at 4.5:1 (3-19 %; separation as
  low as 1.055, so only the thin line tells them apart); forcing 35 % lighter with white ink is OUT (2.52:1). NUMBERS.

## 5. WHAT WAITS FOR FABLE (stage E — the lead's own model; nothing below merges into a release before it)
NUMBERS: `_done_part` (the instants, 6 places, the clamps) and the witnesses 0.002597 / 0.737582 / 0.276462, the committed 24 h
file's 0.0 / 1.0 / 1.0 / 0.75 and Large Test File 2's 0.091498 [RA-01]; the 117 / 161 counts [RA-03, RA-06]; L-14's tones [RA-02]; `shade_shows` /
`progress_x` and the floored corner; the tones (D2t); the slack run and legend (D2a items 5-6); the 531 / 526 / 117 counts, the 5 by
name, the size ladder and the K census; one size per deck; the headline and subtitle counts on K pages; the change-summary box per
part; MS Project's rounding (UNVERIFIED until a screenshot). LAW 1: the record's "Done part" for PRIOR's rows; the `_from_shapes`
sentences; extras only for selected fields on every page (d.14); cross-page link notes; `/api/state` `pages`; the
marking strips and source line on every slide, page and printed sheet of both programs. Ruling 16 stays OUT.

## 6. QUESTIONS FOR THE OPERATOR (plain words, three)
1. The shaded part of a bar now shows the work done up to the task's Stop date, the way MS Project draws it. It is not the
   % complete number: one task is 51 % complete and its bar is 74 % shaded. What should the key on the slide say? Our default:
   "Shaded: work done through the Stop date". (If you can, a screenshot of that task — Unique ID 6997 in Large Test File — in MS
   Project's Gantt Chart would also show us whether MS Project rounds the shading to whole days.)
2. When a One-Pager needs more than one slide, should the screen show one slide at a time with ◀ ▶ arrows (our default), or all
   the slides one under another?
3. [RA-02] In POLARIS²'s light "daylight" theme, 7 of the 10 swimlane colours are dark with white text on the bar. A lighter shade
   of those colours would leave the white text hard to read. Which do you prefer for the finished part there: (a) a DARKER shade
   (our default — the text stays easy to read, but it is not "lighter"); (b) a lighter shade with the text turned black where it
   crosses the finished part; or (c) only a slightly lighter shade, so faint that the thin "done" line does most of the work?
   (LODESTAR's own views, and POLARIS²'s other three themes, already get a lighter shade.)

## 7. UNVERIFIED (carried)
MS Project's rounding of the progress bar; that MSPDI `Stop` is the Gantt's `Complete Through`; the floored-bar corner's frequency
on REAL files other than the SSI pair (0 there [RA-07]); how a released reader takes a third shape word (L-1's alternative);
F-2 by eye; Compare's split counts at 5.0 pt (JUDGE-P's runs are Timeline); the deck's time on the real L2 Handoff with extras (LP11);
every render; the released readers' RESTORE of a K-slide deck; the 100 % summary count on the real files (L-1); the shared-file
check over the not-yet-written G2-G6 briefs.

## 8. R-ATTACK'S FINDINGS, RULED (R-fold, 2026-12-06; each evidence line RE-RUN by R-fold on its own `git archive` copy of HEAD
## `1425f526`, `$B/scratch/R-fold/t`; probes `$B/scratch/R-fold/probes/`; notes `$B/notes/R-fold.md`)

| id | kind | ruling | R-fold's printed line | folded into |
|---|---|---|---|---|
| RA-01 | GAP | ACCEPTED | `ra01.py`: `Hard_File_updated4_24h.mspdi.xml.gz 267 99.0 2026-10-27 13:00:00 2026-10-29 11:12:00 Stop 2026-10-27 13:00:00 0.0`; `302 … 1.0`; `385 … 1.0`; `389 67.0 … 0.75`; `Large_Test_File2.mspdi.xml.gz 6997 52.0 … 0.091498`; `ra01b.py`: 24 h `items 141` (all four items), LTF2 `items 2124` | 1.1 witnesses; D2a WITNESSES, item 3, NEW test `test_the_committed_24h_file_and_large_test_file_2_witnesses`, mutant cap, RETURN |
| RA-02 | GAP | ACCEPTED | `lighter.py`: `polaris:daylight darker tone on hues [1, 3, 4, 7, 8, 9, 10] \| if forced LIGHTER: min inside-ink ratio 2.52` (all other views `[]`); `ra02.py`: black ink on a 35 %-white tone 6.44-8.32; max whitening keeping white ink 4.5: 3-19 % | NEW L-14, question 3; D2t BUILD 3 note + NEW test 6 (the census pin), RETURN |
| RA-03 | GAP | ACCEPTED | `census.py`: `complete summaries 117 items 117` (both files); the record's shape is only `milestone`/`task` (`lodestar_schedule.py` `shape=`) | 1.1 100 % summaries, L-1 (count + cost); D2a census test asserts 117 |
| RA-04 | NOTE | ACCEPTED | `ra04.py`: as briefed `'DS: driving slack to  (working days)'`; with the clause `'DS: driving slack to Unique ID 4 (working days)'` | 1.1 UNCHANGED line; D2a item 7 + its legend test |
| RA-05 | NOTE | ACCEPTED | `ra05.py`: `'.5'  _NUMBER: not a number between 0 and 1 \| float: no export writes` (also `'1E-06'`, `' 0.5'`) | 1.1 record; D2a item 8 (parser named: `float()` in `try`), refusal list + `"1E-06"` |
| RA-06 | NOTE | ACCEPTED | `census.py`: `in-progress summaries 162 items 161`, `left_out reasons {'project': 1}` | 1.1 census, L-6's count; D2a census test (161, never 162) |
| RA-07 | NOTE | ACCEPTED, EXTENDED | `corner_geo.py`: `{'bars': 29376}` (0 floored-and-cut, 0 DISAGREE); `ra07.py`: `x0 112.0 window 365d dur 1d part 0.9: days say False, points say True (raw 112.427 vs x0 112.000, floored True)` — the disagreement runs ONE way only, so D2a's "clamped to `p.x0` when the days say shown" asserted a case that cannot occur | 1.1 corner, L-2; D2a item 3 + the corner test (hand-built, teeth "decided by points") |
| RA-08 | NOTE | ACCEPTED | `pytest tests/lodestar/test_lodestar_server.py` in the archive copy: `34 failed, 162 passed, 1 skipped, 32 warnings in 187.41s` (`FileNotFoundError … 00_REFERENCE_INTAKE/mpp/Jacked Up Schedule 1.mpp`; the file is tracked: `git ls-files` prints it) | section 3; `_COMMON-R.txt` environment-only list |
| RA-09 | NOTE | ACCEPTED | prototype (Compare finished-part clause only when `"current" in marked`): `test_deck_fallback_schedule.py` `3 failed, 22 passed` (`[timeline]`, `[compare]`, `[current]`); pristine `25 passed` | 1.1 words, L-5; D2a OWNED line, item 9a, item 11, fallback test (+ the PRIOR-schedule pin) |

Counts: 9 findings — 9 ACCEPTED (one EXTENDED: RA-07), 0 IN PART, 0 REFUTED. Nothing BLOCKING. P0's brief is unchanged (no
finding is P0's; RA-08 reaches it through `_COMMON-R.txt`). OWNED lists after the fold: D2a's file list is unchanged (its
`test_deck_fallback_schedule.py` scope narrowed from four `SAID_*` constants to three); D2t's unchanged; P0's unchanged — G1 stays
disjoint.

## 9. WHAT THE LEAD MUST DECIDE — after the attack (defaults the briefs build; section 4 holds the reasons)
- L-1 complete summaries shaded whole from the percent; in-progress summaries nothing — DEFAULT yes (cost: 117 per SSI file, unlike
  MS Project's Gantt Chart) [RA-03]. NUMBERS.
- L-2 days decide the window; the corner hand-built; nothing drawn when the days say hidden — DEFAULT yes [RA-07]. NUMBERS.
- L-3 `PROGRESS_LEGEND = "Shaded: work done through the Stop date"` until question 1 — DEFAULT yes; CONTRACT D6 amended.
- L-4 the record's "Done part" cell (only when set; parsed by `float()`; the refusals by name); PRIOR's rows carry it — DEFAULT yes
  [RA-05]. NUMBERS / LAW 1.
- L-5 a deck that lost its record names the lost finished parts — Compare only when CURRENT is a schedule — DEFAULT yes [RA-09].
- L-6 no "no Stop" sentence — DEFAULT dropped.
- L-7 ruling 28 binds the task label only — DEFAULT yes. L-8 POLARIS² on the same 5.0-pt floor — DEFAULT yes. L-9 fewest slides,
  whole swimlanes when free — DEFAULT yes. L-10 531 / 526 / the 5 by name — DEFAULT yes. L-11 the old seam kept — DEFAULT keep.
  L-12 F-2 band hue = chip hue — DEFAULT yes. L-13 POLARIS²'s release at close-out — stage F.
- L-14 NEW: POLARIS² daylight's done tone darker on 7 hues (the rule as written) until question 3 — DEFAULT the rule [RA-02].
  NUMBERS.
- Also the lead's (not an L-number): `slack_legend` keeps plan9's non-empty clause [RA-04] — no choice, a fix.
