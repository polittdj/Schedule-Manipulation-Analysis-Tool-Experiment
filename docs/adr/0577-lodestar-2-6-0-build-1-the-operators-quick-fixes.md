# ADR-0577 — LODESTAR 2.6.0, build 1 of 3: the operator's quick fixes — each task named once in the change summary, the CUI marking at 9 pt, the Bright view by default, Compare's data date at the later status date, a typed data date set once, uniform swimlane bands, and the file on every task table

**Status:** Accepted by the lead (A187); the verifier's loop closed; the operator's test of the test build: see §11 · **Date:** 2026-12-19 · **Session:** A187 ·
**Branch:** `claude/lodestar-2-6-build1-17976450749403` (base `main` eefc4d65; head at drafting cb740af3) · **Ships:**
LODESTAR 2.6.0 (`web/lodestar_shell.py` `VERSION = "2.6.0"`; `lodestar/LODESTAR.pyz` rebuilt by
`python tools/lodestar/build_lodestar.py`: 2,029,361 B, 60 members, sha256
`e5fc245d1af168eea20f05bb9f6c3fed780ee8c66d07ef477cbbbc688543a138` at cb740af3) · package version: set by the close-out
(the integrator did not bump `pyproject.toml`) · **Amends:** ADR-0571 (Decisions 2, 4, 5, words W2 / W4 / W6 / W7 / W10,
DISCLOSED LIMITS 1 and 8; amendment block appended there) and ADR-0541 (§1; block at its head) · **Extends:** ADR-0575
(LODESTAR 2.5.0), ADR-0564 (the model and audit protocol, §2 below records the deviation), ADR-0576 (CI shards) · **Operator:**
David Politte · **Rulings:** the lead's, as listed in §4 (sources named there)

> **Evidence.** Paths are repository-relative. The probes, the builders' notes and the integrator's class diff live in the
> lead's scratchpad (`probes/`, `builders/{A,B,C}-NOTES.md`, `integ/`), which is not committed; each figure below is the
> probe's or the note's as printed, and the writer of this ADR re-ran only what §6 says it re-ran (QC-2: testimony carried,
> not re-verified).

## 1. Context

The operator's request of 2026-12-18 (`docs/STATE/lodestar-2.4-build/wip/notes/session20/NEXT-BUILD-REQUEST.md`, their
Word document, verbatim there) holds 13 changes. Their answers of the same day (same file) split the work into **three
builds, each delivered for their test**: build 1 the quick fixes (items 1, 3, 4, 5, 6, 7, 13), build 2 numbers and data
(2: the driving predecessor of each slipped task; 9: the Timeline from several schedules; 10: added fields to Excel
only), build 3 the interface (8: tasks added by hand; 11: swimlane colours; 12: the page under title-bar menus). **This ADR
is build 1.** Operator answers that shape it: 4 (the 9-pt marking applies to the PDF too), 5 (UID and schedule name in the
tables and the Excel export, not on every bar label), 2 ("most recent" = the file with the LATEST status date, not the last
uploaded).

The plan was `/root/.claude/plans/hashed-stirring-coral-of-d7a9a4ab-88e6-5ffe-81b1-932fdad63a87.md` (lead A187), with four
defaults the operator was asked to confirm: (1) "one task in a swimlane" = one CHANGED task in that swimlane's box; (2) the
marking is a fixed 9 pt; (3) Compare's data date is the later of the two status dates, even when it is the PRIOR's; (4)
"schedule name" = the FILE name, not the project title inside the file. The CI split that the plan put first is ADR-0576
(its own pull request).

## 2. The recorded deviation from ADR-0564

Fable 5.2 stood at 91 % of its week (the operator's word, 2026-12-18), so **build 1 ran on Opus 5.5, effort high, including
its verifier** — not on "the strongest available model" for the first verifier (ADR-0564's rule, itself an amendment of
ADR-0240). Justification: build 1 changes **no number the engine computes** (no `engine/` file is in the diff; the data
date is a presentation choice among values the file already holds), and its one LAW 1 item — the marking's size — is
covered by a mutation test instead (§3, item 3). What Fable has left is kept for build 2, which is parity work. The
deviation is the lead's, made before the build and named in the plan.

## 3. Decision, item by item (file-level)

Every new test was seen red on `4dc85376` / `eefc4d65`'s `src/` first (the builders' notes, per item below).

