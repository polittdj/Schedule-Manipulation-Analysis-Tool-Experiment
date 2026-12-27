DRAFT at d20f393d BEFORE G4 — the attacker re-checks every line at the G4 head
# Brief D2e (PLAN-R, G5) — THE PAGE LINE (ruling 15, plan9 (a) row 16) + THE FIVE-PAINTER JUDGE PER SLIDE of a schedule pair

id `D2e` · G5 beside Pj (no shared file: CROSS-STAGE) · after Pb (G4) · worktree `$B/wt/D2e` at the G4 carried-in head the lead
names (else STOP) · notes `$B/notes/D2e.md` · scratch `$B/scratch/D2e/`. Read WHOLE: `_COMMON-R3.txt` (A178 BLOCK wins),
LEAD-RULINGS A176 (L-1, L-15/15a, L-16), A177 (R-22, R-25, R-26), A178 (R-28, R-32, R-36, R-37 — WIN); PLAN-R 1.1, 2, 3, 5, 9; plan9
`wip/notes/session8/plan9/D2-PLAN.md` (a) row 16, b.4-b.7, (d), and plan9's `briefs/D2e.md` (the base, amended here); CONTRACT ruling 15, D5, D6, R-L1 (2)/(7). Drafted on `$B/scratch/D2e-brief/t` (`git archive d20f393d`; import printed
`…/scratch/D2e-brief/t/src/schedule_forensics/__init__.py`); probes `$B/scratch/D2e-brief/probes/p1…p7` (`cd <tree> &&
PYTHONPATH=$PWD/src:$PWD/tests python -u ../probes/<p>`; `p2_pair_lib.py` = the pair builder). THE TASK: (1) the page stops
saying the slide draws no driving slack (it does since G1-G3) and the help says what the shading is; (2) ONE schedule pair that needs K >= 2 slides is drawn by every painter that can draw a schedule, and on EACH slide they
agree with the deck page and with each other: slack runs, extras-bearing labels, finished spans, done marks, the furniture.

