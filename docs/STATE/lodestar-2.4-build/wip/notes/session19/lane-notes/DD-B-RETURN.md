# DD-B RETURN — DD (the data date starts at the file's status date), STEP 1 builder, session 19 (lead A185)

Builder DD-B, Opus 5.5 (effort high), 2026-12-17 13:58Z-16:42Z (`date -u`). Brief: $B/lanes/DD-BUILD.md. T = $B/wt/DD
(f197e16, detached). NOTHING committed or pushed. `lodestar/LODESTAR.pyz` and the installers are NOT rebuilt in T
(REBUILD NEEDED: test_lodestar_pyz.py is red on T until the lead rebuilds). Every command and printed line is in
$B/notes/DD-B.md. Scratch is $B/scratch/DD-B: probes in probe/, logs in runs/.

STATUS: DONE. No PRODUCT or NUMBERS question is open. Two NOTEs go to the lead (N1, N2 below); neither stops the chain.

## Files (`git -C T diff f197e16`: 17 modified + 1 new; patch saved as $B/dd/DD-B-build.patch, applies clean to pristine)
- **src** (DD-v3.patch applied clean to f197e16, plus R-180):
  - lodestar/server.py
  - reports/onepager.py
  - reports/session_payload.py
  - web/lodestar_launch.py
  - web/lodestar_schedule.py
  - web/lodestar_studio.py: F1, `page_model` W6 (see Amendments)
  - web/onepager.py
  - web/onepager_actions.py: F5, `set_today` docstring
  - web/onepager_common.py: F5, `OnePagerSession.onepager_today` comment
  - web/onepager_compare.py
  - web/static/lodestar_studio.js
  - Also corrected: four more docstrings that DD makes false (`_scrubber`, `lodestar_launch_html`, `today_words`,
    `onepager_layout`).
- **docs**:
  - lodestar/README.md: W10 + F8 at :14-19, Swap + W6, :95 palette, and the F6 limit in "Restore a slide". :19
    "**Computer's date** puts it back." was a THIRD README sentence DD makes false; DD-v3 did not list it. Fixed.
  - docs/DESIGN-SYSTEM.md :234: the data-date sentence, made true for LODESTAR.
- **tests**:
  - NEW: tests/lodestar/test_lodestar_status_date.py (40 tests).
  - Re-pins, each with the old line in a comment and "RE-PINNED BY NAME (DD-v3 §8 Pn, ruled R-180 Qx)":
    - P1: test_onepager_deck_exports.py
    - P2: test_session_payload_schedule.py
    - P3: test_onepager_schedule_model.py
    - P4: test_pptx_libreoffice_interop.py
- **census instrument (F4)**: $B/dd/instr/census_dd.py, for the lead to commit as `*.py.txt`.

## Amendments built (R-180)
- **F1 (PRODUCT)**: the `st.onepager_today is None` guard is dropped, so W6 shows under a typed date too, with words
  that drop the "data date follows" clause.
  - Witness: `test_the_reversed_roles_alert_shows_under_a_typed_date_too`. It checks the JSON notices and the no-script
    page, through typed, Swap, Swap back and clear.
  - Mutant MF1 (the guard put back) and MF1b (the clause kept) each turn it red BY NAME, and nothing else.
- **F3 (TEETH)**: a direct typed-wins check, `_typed_everywhere`. It checks the state, the takeaway, the takeaway after a
  reload (a second GET), the slide's legend text run and the record (`today`, no status key). Witnesses:
  - `…wins_on_the_timeline_over_the_status_date_and_the_clock`: typed 2025-01-15, earlier than both, and 2026-10-20,
    later than the clock; clear gives W4 exactly.
  - `…wins_on_compare_and_survives_swap`: clear after Swap gives the new CURRENT's date.
  - `…wins_after_a_timeline_restore[pptx|pdf|xlsx|title]`: clear goes back to the status date.
  - `…wins_after_a_compare_restore_and_its_swap[pptx|pdf|xlsx]`: clear gives the clock with W4u exactly.
  - MT2 (the typed date ignored on the Timeline): 9 red BY NAME, including all of the Timeline F3 witnesses.
- **F4 (NUMBERS)**: census_dd.py. The clock is PINNED at 2026-12-12. "Shaded" is DEFINED in its docstring: placed items
  with `done_x`, on every slide. The population is read whole, which fixes DDR-A's 4 KB filter that missed
  NEGFLOAT_SubDay_Probe.xml.
- **F5 (TEXT)**: both sentences are made true, plus the four docstrings above.
- **F6 (disclose)**: README limit line. The witness `test_a_restored_reversed_pair_shows_no_alert_and_no_export_carries_the_priors_date[pptx|pdf|xlsx]`
  checks three things:
  - every byte INFLATED: the PRIOR's 2025-03-10 and 3/10/25 are absent;
  - a positive control: the CURRENT's date is present;
  - after the restore: no alert, PRIOR `status_date` None, CURRENT 2025-02-07.
  - M6 turns it red.