**Item 1 — each task named once; start before finish.**
- `reports/onepager_compare.py`: `row_changes` writes an activity's START move before its FINISH move (a milestone's
  "moved" is unchanged); every consumer follows, since the change log, the Excel "Change log" sheet, the DATA drawer, the
  POLARIS² page log and every box line read this text.
- `_summary_box`: the worst slip's row is found among the box's rows by the rule `_summary` used (status SLIPPED, same
  name, same finish delta; first match). With two or more changed rows the head line is
  `worst slip: <that row's own change line>` and that line is removed from the entries (named once); with exactly one
  changed row there is no `worst slip` part at all; a box where nothing slipped keeps `no slip`; if no row matches (a
  summary of other rows than these, which the layout never builds) the old `worst slip: name (+N cal d)` form stays. `+N
  more` counts the head's entry as shown (`named`), so it still agrees with the change log.
- `web/static/lodestar_slide.js` and `web/static/onepager_compare.js`: the two hover texts push the start before the
  finish (those lines only).
- Left as is, deliberately: the takeaway sentence "Worst slip: <name> +N cal d." (one sentence naming the worst slip once)
  and the per-swimlane tables (a name column and a days column, no repetition).
- Tests: new `tests/reports/test_onepager_named_once.py` (4, red on the old source); changed `test_onepager_compare.py`,
  `test_onepager_log_counts.py` (the "ALSO listed" assertion inverted to a count of one), `test_onepager_compare_uid.py`,
  `test_onepager_review_2_2.py`, `test_onepager_layout_rules.py`, `tests/web/test_onepager_change_log_complete.py`,
  `tests/web/test_onepager_compare_browser.py`, each with a comment saying what it was.

**Item 3 — the CUI marking at 9 pt (LAW 1 surface).**
- `reports/pptx.py`: `MARKING_PT = 9.0` and `MARKING_TOP_Y, MARKING_BOX_H, MARKING_BOTTOM_UP = 1.0, 8.0, 10.0` beside
  `_CUI`; one painter `_marking_strips(s, w, h, marking)` replaces the two literal `6` pairs in `_timeline_slide` and
  `_compare_slide`. `reports/pdf.py` imports the four constants and has its own `_marking_strips(pg, w, h, marking)` called
  by `_frame` (the slide page and the deck pages), `_annex` and `_links_annex` (was three literal pairs). No other writer
  of the strip exists in `reports/` (docx and xlsx print their own header and footer marking; untouched, out of scope).
- Geometry: the top box is unchanged; the bottom box stands 10 pt above the page's bottom edge (was 9), 1 pt higher, so
  the 9-pt words' box ends at 539.103 on a 540-pt page (it would end at 540.103 from 9 pt: poppler and the Helvetica-Bold
  AFM agree to the thousandth). **The header, the legend and every layout bound do not move** (premise 3, §5).
- Tests: new `tests/reports/test_onepager_marking_strips.py` — every slide's strips `sz="900"` bold, every PDF page's strip
  `Tf 9` (slide, annex, deck pages, links annex), each strip's word box on its page (AFM oracle, and poppler where
  installed). Mutations, each red by name: `MARKING_PT = 6.0` (the four size tests); `MARKING_BOTTOM_UP = 9.0` (the
  word-box tests, AFM and poppler).
- POLARIS² shares these writers: its One-Pager PowerPoint and PDF exports carry the 9-pt strips too (§7).