## You OWN
src: `web/lodestar_studio.py` (`_SLACK_WHERE`, `SCHEDULE_HELP` ONLY — AFTER-G4: re-find both on Pb's tree; touch nothing Pb built).
tests: `tests/reports/test_onepager_painters_render.py` (ADD only; its 46 tests HOLD), NEW `tests/lodestar/test_lodestar_progress_page.py`.
GRANTED BY NAME (R-37, AFTER-G4): in Pb's `tests/lodestar/test_lodestar_deck_studio.py`, the K = 1 digest literals of exactly the cases
your page line moves (P4/P7: 18 by name) — and in Pb's `test_lodestar_deck_browser.py` the P10 DOM literals ONLY if a printed red
names them (predicted: none). REQUESTED (Q-D2e1): `tests/lodestar/test_lodestar_schedule_card.py` `HELP` (:42) only. Anything else:
`OWNS-CHANGE REQUESTED: <file> because <printed line>`, STOP that part. NOT yours: `lodestar_slide.js`, `lodestar_studio.js/.css`,
`server.py` (Pb's, done), `reports/*`, `web/onepager*.py`, POLARIS² scripts (Pj, beside you), oracles/populations, the archive (the
lead rebuilds at carry-in — plan9's "rebuild the .pyz" FELL: `_COMMON-R3`).

## IN — anchors by name (re-find each in YOUR worktree; printed at H)
`lodestar_studio.py`: `SCHEDULE_HELP` (shown by `_empty` and `_waiting` only — `<details><summary>What a schedule gives`), its
sentence "… a diamond for a task the file marks as a milestone, a check beside a task at 100 % complete. A task is …";
`_SLACK_WHERE = ("Driving-slack values are in the tables under the slide (DATA) and in the Excel export whenever a target is set. The two
switches are kept with the slide and its exports; the slide itself does not draw driving slack yet.")`; `_slack_section` (its last part
`parts.append(f"<div class=ls-fine>{_e(_SLACK_WHERE)}</div>")`, then `_sec("Driving slack", …, attrs=" id=lsSlack")`); `rail_region`
(Compare only); `studio_state` (`regions` main/rail); `_SCHEDULE_HOW`, `_MIXED_HOW`, `compare_explainer` (READ only).
`reports/onepager.py`: `PROGRESS_LEGEND = "Shaded: work done through the Stop date"`. Exports: `pptx.py` shape names `f"Done part:
{p.name}"`, `f"Done mark: {p.name}"`; `pdf.py` `_mark` (`b"% " + name`), `clipped(…, name=…)`; `web/onepager_actions.py`
`compare_pptx`/`compare_pdf` (`source = f"Prior: {doc.prior_source} · Current: … by {generator}"`), `restore_export`. Server: `GET
/export/pptx|pdf/onepager-compare`. Instruments (read-only): `page_space_painters` `tool`, `libreoffice_pdf`, `pdf_words`,
`pdf_fonts`, `pdf_scene`, `dom_scene`, `unplaced`, `misplaced`, `SVG_TEXTS`, `LODESTAR_ROLES`, `CARLITO`, `HELVETICA`, `*_DROP`; `test_onepager_painters_render` `_read`, `_report`, `_furniture_problems`, `_deck_words`,
`_poppler_pages`, `_labels_read`, `LO_DATE_TOL`; `test_onepager_deck_exports` `_slides`, `_shapes`, `_pdf_pages`, `_restore`;
`test_lodestar_studio_schedule_controls` (`cc`) `Live`, `_drop`, `_choose`, `_task`, `_link`, `_CALENDAR`, `PHASE`, `AREA`; `test_lodestar_progress_browser` `_served`, `_painted`;
`test_lodestar_schedule_page_browser::test_print_shows_no_page_only_name` (R-L1 (7) at H). AFTER-G4 (Pb, by R-28/R-36/R-32): `/api/state`
`pages`/`continued`/`more` (null at K = 1), `#lsPager`, `#lsPagePrev`, `#lsPageNext`, `#lsPageOf` ("Slide k of K"), `#lsPrintPages` /
`.ls-print-page` built on `beforeprint`, each sheet's two `.ls-print-mark` strips and R-32's print-only SOURCE line; `PageModel.deck`.

## QC-3 — premises EXECUTED at H (printed lines; re-run each on the G4 head before the first edit)
- P1 THE LINE IS FALSE (`p1_line.py`, `cc` pair): `target | runs [] … page says 'does not draw driving slack yet': True`;
  `show | runs ['DS 1.00 d', 'DS 0.00 d', 'DS 0.00 d', 'DS 0.00 d (target)'] | legend kinds [… 'slack' …] | … True`; `change | runs
  ['DS 1.00 d (was 1.00 d, +0.00 d)', 'DS 0.00 d (was 1.00 d, −1.00 d)', …] | … True`. SCHEDULE_HELP: no word of shading (grep
  `shad|Stop` in it: none).
- P2 THE PAIR (`p2_pair.py 120`: 120 tasks in ONE swimlane + target 999 "Ship" FS-after all; i % 7 == 0 in progress 40 % with a Stop
  two working days in; i % 11 == 0 (not 7) 100 %; CURRENT slips i % 3 == 0 a day; Phase + Area selected; target, show, change ON —
  through the REAL server's forms): `K 3 items/page [41, 41, 39]`; per page runs/spans/marks `41/8/5`, `41/9/6`, `39/9/6`; legend
  `progress True slack True` on all 3; pptx `Done part/slide [8, 9, 9] Done mark/slide [5, 6, 6]`; pdf `% Done part/page [8, 9, 9]`,
  `[5, 6, 6]`, `DS runs/page [41, 41, 39]`; `libreoffice s 1.5 fonts ['Carlito-Bold', 'Carlito-Regular']`; poppler `'DS'
  words per page [42, 42, 40]` for BOTH the LO render and the PDF (+1 = the legend's DS glyph); `total s 3.4`. BY HAND: multiples of 7
  in 1..120 = 17 (span + mark), of 11 not 7 = 9 (span, no mark: whole bar) → 26 spans, 17 marks; runs 120 + the target's = 121. H's
  STUDIO slide: `items 115 left_off 6 label_pt 3.4` (the old seam — Pb replaces it).
- P3 THE LODESTAR PAINTER PER PAGE (`p3_dom.py`, browser 1 of 2: H's `LSSlide.paint` on `compare_layout_json(deck.pages[k])`):
  `page 1: groups 41 spans 8 marks 5 runs 41 labels-with-extras 41 dom_scene problems 0 [] unplaced []`; `page 2: … 41/9/6/41/41 … 0`;
  `page 3: … 39/9/6/39/39 … 0`.
- P4 + P7 WHAT THE LINE MOVES (`p4_digests.py`, d2b 33 + schedule 31 + deck23 49 = 113 states, `studio_state` regions): `_SLACK_WHERE`
  in 21 (every Compare schedule pair), `SCHEDULE_HELP` in 0 (it shows only on `_empty` / `_waiting`); `p7_k.py`: of the 21, `K 30
  c3-ssi-compare-window`, `K 3 schedule-compare-120-tasks`, `K 7 schedule-compare-300-tasks`, `K=1: 18` = the five `s3-*-compare`,
  `s4-before|inside|past-the-window-compare`, `s8-extras-no-date-runs-compare`, `c1-shaded-pair`, the seven `c2-*`,
  `schedule-compare-30-tasks`. No Excel case or example pair has a slack section (`_slack_section` returns "" with no schedule).
- P5 THE RESTORE (`p5_restore.py`): `live (runs, spans, marks)/page [(41, 8, 5), (41, 9, 6), (39, 9, 6)]`; `restored from pptx: K 3`
  same, `slack state (999, True, True)`, `page-1 json equal True`; `from pdf:` same.
- P6 PRINT AT H (`p6_print.py`, browser 2 of 2, `page.pdf`): `Letter sheets 1 | per sheet 'DS' words [116]` (115 + legend:
  the OLD slide); A4 the same; the strips print LETTER-SPACED (`C O N T R O L L E D U N C L A S S I F I E D …`: a plain
  string count reads 0 — fold the spaces); no source line (file names only in the subtitle) = R-32's gap; `pageerrors []`.
- P8 PINS (grep `tests/` for `_SLACK_WHERE|draw driving slack yet|SCHEDULE_HELP|Driving-slack values`): `test_lodestar_schedule_card.py`
  :42 `HELP` == `SCHEDULE_HELP` unescaped (:330, :333 — MOVES with Q-D2e1), :61 `SLACK_WHERE` = the FIRST SENTENCE only, used `in` at
  :651 (HOLDS while sentence 1 is kept); `test_lodestar_schedule_words.py` :1832 (`.mpp`, `MS Project XML` in SCHEDULE_HELP: HOLDS). No
  other hit.
- P9 WORDS (`_STEM` of `test_lodestar_schedule_words.py`, row/column/sheet/skipped…): `_STEM hits []` on H's line, on BUILD 1's default
  line and on BUILD 2's default help. `painters_render` at H: 3 picked tests `3 passed in 4.11s`; `46 tests collected`.
- P11 POLARIS² (`p8_polaris.py`: `onepager_actions.load_compare`, the callee of `POST /onepager-compare/upload`, given P2's MSPDI):
  `load_compare -> None | slot None | msg 'Could not read that file: not a valid .xlsx file (bad zip)' error True`.
- AFTER-G4 (re-run, print each): `pages` in `/api/state` for P2's pair == `[compare_layout_json(p) for p in deck.pages]`, length 3; the
  pager paints page k (`.lss-done-span` per page 8/9/9); `page.pdf()` of the studio gives 3 sheets on Letter AND A4, each with both strips
  and ONE source line == the export's `source` (R-32 — quote Pb's producer line); Pb's digest test names the 18 (P7) by ident; P10's
  example DOM literals do not move (no schedule on the example pages).

## BUILD
1. THE PAGE LINE (ruling 15; plan9 (a) row 16 → D2e): `_SLACK_WHERE`'s first sentence UNCHANGED (schedule_card :61 holds); the second
   loses "the slide itself does not draw driving slack yet." and says what the slide does, true at EVERY K (R-31's rule), no `_STEM`
   word, no task name (R-L1 (2)), DEFAULT (Q-D2e3): "The two switches are kept with the slide and its exports; while driving slack is
   shown, a task's value is written after its name on its slide (DS, in working days), with PRIOR's value and the change when the change
   is shown." `grep -n "yet\|later" lodestar_studio.py`: report any other promise of a later stage (H: none — "No changes yet",
   "Nothing loaded yet.", a comment).
2. THE HELP (plan9 D2e item 1, now in the operator's words — `PROGRESS_LEGEND`, L-1, L-15): if Q-D2e1 is granted, ONE clause after "a
   check beside a task at 100 % complete": DEFAULT "; the part of a task's bar done through its Stop date is shaded, to whole days (the
   whole bar once the task is complete; a summary's bar never is)". Plan9's "shaded from its % complete" FELL (A176 L-1/L-15: percent
   does not place the shading; JUDGE-D row 6: UID 6997 51 % done, 74 % shaded). Not granted: SCHEDULE_HELP untouched.
3. THE PAIR (one builder, in `test_onepager_painters_render.py`, imported by the page file): P2's file shape through the REAL LODESTAR
   server's forms (`cc._drop`, `cc._choose`, mapping `add` Phase + Area, target, show, change) — the session the operator's clicks make;
   a second variant with the TARGET UNFLAGGED (LAW 1). Print K and the per-page counts; the totals asserted against the hand arithmetic
   (26 / 17 / 121), literals with the arithmetic beside them, never from the rule under test (A176).
4. THE FIVE PAINTERS (Q-D2e2) — each judged PER SLIDE against the SAME expectation: the deck page k (`onepager_compare_deck`, the export
   actions' own seam) — runs = its items' `slack` strings (multiset), labels = its items' label texts (extras folded in), spans = items
   with `progress_x`, marks = `progress_x < x1` — and over the deck, each item once and the hand totals:
   (a) LODESTAR SCREEN (AFTER-G4): the studio itself, Compare, the pair loaded; walk the PAGER (`#lsPageNext`), per page `SVG_TEXTS` →
   `dom_scene(page k)` problems == [], `unplaced` == [], `.lss-done-span` / `.lss-done-mark` / `tspan.lss-slack` counts and texts ==.
   (b) LODESTAR PRINT (AFTER-G4, R-32): `page.pdf()` Letter AND A4 → `pdftotext` per sheet: sheets == K; sheet k's `DS` words == page
   k's runs + its legend glyph; both strips (spaces folded) and ONE source line == the export's `source` string (R-32); for the
   UNFLAGGED-target variant: its name on NO sheet, the legend's "Unique ID 999" on each sheet that has the slack key (R-L1 (7)).
   (c) PPTX → LibreOffice → poppler: shape names per slide (`Done part: ` / `Done mark: `) ==; the LO render's page k through `_read` /
   `pdf_scene` with `CARLITO`, `painted.problems == []`, `misplaced(drop=CARLITO_DROP) == []`, `_labels_read` == page k's names, `DS`
   words ==; `_furniture_problems` == [] (two strips, read-me, source).
   (d) PDF → poppler: `% Done part: ` / `% Done mark: ` per page (`_pdf_pages`) ==; page k's words through `_read` with `HELVETICA`,
   `_report(…) == []`, `misplaced(…, PDF_DROP, em=0.004) == []`.
   (e) THE RECORD RESTORE: the pptx AND the pdf restored by `restore_export` → the restored deck's per-page (runs, spans, marks) == the
   live deck's, slack state `(999, True, True)`, every page's `compare_layout_json` equal to the live one's.
   POLARIS²'s two painters are NOT judged (R-22: no POLARIS² route loads a schedule; `onepager.js` / `onepager_compare.js` draw no
   span / mark / run — grep 0). Q-D2e2 DEFAULT pins the exclusion's premise instead (TEST 6).
5. NO product file but `lodestar_studio.py`; NO new id or class; Python 3.10 syntax; no `assert` in `src/`.

## TESTS (Red first: each SEEN red by name on the G4 head copy, or by its named mutant where the head is already right)
NEW `tests/lodestar/test_lodestar_progress_page.py`:
- T1 `test_the_page_no_longer_says_the_slide_draws_no_driving_slack` — the Compare rail of a schedule pair (cc pair), no-JS GET and
  `/api/state` rail: "does not draw driving slack yet" absent; RED at H (P1).
- T2 `test_the_page_says_what_the_slide_draws_while_driving_slack_is_shown` — the BUILD 1 sentence byte-exact (a literal typed here),
  the first sentence kept, `_STEM` finds nothing; with show ON the slide's items carry runs (AFTER-G4: `/api/state` `pages`, every page) —
  the line and the slide agree. RED at H.
- T3 `test_the_help_says_how_a_bar_is_shaded` (Q-D2e1) — `_empty` and `_waiting` both show the clause; RED at H.
- T4 AFTER-G4 `test_the_studio_paints_each_slide_of_the_pair_as_its_deck_page` (4a; browser, `chrome_kwargs()`, pageerrors []).
- T5 AFTER-G4 `test_each_printed_sheet_carries_its_slide_its_strips_and_its_source[Letter|A4]` (4b; LAW 1 — stage E) +
  `test_an_undrawn_targets_name_is_on_no_printed_sheet` (R-L1 (7) on K sheets). RED at H by P6 (1 sheet, no source).
`tests/reports/test_onepager_painters_render.py` (ADD; skip by name when `soffice` / `pdftotext` is absent, as the module does):
- T6 `test_polaris_takes_no_schedule_so_its_painters_are_not_judged` (Q-D2e2) — `load_compare` of P2's MSPDI: slot None, the P11
  message; GREEN at H — red by M6.
- T7 `test_the_deck_as_libreoffice_renders_it_agrees_with_each_slide_of_the_pair` (4c), T8
  `test_the_pdf_as_poppler_reads_it_agrees_with_each_slide_of_the_pair` (4d), T9
  `test_the_restored_pair_draws_each_slide_as_it_was[pptx|pdf]` (4e), T10 `test_the_pair_is_what_this_module_says` (K >= 2, the hand
  totals 26 / 17 / 121, each item on one page). T7-T10 are GREEN at the G4 head by construction (D2a/D2c/Px built them, P2/P5):
  red-first is by mutant (below), each red BY NAME of leg and slide.

## PINS THAT MOVE (each red first, re-pinned BY NAME with the reason)
- AFTER-G4 `test_lodestar_deck_studio.py::test_a_fitting_list_is_the_old_studio_plus_three_keys` — the 18 K = 1 cases of P7 (their rail
  holds the line): new digests printed by your probe on YOUR tree AND a diff of the regions text before/after showing the ONLY change is
  the `.ls-fine` line (R-37; reason "ruling 15: the page line"); every other case's literal unchanged — if any other moves, STOP.
- `test_lodestar_schedule_card.py::test_the_help_says_what_the_card_offers_the_size_and_driving_slack` — `HELP` gains BUILD 2's clause
  (Q-D2e1 granted only).
HOLD: schedule_card :61/:651 (sentence 1), schedule_words :1832, `test_print_shows_no_page_only_name` (K = 1 states), the 46 tests of
`painters_render`, AFTER-G4 Pb's P10 DOM literals (confirm by a printed run).

## MUTANTS (cap 6; scratch COPY or in memory; each red BY NAME)
M1 the old clause restored → T1, T2. M2 `lodestar_slide.js` served without the `lss-slack` tspan (`srv.assets` patch, as D2p's
`_served`) → T4 names the slides. M3 the pptx writer skips `Done mark` on slides >= 2 (monkeypatch) → T7 "slide 2". M4 the record's
"Done part" cells stripped before restore → T9 (spans 0). M5 AFTER-G4 a sheet without its source line (Pb's print builder patched in
`srv.assets`) → T5 by sheet. M6 POLARIS²'s upload accepts an MSPDI (monkeypatch its reader) → T6.

## MUST HOLD (planner's guess; PLAN-R 3 decides; ONE pytest at a time)
Your files; `test_record_2_2.py` ("22 passed"); lodestar `schedule_card`, `schedule_words` (whole: R-38), `schedule_page`,
`studio_schedule_controls`, `surface_uid`, `change_log_complete`, `studio_api`, AFTER-G4 `deck_studio`, `deck_browser` (Pb's),
`schedule_page_browser` (re-run `…left_to_navigate_are_counted` ALONE), `schedule_card_browser`, `studio_browser`, `progress_browser`,
`page_hygiene(_browser)`; reports `test_onepager_deck_exports.py`, `test_onepager_progress_exports.py`; web `test_axis_titles`,
`test_bar_drill`, `test_presentation_fixes`, `test_monolith_split_contract`, `test_r11_panel_contract`, `test_no_inline_event_handlers`
(the view-layer readers of `lodestar_studio.py`); `tests/guards`, `tests/installer` one file at a time. Lockstep `test_lodestar_pyz.py`
+ installer wheel: EXPECTED red, "REBUILD NEEDED: lodestar_studio.py".

## GATE
The common gate; the 3.10 probe: `_slack_section` and `_empty` rendered under the uv 3.10 with
`PYTHONPATH=<wt>/src` (strings only). Here (`which`): `/usr/bin/soffice`, `/usr/bin/pdftotext`,
`/usr/local/bin/pdftoppm`; one LO render of the pair 1.5 s (P2).

## RENDERS (budget 6; `chrome_kwargs()`; `$B/scratch/D2e/shots/`; LOOK, one line each)
AFTER-G4: the pair's studio, page 2 via the pager, rail open on "Driving slack": Dark, Bright, High contrast, Console (4) — the line reads whole
beside the switches, the runs and spans on the slide; its print, sheet 2 → PNG (1) — strips, slide, source line, white ground; the
`_waiting` page's "What a schedule gives" open, Bright (1). R-3's two by-eye items (the PPTX span over the bar's white line; the 1-pt mark
under an inside label): LOOK at the LO render of page 2 (`pdftoppm`) — say what you saw, or UNVERIFIED.

## NUMBERS and LAW 1 — the lead's model checks this (stage E; each with its proving line in your RETURN)
NUMBERS: the pair's K = 3 and per-page 41/8/5 · 41/9/6 · 39/9/6 (P2), the hand totals 26 / 17 / 121; AFTER-G4 the print's sheets == K on
Letter and A4 and the 18 digests (P7). LAW 1: AFTER-G4 R-32's source line on EVERY printed sheet (byte-equal to the export's `source`); both strips per
sheet; an undrawn target's name on no sheet and in no export (R-L1 (2)/(7)); the page line and the help name no task; the record restore
carries only what the slide showed (P5: slack state, runs, parts).

## CROSS-STAGE (printed lines force each)
1. Pb built the pager / print / `pages`; you read them. A Pb name that differs from IN: use Pb's, say so.
2. Pj (G5, beside you) owns POLARIS²'s scripts and five browser files + `test_onepager_deck_browser.py`; T6 uses POLARIS²'s ROUTE only
   (no script) — if Pj's tree changes the upload refusal, the lead re-runs T6 at the G5 join.
3. Pe (G6) judges five painters per page for BOTH programs and all views; your judge is the SCHEDULE pair's D2 content per slide —
   Pe reuses your pair builder by import (keep it a module-level function, no fixture-only state).
4. R-35: the pair's continued swimlane's change summary counts the whole swimlane — no sentence, no assertion of it (stage E).

## LEAD DECISIONS (default built · cost of each side)
- Q-D2e1 the help's shading clause (plan9 item 1): DEFAULT add it and GRANT `test_lodestar_schedule_card.py`'s `HELP` (one literal, red
  first) · vs no grant: SCHEDULE_HELP stays silent on shading (true, incomplete; T3 dropped; nothing moves).
- Q-D2e2 THE FIVE for a schedule = LODESTAR screen, LODESTAR print, PPTX via LibreOffice, PDF via poppler, the record restore; POLARIS²
  excluded with its premise pinned (T6) — DEFAULT · vs plan9's literal five (POLARIS²'s two pages fed the pair's layout JSON: red by
  design: R-22 dropped their span/run code) · vs four (no restore leg: D2a's record tests cover the cell; −T9, −M4).
- Q-D2e3 BUILD 1's and BUILD 2's words: the operator's to reword (one constant each).
- Q-D2e4 the explainers (`_SCHEDULE_HOW` "A check beside a shape means its schedule holds it at 100 % complete", `compare_explainer`'s
  `what`): DEFAULT unchanged (silent on shading, not false; their pins are `test_lodestar_schedule_words.py`'s) · vs one sentence each
  (OWNS-CHANGE of that census file, its TABLE untouched).

## WHAT FELL (plan9 D2e / D2-PLAN at d20f393d)
1. plan9 (a) row 16 "no test pins `_SLACK_WHERE`" — `test_lodestar_schedule_card.py` :61 pins its FIRST sentence (P8): keep it.
2. "shaded from its % complete" (item 1) — the operator's "work done through the Stop date", whole days, no summary (L-1, L-15).
3. "bars at 0 / 40 / 100 %" — percent places no shading; the pair carries Stops, totals by hand.
4. "Polaris²'s two pages from the same layout JSON" — R-22 (grep 0, P11); the print sheet and the restore stand in.
5. "rebuild the .pyz" — the lead does (`_COMMON-R3`). "G4, ALONE" — PLAN-R: G5 beside Pj, after Pb.
6. "ONE slide" — the pair is K = 3, judged per slide; spans counted by `Done part: ` (A177 R-2; `Done: ` is the CHECK) in shape names /
   `%` comments — never in the LO render (plan9 [D2B-07]).
7. plan9's `test_the_page_only_names_are_not_printed_with_the_slack_run_on` — R-L1 (7) is ALREADY pinned at H
  (`test_print_shows_no_page_only_name`, "target-on") under `emulate_media` (that it fires no `beforeprint` is UNVERIFIED): Pb's K
  sheets may not be seen by it — T5's undrawn-target twin covers the K-sheet print.
UNVERIFIED: every AFTER-G4 line; LibreOffice on CI (skips by name); the strips' letter-spacing elsewhere; R-3's by-eye items.

## RETURN (≤ 300 words, `$B/notes/D2e-RETURN.md` and your answer) — the common list, plus each AFTER-G4 line as printed on your tree,
the new `_SLACK_WHERE` / help text verbatim, the agreement table (painter × slide → runs, labels, spans, marks), the 18 digests old → new,
mutants' red names, the LOOKs, "REBUILD NEEDED: lodestar_studio.py", `OWNS-CHANGE REQUESTED` lines, NUMBERS / LAW 1 lines.