- **F8**: the README says that typing today pins the date.
- **T8** (built in DD-a): `test_a_status_date_is_set_only_by_the_schedule_door_and_the_record_reader` (an AST census of
  `status_date=` and positional reach) and `test_polaris_reaches_none_of_the_data_date_seam`. MT8 (`status_date=None` on
  `parse_numbered_workbook`'s doc) turns it red BY NAME.
- **TEETH fixed in the prototype's own T4r**: its LAW 1 check searched pdf/xlsx bytes AS WRITTEN, which are deflated, so it
  could never see a date. It now inflates every member and stream and has a positive control. M6 and M12w turn it red.

## Witnesses: red on pristine first, green after
- Build (snap2 == T): `40 passed in 117.89s`.
- t0w (pristine f197e16 src + the built tests): `37 failed, 3 passed in 100.86s`. The 3 that pass are the guards (G1, G2,
  and T8b on POLARIS² imports, which holds on T). Every other test is red, with the reason logged per line.
- §8 pins on t0w: `9 failed, 142 deselected`.
  - P1 ×3 and P4 ×2: TypeError `status_date`.
  - P3: the field list.
  - P2 ×3: BOTH cases of the parametrized series move, plus the eleven-cells test.

## Mutants (ONE change each, in COPIES of the built src; runs/mut/SUMMARY.txt) — ALL RED BY NAME
- New mutants:
  - MF1: 1 red; MF1b: 1 red; MT1: 13 red; MT2: 9 red; MT8: 1 red.
- DD-v3 §7 mutants, witness module:
  - M1: 17; M2: 13; M3: 33; M4: 23 (+ P1 ×3); M5: 11 (+ P2's two); M6: 10 (T4r, W-F1a ×3, F6 ×3).
  - M7: 4 (+ P1 pptx); M8: 5; M9: 4; M10: 7; M11: 2.
  - M12 READ side: 4 red; P1 stays green. M12w WRITE side: 5 red (+ P1 xlsx).
  - M13: 6; M14: 1; M15: 10; M16: 9; M17: 1; M18: 4.
- Note on M12: DESIGN §7's "M12 -> P1[xlsx]" holds only for the WRITE side. P1 checks exports, not reads.

## Census, F4 (clock pinned 2026-12-12)
- AFTER, on the build: `{'files': 72, 'read': 72, 'status': 67, 'seam_eq_status': 67, 'differ': 0, 'shaded_clock': 10375,
  'named_clock': 274, 'shaded_default': 10375, 'named_default': 274, 'K_moves': [('00_REFERENCE_INTAKE/mpp/Hard_File.mpp',
  2, 1), ('tests/fixtures/golden/fuse_hardfile/Hard_File.mspdi.xml.gz', 2, 1)], 'stamps': {'17:00': 64, 'none': 5,
  '07:00': 2, '08:00': 1}}`.
- BEFORE, on pristine f197e16 with the status date TYPED: an identical TOTAL, and all 72 per-file lines are IDENTICAL
  (diff empty). So K 2 -> 1 is the typed-date geometry.
- Instrument teeth: with one item's done part taken away, `(36, 816, 23)` becomes `(36, 815, 23)` and the line reads DIFFER.

## Gate
- Statics:
  - ruff check . clean; ruff format --check . "2504 files already formatted".
  - mypy src/: 2.3.1 AND 2.5.0 "Success: no issues found in 195 source files".
  - bandit exit 0.
  - node --check OK.
- Archive rebuilt in a COPY:
  - test_lodestar_py310.py (python3.10.20): `11 passed`.
  - test_lodestar_pyz.py: `36 passed`.
  - The archive run as a program under 3.10 and under 3.13 (F1, F3 and F6 paths): DIGEST md5 45e42e4c… on BOTH.
- Test files: 127 files that name a changed thing (grep list), one pytest each, plus 8 more files that read the docs.
  - All green except one: web/test_onepager_caption_browser.py [3] and [40] (`495.978 > 496.5`, POLARIS²'s /onepager).
    This is PRE-EXISTING: the same two fail with the same numbers on pristine f197e16, and again when re-run alone (N1).
  - test_intake_manifest is green on T (12). Its errors on the snapshot came from the snapshot having no .git.
- POLARIS²'s guards (A3) are green UNEDITED:
  - data_date 7, source 61, page 10, compare_page 18;
  - dd_line_ledger 36, dd_line_render 4;
  - deck_page 19, matching_notice 18, change_log_complete 12.
  - T8 is green.

## UNVERIFIED
- The caption-browser failure's cause (N1): environment fonts, or a real POLARIS² regression on f197e16.
- F9 / N2: the proxy refused www.google.com:443 ×20 twice while headless Chromium batteries ran (mine and other lanes').
  Which process made those calls is unknown.
- The full suite was not run; CI is the judge.
- The JS words W3 and the tour demo line are checked only by `node --check` and by reading.
- The 00:00 status stamp case (no instance in the 72 files).
- The operator's own file (not in this container).
- The witness module itself was not run under 3.10. The archive was driven over HTTP under 3.10 instead.

## Operator-facing sentences built (ALL default words, the operator's to change)
- **Takeaway brackets**:
  - W1: "(the file's status date)".
  - W1u: "(the computer's date: the restored file does not record this schedule's status date)". Compare says "the
    CURRENT schedule's".
  - W2: "On this slide the data date is X (the CURRENT schedule's status date)."
- **W3**: the button "File's status date"; the palette "Use the file's status date".
- **W4**:
  - "Data date cleared — on this page the red line is drawn at the file's status date, X; each page follows its own
    schedule's status date, or the computer's date where it has none." Compare says "the CURRENT schedule's".
  - "Data date cleared — on this page the red line is drawn at the computer's date; each page follows its own
    schedule's status date, or the computer's date where it has none."
- **W4u**: "Data date cleared — the red line is drawn at the computer's date: the restored file does not record this
  schedule's status date. Load the schedule itself to use it." Compare says "the CURRENT schedule's".
- **W6** (heading "Status dates"):
  - "The CURRENT schedule's status date (X) is earlier than the PRIOR's (Y). The data date follows the CURRENT schedule —
    Swap if the roles are reversed."
  - Typed (NEW, F1): "The CURRENT schedule's status date (X) is earlier than the PRIOR's (Y). Swap if the roles are
    reversed."
- **Swap messages**:
  - W7: "Prior and current swapped. The data date is now the CURRENT schedule's status date, X."
  - W7u: "Prior and current swapped. The data date is now the computer's date: the restored file does not record the
    CURRENT schedule's status date. Load the schedule itself to use it."
  - W7c: "Prior and current swapped. The data date is now the computer's date."
- **W8**: "No data date was set in the export: each page draws its schedule's status date (this page: X), or the
  computer's date." This is followed by lane S's marking part.
- **W9**: "X · file status date" / "Timeline X · Compare Y".
- **W10** tour: "The red line, its caption and the legend follow the date you set here on both pages and in every
  PowerPoint. Leave it blank and each page starts at its schedule's status date — or, for a list or a schedule without
  one, the computer's date."
- **JS demo**: "The data date is the file's status date until you set one."
- **Refusal**: "… carries a status date that is not a date".
- **README (NEW)**:
  - "… a red line at the **data date** — the schedule's own **status date** when the file has one (on Compare, the
    CURRENT schedule's), else your computer's date — unless you set one … (one setting for both pages; the date you set
    wins on both, …) … **File's status date** puts it back (**Computer's date** for a list or a schedule without one).
    On a schedule with a status date, to draw today's date, type it: it then stays at that date and does not move on
    with the days."
  - "**Swap prior and current** trades the two lists over — and, unless you set a data date, whose status date the red
    line starts at. If the CURRENT schedule's status date is earlier than the PRIOR's, the page warns you, so you can
    Swap if the roles are reversed."
  - The palette list: "go back to the file's status date (or the computer's date)".
  - Restore: "An export records only the status date its slide draws (the schedule's on the Timeline, the CURRENT
    schedule's on Compare, and none when you set a data date), never the PRIOR's: after a restore the warning that the
    CURRENT status date is earlier than the PRIOR's cannot show, and a page whose status date the export did not record
    draws the computer's date and says so — load the schedule itself to use its status date."
- **ADR text** (for the lead to number): in $B/notes/DD-B.md, under "ADR TEXT".

## Notes for the lead
- **N1**: web/test_onepager_caption_browser.py fails the same way on pristine f197e16 (POLARIS², not DD).
- **N2**: the proxy refused www.google.com ×20 during the browser batteries (R-180 F9 reproduced).
- **Carry-in**:
  - `git apply -3` for the palette hunk, as R-180 says.
  - R34-on-DD-resolved+Q10b.patch was written against DD-v3. My F1 changed the W6 block in `page_model`, which is where
    R3's `_headed_notices` line goes (after the block). MEASURED 16:42Z on a copy of the build: `git apply --reject` leaves exactly ONE rejected hunk, lodestar_studio.py hunk #3. The resolution is the same as R-180's: put the line after the W6 block, before `model.banner, …`. It parses.