**Item 4 — Bright by default.** `web/static/lodestar_view.js`: `DEFAULT = "bright"` (the fallback and `apply()`'s);
`web/lodestar_shell.py` `frame` and `web/lodestar_launch.py` serve `data-theme=bright`. A view the browser saved still
wins; nothing is written to `localStorage` until a view is chosen (witness:
`test_a_fresh_browser_opens_in_the_bright_view_and_saves_nothing` in `tests/lodestar/test_lodestar_frame_browser.py`,
`/launch`, `/onepager`, `/onepager-compare`, `localStorage.length == 0`; red on the old code in both halves — the served
HTML and the script). Comments in `lodestar_tokens.css` say the token base is still dark.

**Item 5 — Compare's data date starts at the later status date.**
- `reports/session_payload.py`: `status_slot(prior, current)` returns `"prior"` only when a CURRENT is loaded and the PRIOR's
  status date is later than the CURRENT's or the CURRENT has none, else `"current"` (a tie, or neither). `status_unrecorded`
  moved beside it (re-exported by `web/onepager_common.py`). `web/onepager_common.py`: `page_status_doc`, `status_words`,
  `basis_words(…, status)`; `page_status_date` reads the later slot. Words: `web/lodestar_studio.py` (takeaway, the roles
  alert, the tour), `web/onepager_actions.py` (`_cleared_words`, `_swapped_words`, `_record`), `lodestar/server.py`
  (a docstring).
- The record: `build_payload` records **each** slot's own file status date on Compare (each only where its file has one,
  only while nothing is typed, only on a derived list); the Title's `status` key is the same dictionary; `restore_payload`
  names the later slot's date in its "(this page: …)" sentence.
- Tests: `tests/lodestar/test_lodestar_status_date.py` (seven new, red on the old source: a reversed pair drew 2025-02-07),
  `test_lodestar_drawn_dates.py`, the record tests; the lead's cases (a restored reversed pair, the unrecorded edge) go red
  under a plain `max` (in-memory mutation, 5 and 9 tests).
- Result in words: see the ADR-0571 amendment (W2, W4, W6, W7, W10).

**Item 6 — a typed data date is set once.** `web/static/lodestar_studio.js`: a key pressed in `#lsToday` since it took
focus marks it typed (`todayKeyed`); its `change` event does not submit while typing; Enter submits the form; leaving the
box with a date other than the one in force submits once (`focusout`); a calendar pick (a `change` with no key) commits at
once, as does the slider. While the box is typed into, a region swap that would rebuild it is held (`deferred`) and
flushed once focus leaves (`flushDeferred`). An earlier try (re-inserting the live node) kept the half-typed value but
`focus()` put the caret back on the month — refuted by probe, replaced. Tests: new
`tests/lodestar/test_lodestar_typed_date_browser.py` (9: Tab and Enter each send exactly one `/api/today` = 2025-03-14, the
picker one request, arrows then leave none, an answer landing mid-typing, the no-script Apply); red on the old code (Tab:
6 dates ending 2026-05-18; Enter 7; arrows 2; mid-typing 6); mutations (the old `change` rule; the hold removed) red by name.

**Item 7 — uniform swimlane bands.** `web/static/lodestar_slide.js`: a year's shading rectangle now spans the timescale strip
only (`lanes_y0 - year_y0`), not down to the last lane (`lanes_y1 - year_y0`); the lanes (drawn at 7 % over the slide's
ground) therefore no longer step at each 1 January. The plan's remedy — an opaque lane tint — was **not** built: the PDF and
PowerPoint paint opaque lanes over a full-height band, so removing the shade under the preview's lanes gives the same
uniformity with no change to the lane tint. Tests: new `tests/lodestar/test_lodestar_lane_bands_browser.py` (19): pixels
left and right of every 1 January and mid-year in every lane against a hand-composited 7 % hue over the ground, four views
× two pages and print media; the header strip must still shade; red on the old painter (e.g. bright Flight Manifests at
1 Jan 2027: (225,230,240), wanted (242,246,254)); mutation (the old painter served in memory) red in all four views and print.

**Item 13 — the file on every task table.**
- `reports/onepager.py` `onepager_tableset` ("One-Pager items — <source>"): a list read WITH the Unique ID column gets
  **Schedule** appended (the existing conditional "Unique ID" stays where it was: a second would be a duplicate header); a
  list WITHOUT it gets an empty **Unique ID** then **Schedule**. The cell is `doc.source`, the file name.
- `reports/onepager_compare.py` `compare_tableset`: "Compared items" and "Change log" end with
  `SCHEDULE_HEADERS = ("Prior schedule", "Current schedule")`, the file each side is in (`CompareRow.in_prior` /
  `in_current`, new; `ChangeEntry` gains them), empty where the row has no such side; the empty-log row is padded by two.
- `web/lodestar_studio.py` DATA drawer: the Timeline table appends "Schedule"; Compared rows and the Change log append the
  two file columns (`_files`; em dash where a side is absent); `change_log_rows` (shared with the POLARIS² page) is left
  unchanged and the drawer zips its entries with `change_log(full)`.
- Every older column keeps its letter. Restore is unaffected (it reads its own "(restore)" sheets): a test exports the
  Compare workbook, checks the new header, restores it into a fresh session and compares both lists.
- Tests: new `tests/lodestar/test_lodestar_uid_schedule_columns.py` (8, red on the old source); the older table and header
  tests now assert the file columns at the end of each row (`test_onepager_schedule_tables.py`,
  `test_onepager_compare_uid.py`, `test_lodestar_compare_headings.py`, `test_lodestar_surface_uid.py`,
  `test_lodestar_schedule_card.py`, `tests/web/test_onepager_surface_uid.py`). Mutants "both sides always present" / "always
  absent" go red (2 / 3 tests by name).

## 4. Rulings and decisions as acted on

Sources: the commit messages of `24625a8c`, `6e3ed24e`, `48a7305a`, `d2b8b292`, `c04c3a4e`, `cb740af3` and the builders'
notes. Confirmed by the lead (A187, 2026-12-19).

1. **Item 5, the unrecorded edge** (`6e3ed24e`): where EITHER Compare slot holds a restored list whose export recorded no
   status date (`status_unrecorded`), 2.5's rule stands exactly — the CURRENT's. Reason: its date is unknown, not absent, and
   the later one may be the one it lacks.
2. **Item 5, the record** (lead ruling A187, `24625a8c`): a Compare export records each slot's own status date, and a
   restore with both recorded draws the later one and shows the reversed-roles alert again — ADR-0571's DISCLOSED LIMIT 1
   is lifted for exports made by 2.6. Not recorded under a typed date (V8 still pins `{}`). Proof against 2.5: real
   `4dc85376` exports (pptx, pdf, xlsx; both pair orders) restored under 2.5 itself and under this tree gave the same
   data date, status and alert (6 of 6 identical); for a 2.5 record the PRIOR never has a date, so a plain `max` and the
   ruled rule draw the same at restore and differ only after a Swap (a 2.5-shaped carrier pins that: red under a plain
   `max`).
3. **The pristine-checkout test** (`d2b8b292`): `test_switch_off_is_the_pristine_checkout` (runs only with
   `LODESTAR_PRISTINE_SRC`) now leaves each slide's `summaries` out on both sides — 2.6 changed only those boxes, by design —
   and is pinned to what 2.2.1's own code prints with the boxes left out (`SWITCH_OFF_NO_SUMMARIES_SHA256`, `70ff1c04…`).
   Red first: the old test against `git archive 78685917 src` reported "302 of 648 slides differ from 2.2"; the new one
   passed against the same archive (648 of 648). Builder A's test
   `test_the_timeline_workbook_carries_the_unique_id_only_for_a_list_that_has_it` was renamed to say what it asserts since 2.6.
4. **Byte pins** (`48a7305a`): builders A and B each re-pinned for their own change; the merge took A's side, so every
   PowerPoint/PDF pin was stale for the combined change. They were re-pinned **once, on the merged tree** (B's recording
   plugin; on `eefc4d65` the same plugin reproduces every old value, `EXPORTS_2_4_0` included) — see §6 for the proof.
5. **Item 3's geometry** (builder B): keep the strip box at 8 pt tall and lift the bottom one 1 pt (the PDF bytes are the same
   as for a 10-pt box, since both writers place a centred line by its centre); no layout shift (§5, premise 3).
6. **Item 1's left-alone text** (builder A): the takeaway sentence and the per-swimlane tables are not changed.
7. **Item 13's scope** (builder A, "not changed — need a ruling"): POLARIS²'s page tables, the "Per-swimlane summary", the
   risks sheets and the "Logic links" sheet get no Schedule column — the first is a summary, the second and third are not
   task lists; disclosed (§8).
8. **Version**: `VERSION` 2.6.0 and the pyz rebuilt by the integrator (`c04c3a4e`); `pyproject.toml` not bumped there.

## 5. QC-3 — the plan's premises, attacked before the first edit

Six probes on the unchanged tree (scratchpad `probes/`), each a pass/fail check run before any change.

| # | Premise | Check | Result |
| --- | --- | --- | --- |
| 1 | Item 7: the lane's colour step is caused by the year shading under the 7 %-opacity lane | Playwright, the Compare preview with the window widened to 2025-10-01 … 2028-03-31; lane pixels 4 px either side of each 1 January and of the data-date line, four views; then the same with the year shade removed in memory; then the PDF | **SURVIVED, with a correction.** The step is at **every 1 January** (dark: (31,33,35) → (45,49,53) at 1 Jan 2026, back at 2027, again 2028), **not** at the data-date line (the pixels either side of it are equal) and not only "when the window starts earlier": it occurs whenever the window spans more than one year. With the year shade removed every sample is one colour in all four views; the PDF's lanes are one colour across the page. The remedy changed (§3, item 7). |
| 2 | Item 6: each completed segment submits, and the re-render resets the box to the month | Playwright types `03142025` key by key into `#lsToday` at 12/18/2026 | **SURVIVED.** Ends at 2026-05-18 with 6 `/api/today` requests (3/18, 1/18, 4/18, 2/18, 2/18, 5/18); the control — filling a bare date input at once — gives 2025-03-14. |
| 3 | Item 3: 9 pt needs the header and legend to move (a layout shift) | Render and measure 9-pt box heights with the writers' real insets; run the layout and fit tests with a shift and without | **FELL.** At 9 pt the strip fits with the bottom box 1 pt higher; the shift variant would have cost **34 failures** (a 36-failure run, two of them the `pdfdetach` environment pair) and slide capacity (102 → 101 rows at 8 lanes, 86 → 85 at 16; 34 lanes drew 33), against 13 pin tests (26 values) re-pinned for the strips alone. The plan's "shift" was dropped; the "tighter strip insets" alternative was not needed. |
| 4 | Item 1: in the real population the worst-slip task always reappears in its swimlane's list, and swimlanes of one changed task are common | A pytest plugin over the whole suite recorded every Compare swimlane's rows, changed count and box lines | **SURVIVED.** 15,153 swimlanes, 4,163 with a worst slip, **all 4,163** repeated as a line; 3,811 swimlanes with exactly one changed row. (The writer of this ADR recomputed these three numbers from `probes/p4/pop.jsonl`.) |
| 5 | Item 5: the rule changes the result on a real pair, and a restored list is untouched | `TP4_DataCenter_v5.xml` (status 2026-05-29) as PRIOR, `v1.xml` (2026-01-30) as CURRENT | **SURVIVED.** 2.5 (`eefc4d65`) draws 2026-01-30; this tree draws 2026-05-29. A restored CURRENT without a recorded date, and both restored, still draw the computer's date (2026-12-18) with the basis `unrecorded` — hence the edge ruling (§4, 1). (Re-run by the writer on both trees.) |
| 6 | Item 4: the view is saved only on an explicit choice | Playwright: `localStorage` after a plain load and after 2 s, `/`, `/onepager`, `/onepager-compare` | **SURVIVED.** Empty (length 0) on the old code, which served `dark`; the new witness asserts the same with `bright`. |

Also fallen or replaced after the plan: the plan's remedy for item 7 (an opaque lane tint); the plan's reading that the
marking needs a layout shift; and the first draft of builder A's docstring claim that a schedule's items carry no row
numbers (a mutant that survived refuted it: the items are numbered from 2, only the tables' row column is dropped; the rule
"has a prior side" is equivalent either way and the docstring was corrected).

## 6. Evidence that only the intended bytes moved (the re-pin proof)

- **Classified diff, once, on the merged tree.** Every PowerPoint, PDF and Excel file the pin modules write, dumped on a
  frozen `origin/main` `eefc4d65` and on the merged tree and compared part by part (PPTX), object by object and block by
  block (PDF), cell by cell (XLSX): **2,963 pairs** (1,570 pdf, 980 pptx, 413 xlsx; 253 xlsx byte-identical),
  **0 unpaired, 0 unclassified.** The classes and their counts: PDF marking strips 3,700 and PPTX marking strips 2,208 (each
  the writer's own strip at 6 pt, h-9 old and 9 pt, h-10 new); CHANGE SUMMARY box words 2,879 (pdf) and 1,556 (pptx) (start
  before finish; the old worst-slip head gone; every old fact still shown); 8 boxes where the named-once worst line displaced
  one entry into "+N more" with N unchanged; appended data cells 3,876; appended headers `("Prior schedule", "Current
  schedule")` 140 and `("Schedule",)` 90; Change-log cells start-first 131. Files differing: 1,570 pdf, 980 pptx, 160 xlsx.
  (An earlier dump of the seven pin modules, in the commit message of `48a7305a`, counted 2,695 pairs with the same
  classes; the 2,963 is the final, wider run.)
- **The classifier has teeth:** eight deliberately wrong files — a summary with finish before start, the old worst head, a
  strip at 8 pt, a bottom strip 2 pt up, an extra Title op, a changed Title text, an old xlsx cell changed, an appended
  The checker itself has teeth: eight planted tampers, one per class boundary, are each refused by name.
- **Builder A's per-class probes** (same method on its own subset): every Compare page's layout differs only in `summaries`
  (302 of 324 slides of the switch-off population; 0 of 648 when `summaries` is stripped); every Timeline layout is identical;
  every workbook differs only by the appended columns plus 19 Change-log cells reordered start-first.
- **Gates run** (the integrator's, on the merged tree before `cb740af3`, `PYTHONPATH` = that tree): `tests/reports`
  3,426 passed, 2 failed — the two `pdfdetach` tests, which fail on pristine too (the tool is absent here); `tests/lodestar`
  non-browser 2,284 passed, 3 failed, then fixed in `cb740af3` (builder C's per-slot record change had left three tests in
  `test_lodestar_drawn_dates.py` on stale premises; the writer of this ADR re-ran that module on `cb740af3`: 71 passed);
  `tests/lodestar` browser modules 757 passed, 1 failed (`test_lodestar_schedule_page_browser.py::
  test_mutation_schedule_forms_left_to_navigate_are_counted`, "timed out: CURRENT loaded" — see UNVERIFIED);
  `tests/web` 815 passed, 2 failed (`test_onepager_caption_browser.py::test_the_data_date_captions_box_clears_the_last_band_
  on_both_pages[3, 40]`, which fail on pristine `4dc85376` with the same values — builder A measured it). Statics (ruff,
  ruff format, mypy strict, `node --check`) clean on the builders' branches. `tools/lodestar/build_lodestar.py --check`:
  current. **Nothing is called green until CI is** (ADR-0564): CI, split by ADR-0576, is the lead's to read on the pull
  request.

## 7. POLARIS² behaviour changes that ride this build

The One-Pager writers are shared (ADR-0575 §5's rule). POLARIS²'s exports move with them: its One-Pager PowerPoint and PDF
carry the **9-pt** strips (the bottom one 1 pt higher), its Compare change text is **start-first** (the page's change log,
the Excel "Change log", the hover text in `onepager_compare.js`), and its Compare summary boxes name each task once. Its
Excel exports gain the file columns. The POLARIS² page tables (`web/onepager_compare.py` `_change_log_table` and compared
rows, `web/onepager.py`'s Timeline table) get none. POLARIS² never holds a status date, so items 4 and 5 do not reach it
(its `_swapped_words` returns "" when both dates are `None`, as before).

## 8. DISCLOSED LIMITS (known issues, disclosed)

1. **The DATA drawer shows a Unique ID column only when the list has one**; the Excel export always has the column, empty for
   a list without Unique IDs (item 13's asymmetry; `web/lodestar_studio.py` `_data_drawer`).
2. **A two-line footer of very long file names sits close to the bottom marking.** Two 255-character names, source at the
   3.5-pt floor on two lines: the clear gap between line 2's descenders and the 9-pt strip is 0.250 pt in the PDF and 0.750
   pt in LibreOffice's PowerPoint (pristine 6 pt: 2.000 and 2.249); overlapping ink pixels 0 in both (288 dpi). A
   single-line footer is at least 1.5 pt clear. A **three-line** footer (only reachable with a token longer than a
   255-character file name) was already touching the 6-pt strip on `main` (cap top 532.75) and at 9 pt would overlap about
   2 pt — pre-existing, not caused here. (Builder B's measurement; not re-run.)
3. **The preview's lanes differ from the PDF's in two details:** the 2-pt gaps between lanes show the slide's ground where
   the PDF shows the year's shade, and the month and year lines still show through the preview's translucent lanes (the PDF's
   opaque lanes cover them). POLARIS²'s `onepager.js` / `onepager_compare.js` painters are untouched.
4. **Not every table carries the Schedule columns:** the per-swimlane summary, the risks sheets, the logic-links sheet and
   POLARIS²'s page tables (§4, 7).
5. **A typed data date was measured in a headless Chromium only** (item 6). There the first Tab after the year segment stays
   in the box (its calendar button) and the second leaves; the test Tabs until focus leaves (≤ 5). Microsoft Edge and Google
   Chrome on Windows: UNVERIFIED.
6. **`test_switch_off_is_the_pristine_checkout` runs only with `LODESTAR_PRISTINE_SRC`**; it was run against a 2.2.1 archive
   by the integrator, and skips elsewhere.
7. **Carried from 2.5, not changed:** a year before 1000 typed in a list is misread or mislabelled (REVIEW-B N1 — build 1
   could have refused or flagged it; it does not); an in-progress task with no Stop date is drawn unshaded and the page says
   nothing (REVIEW-B N2 — build 2); the ADR-0575 §7 follow-up list (OLD-1 … OLD-9, R-7 … R-10, …).
8. **ADR-0571's limits 2, 3, 4, 5, 6, 7, 9 stand** (limit 1 is lifted for 2.6 exports, limit 8 is fixed; see its amendment).
   Limit 4's Swap example was not re-measured under the later-of-two rule.

## 9. UNVERIFIED

- That a LODESTAR 2.5 program restores a 2.6 export's PRIOR-slot `status_date` harmlessly: read from the 2.5 reader
  (`session_payload.schedule_from_record`, `eefc4d65`: the status date is read from any slot's item) — not run.
- The one failure in the integrator's browser run (`test_mutation_schedule_forms_left_to_navigate_are_counted`, a 20-second
  wait for "CURRENT loaded" under a loaded machine; it passed alone): CI's `browser` job runs that module — its result on
  the final head is read off PR #762, not this file.
- Item 6 and item 4 in Microsoft Edge / Google Chrome on Windows; the print sheet at 9 pt in a real browser's Print dialog
  (the print path draws the page's own marking, which is the same strip text; not measured at 9 pt here).
- The mutation counts above are the builders' and the integrator's as printed; the writer re-ran only
  `tests/lodestar/test_lodestar_drawn_dates.py` (71 passed) and probe 5 (both trees).

## 10. Verifier

One verifier (Opus, effort high, blind to the builders' notes; Fable was at 91 % of its week), on the frozen tree
`cb740af3`, with a known-issues list and a stopping rule written before it started (attacks A-G, about 2.5 hours). It
found two things, both fixed red-first in one loop and re-verified (Opus, on the frozen `ee9cec03`):

- **F1 PRODUCT (item 6):** a partly typed year committed silently — `03142` then Tab set the data date to 0002-03-14,
  `0314202` to 0202-03-14 (2.5 did the same). Fix `691d4ef9`: a TYPED data date whose year is before 1000 is refused by
  name ("… has a year before 1000: type the year with four digits (1000 or later)"), the date in force kept, on every
  door (`/api/today`, both no-script forms, POLARIS²); 1000-01-01, 1899-01-01 and 9998-12-31 still taken; a RESTORED
  record keeps ADR-0570's bounds (0002-01-01 restores). 11 tests red by name with the check removed; the bound moved to
  999 / 1001 also goes red. The re-verifier: 11 of the verifier's 12 browser attacks pass (the 12th, Enter twice, is a
  harmless duplicate POST the verifier had logged, unchanged).
  CI then caught that the year rule also blocked the slider on an early-year list
  (test_lodestar_scrub_years_browser.py); the rule now applies only when no loaded document holds a date before
  year 1000 (`a7655247`).
- **F2 TEETH (item 3, LAW 1):** no test saw the marking — a white box painted over the bottom strip on deck pages 2..K
  (M3) left 201 tests green. Fix `6e1bd8d7`: `test_the_marking_is_visible_in_both_strips_of_every_page_of_a_multi_page_pdf`
  renders 11 pages (left-off pages, a Timeline deck with its links annex, a Compare deck) under both markings and
  requires the marking's ink inside every strip word's box and none from anything else (a render with the strips
  suppressed). Red by name on M1 (strips white), M3, a black bar, and the re-verifier's own: a white box over the top
  strip of the links page only, strips off the page, strips in faint grey. Wired into CI's `print-marking` job with
  poppler-utils (`ee9cec03`; floor 485 → 496; the job's five modules together: 496 passed, 0 skipped, re-verifier).
- **CI, found by CI itself:** the new lane-band browser test used Pillow, which no CI job installs — 19 cases SKIPPED and
  the `browser` job's skip-is-failure rule turned it red. Fix `477bd5a4`: a shared std-lib PNG reader
  (`tests/lodestar/png_pixels.py`, also replacing the progress test's own decoder); 65 passed, 0 skipped with PIL
  blocked; checked against an independent decoder on 38 images (every PNG row filter).
- The re-verifier's three TEXT notes (a stale "no CI job installs poppler" comment, a guard named "four" modules for
  five, this section) and its low TEETH note (removing the poppler install step left the wiring guard green) were fixed
  by the lead; the wiring guard now names the poppler install and goes red without it.
- Backlog (outside build 1): PPTX speaker-notes pages carry no marking (as on 2.5); the restore sentence orders the two
  files by carrier; a same-origin `sf-theme=console` key maps the view to dark. (The re-verifier's note that the
  slider also posts through `set_today` proved real in CI and is resolved under F1 above; W21's 0002 row, a list dated
  in year 2, is re-pinned to "taken" by the lead's ruling.)

## 11. Operator's test

The operator was handed `LODESTAR-2.6.0-test1.zip` (sha256 `1a5cff3097782711bc7da53af3dd5463d076b2d39243b02ea6c8d319ac8f8547`;
its pyz is the tree at `c04c3a4e`, before F1's fix) with a seven-line checklist. Their result was not reported when this
was written; the merge waits for their PASS, which is read off the session and the pull request, not this file.

> **AMENDED 2026-12-20 by ADR-0578.** The operator reported **PASS** on `LODESTAR-2.6.0-test1.zip`, in their own words at
> the opening of the build-2 session. PR #762 was **squash-merged as `da131f94`** at 2026-12-20 01:46:46Z from head
> `5dabed1b` (read off the GitHub REST API; recorded first by PR #763, `abc21c37`). That PASS covers the tree at
> `c04c3a4e`, which is **before** F1's fix and the CI wiring. F1's first operator test is build 2's test 1, which the
> operator passed on 2026-12-20 (ADR-0578 §11).

## 12. Consequences

- `lodestar/README.md` gains "What changed in 2.6.0" and "Limits of 2.6" and loses the 2.5 limits that 2.6 fixed (the typed
  data date); `docs/USER-GUIDE.md` and `docs/DESIGN-SYSTEM.md` state the later-status-date rule and the Bright default;
  ADR-0571 and ADR-0541 carry amendment blocks.
- Builds 2 and 3 start from this tree: build 2 (driving predecessors, several schedules on the Timeline, Excel-only fields) is
  parity work and goes to the strongest available model with Fable's first verifier; build 3 (manual tasks, swimlane colours,
  menus) is a UI stage under `docs/DESIGN-SYSTEM.md`.
