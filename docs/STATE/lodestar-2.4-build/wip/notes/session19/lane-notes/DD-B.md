# DD-B notes (builder, DD-a then DD-b), session 19, lead A185
Brief: $B/lanes/DD-BUILD.md (read whole). T = $B/wt/DD (f197e16, detached). Times UTC from `date -u`.
Thu Dec 17 13:58:55 UTC 2026
Read whole: DD-BUILD.md, DESIGN-DD-v3.md (501 l), ATTACK-DDR.md (272 l), DDR-A.md, LEAD-RULINGS-A185 (R-175..R-180), S19-lead.md,
DD-v3.patch (1272 l, all hunks). $S = $B/scratch/DD-B; $S/t0 = a pristine copy of T (tar of f197e16's tree, 00_REFERENCE_INTAKE symlinked).
`git apply --check DD-v3.patch` on T: clean (16 files).

## QC-3 — premises DD-a / DD-b rest on, attacked on pristine t0 (13:59Z)
- A1 reader = file: probe/premises.py on t0 (IMPORT t0/src): LTF oracle 2025-02-07T17:00:00 reader 2025-02-07 17:00:00; LTF2 2025-03-10 / same;
  Hard_File 2026-07-07T17:00 / same; jacked_up_1 None / None. HOLDS.
- A2 T cannot carry it: "P2 OnePagerDoc has status_date: False". HOLDS (the change is needed).
- T8 premise: OnePagerDoc( constructors in src: lodestar_schedule.py:239 (document), session_payload.py:554 (schedule_from_record),
  reports/onepager.py :1483 / :1498 / :1509 (Excel lists). POLARIS² (web/app.py, chrome.py) imports from onepager_common only
  COMPARE_EXPLAINER (chrome.py:34); no web/app.py import of lodestar_schedule. HOLDS (T8 can pin it).
- the data-date assignments (A4 / F3 doors): onepager_today = only at server.py:902 (_preview copy), onepager_actions :376/:384
  (set_today), session_payload :1279 (restore). HOLDS (the seam data_date() reads that one slot).
- F5: onepager_actions.py:374 docstring 'the slides to the computer's date.' and onepager_common.py:153 '#: computer's date' — present on T. HOLDS.
- README: :14 "your computer's date unless", :19 "**Computer's date** puts it back." (NOT named by DD-v3: a THIRD README sentence DD makes
  false — the button reads "File's status date" on a status page), :95 "go back to the computer's date". 

## BUILD (14:00Z-) on T = $B/wt/DD
- 14:00Z `git apply DD-v3.patch` on T (16 files). Baseline witness module on T (prototype as is): `25 passed in 64.75s`
  (runs/base_status_T.log). CAVEAT (QC-1, mine): my F1 edit to lodestar_studio.py landed ~14:00:30Z WHILE that run
  was going (modules imported at collection, before the edit): informational only. From here every measurement runs
  on a SNAPSHOT copy of T ($S/probe/snap.sh -> $S/snapN), never on T while I edit it.
- F1 (lodestar_studio.page_model): the `st.onepager_today is None` guard dropped; under a typed date the words drop
  " The data date follows the CURRENT schedule —" -> "… is earlier than the PRIOR's (Y). Swap if the roles are reversed."
- F5: onepager_actions.set_today docstring; onepager_common.OnePagerSession.onepager_today comment. Plus the same
  false sentence in four more docstrings DD's change touches: lodestar_studio._scrubber, lodestar_launch.lodestar_launch_html,
  onepager.today_words, onepager.onepager_layout (:229). POLARIS²-only sentences left (web/onepager.py :810 / :905,
  onepager_compare :910 / :1025, docs/USER-GUIDE.md :332): POLARIS² has no restore door and loads Excel lists only
  (app.py op_actions.* census: no restore; load_list -> read_list), so its lists never carry a status date — true there.
- README (lodestar/README.md): :14-19 W10 + F8 (the status date default, typed wins, "File's status date" puts it back,
  typing today pins it); Swap sentence + the W6 warning; :95 palette; the Restore paragraph gains the F6 limit.
  NOTE: DD-v3 named :14 and :95 only; :19 "**Computer's date** puts it back." is a THIRD sentence DD makes false (fixed).
- Tests: module docstring (no longer "PROTOTYPE"); T4r's LAW-1 check FIXED (TEETH in the prototype: it searched pdf /
  xlsx bytes AS WRITTEN — deflated zip members and PDF streams — so a date could never be seen there; now _inflated()
  with a positive control: the CURRENT's date IS seen); NEW: F1 test_the_reversed_roles_alert_shows_under_a_typed_date_too;
  F6 test_a_restored_reversed_pair_shows_no_alert_and_no_export_carries_the_priors_date[pptx|pdf|xlsx]; F3
  test_a_typed_date_wins_on_the_timeline_over_the_status_date_and_the_clock, test_a_typed_date_wins_on_compare_and_survives_swap,
  test_a_typed_date_wins_after_a_timeline_restore[pptx|pdf|xlsx|title], test_a_typed_date_wins_after_a_compare_restore_and_its_swap[pptx|pdf|xlsx];
  T8 test_a_status_date_is_set_only_by_the_schedule_door_and_the_record_reader, test_polaris_reaches_none_of_the_data_date_seam.
- Pins: old line in a comment + "RE-PINNED BY NAME (DD-v3 §8 Pn, ruled R-180 Qx)" in P1-P4.
- F4 instrument written: $B/dd/instr/census_dd.py (clock PINNED 2026-12-12; shaded DEFINED = placed items with done_x on
  every slide; population read whole by ElementTree root tag).

## WITNESSES — green on the build, RED on pristine first (14:09Z-14:14Z)
- snap2 (== T, `diff -rq` clean, 14:12Z) — runs/snap2_status.log: `40 passed in 117.89s` (after one fix of MY oracle: the legend
  appears twice in slide1.xml — the shape NAME "Legend text: Data date (…)" and the text run; _legend now reads the
  `<a:t>` run only; snap1: 9 failed on `['1/15/25', '1/15/25'] == ['1/15/25']`).
- t0w = pristine f197e16 src + the built tests — runs/t0w_status.log + t0w_status_line.log: `37 failed, 3 passed in 100.86s`.
  The 3 green on pristine are the GUARDS: G1 (Excel CURRENT -> clock), G2 (Excel list moves nothing), and T8b
  test_polaris_reaches_none_of_the_data_date_seam (A3 holds on T; its teeth are MT8-free: it reads imports).
  Red reasons (line: printed): T1 x5 :183 AttributeError 'status_date'; T2 :192 '2026-09-01' == '2025-02-07'; T4 :205;
  T4r :225 {} == {'current': '2025-03-10'}; W-F1a x3 :255 "each page draws … (this page: 2025-03-10)" not in "… The
  computer's date and marking CUI applied …"; W-F1b :279; T10 :295; T6 x6 :307 KeyError 'status_date'; W9 :334; W10 :344;
  T7p :363; W-F6 :379; F1 :427 `[] == ['The CURRENT...re reversed.']`; F6 x3 :454 `[] == [...]` (the live alert, the
  precondition); F3 timeline :501, compare :514, timeline-restore x4 :557, compare-restore x3 :573 ('2026-09-01' == status
  date: the default to beat); T8a :619 ValueError 'status_date' is not in list (no field on T).
- §8 pins RED first on t0w (runs/t0w_pins.log, the 9 re-pinned tests by -k): `9 failed, 142 deselected in 20.60s` —
  P1 [pptx][pdf][xlsx] TypeError unexpected keyword 'status_date' (_status_taken_away); P3 field list lacks 'status_date';
  P2 x3 (eleven-cells :1476 AttributeError; the numbered series [twelve, hand-built] AND [Hard_File_updated, 138]) — NOTE
  the re-pin touches the WHOLE parametrized test, so both cases move; P4 x2 TypeError.

## ADR TEXT for the lead (default words — the operator's to change; the ADR number is the lead's)
"The data date starts at the schedule's status date. In LODESTAR, a page whose list comes from a schedule draws its red
line at that schedule's status date (on Compare, the CURRENT schedule's; Swap moves it) until the analyst types a date;
a typed date wins on both pages, after Swap, after a reload and after a restore. A list or a schedule without a status
date keeps the computer's date. POLARIS² is unchanged (its lists never carry a status date). If the CURRENT schedule's
status date is earlier than the PRIOR's, the Compare page warns — whether or not a date is typed (under a typed date the
warning does not say the data date follows the CURRENT schedule). LIMIT (accepted, R-180 F6): an export records only the
status date its slide draws — never the PRIOR's (LAW 1, L1) — so after any restore the warning cannot show, and a page
whose status date the export did not record draws the computer's date and says so. NOTE (R-180 F8): on a schedule with
a status date, the way to draw today's date is to type it; it then stays at that date (a 'use today' button may follow
if the operator asks)."

## F4 CENSUS (R-180) — $B/dd/instr/census_dd.py, clock PINNED 2026-12-12
- AFTER (the build: PYTHONPATH=snap2/src == T; population git ls-files of T; .mpp through the bridge db634566), 14:13Z-14:20Z,
  runs/census_build.log: `TOTAL DD-build {'files': 72, 'read': 72, 'status': 67, 'seam_eq_status': 67, 'differ': 0,
  'shaded_clock': 10375, 'named_clock': 274, 'shaded_default': 10375, 'named_default': 274, 'K_moves':
  [('00_REFERENCE_INTAKE/mpp/Hard_File.mpp', 2, 1), ('tests/fixtures/golden/fuse_hardfile/Hard_File.mspdi.xml.gz', 2, 1)],
  'refused': [], 'stamps': {'17:00': 64, 'none': 5, '07:00': 2, '08:00': 1}} | 413s` — 72 of 72 lines SAME.
  (The 25-min `timeout` wrapper was detached with kill -9 of the timeout process at 14:18Z; the census python ran on.)
- BEFORE (pristine f197e16 = $S/t0/src, no seam: the status date TYPED — the typed-date geometry, Q8), 14:24Z-14:34Z,
  runs/census_t0.log: `TOTAL pristine-f197e16-typed {'files': 72, 'read': 72, 'status': 67, 'seam_eq_status': 67,
  'differ': 0, 'shaded_clock': 10375, 'named_clock': 274, 'shaded_default': 10375, 'named_default': 274, 'K_moves':
  [('00_REFERENCE_INTAKE/mpp/Hard_File.mpp', 2, 1), ('tests/fixtures/golden/fuse_hardfile/Hard_File.mspdi.xml.gz', 2, 1)],
  'refused': [], 'stamps': {'17:00': 64, 'none': 5, '07:00': 2, '08:00': 1}} | 658s`.
- The 72 per-file lines (path | status | default | clock K/sh/nm | default K/sh/nm | SAME), doc.status_date column cut:
  `diff census_build.lines census_t0.lines` -> "PER-FILE LINES IDENTICAL (72)". So DD's default geometry == T's geometry
  with the status date typed, file by file. Hard_File.mpp / golden Hard_File: clock (2, 0, 0) | default (1, 0, 0).
- The instrument's teeth (QC-1): probe/census_teeth.py loads census_dd.py and measures the LTF MSPDI twice, the second with
  ONE item's done part and percent taken away: `baseline K/sh/nm (36, 816, 23) | one item's done part and percent taken
  away: (36, 815, 23) | DIFFER` (a first try changing only `percent` read SAME: the shading follows the item's done part /
  the schedule task, not the item's percent — so that probe was not a test of the column; replaced). K's column fired on
  the 2 real files.

## ARCHIVE in a COPY ($S/arch = snap2 + `python tools/lodestar/build_lodestar.py`): "wrote lodestar/LODESTAR.pyz (1,966,534
  bytes, 59 members)"; --check current. Driven as a PROGRAM (probe/pyz310.py, -I) under 3.10.20 and 3.13.18, 14:36Z:
  T default ('2025-02-07','2025-02-07',False); typed ('2025-01-15', True: takeaway "set with the Data date control");
  typed later than the clock 2026-10-20; cleared 2025-02-07; Compare reversed default -> W6 default words; reversed TYPED ->
  "… is earlier than the PRIOR's (2025-03-10). Swap if the roles are reversed." (F1); swapped typed -> no alert; restored
  reversed -> ('2025-02-07', []) (F6). DIGEST md5 45e42e4c8f9d1b90ed594eb02a999306 on BOTH interpreters.

## MUTANTS (probe/mutants.py: ONE change each in a COPY of snap2's src — == T's src; each pattern found exactly once;
## probe/chain.sh runs the 40-test witness module per copy, + P1 for M4/M7/M12/M12w, + P2 for M5). 14:18Z-15:04Z,
## runs/mut/SUMMARY.txt (+ per-mutant logs). ALL RED BY NAME:
- MF1 (R-180 F1's mutant: the `st.onepager_today is None` guard put back): 1 failed — test_the_reversed_roles_alert_shows_under_a_typed_date_too.
- MF1b (the typed words keep the false clause): 1 failed — the same witness.
- MT2 (R-180 F3: the typed date ignored on the Timeline only): 9 failed — test_a_typed_date_wins_on_the_timeline_over_the_status_date_and_the_clock,
  …_on_compare_and_survives_swap (its one-setting check), …_after_a_timeline_restore[pptx][pdf][xlsx][title], plus W-F1b, W9, T7p.
- MT1 (status date before the typed date, both pages): 13 failed (T4, W9, T7p, F1, every F3 witness).
- MT8 (T8's mutant: `status_date=None` added to parse_numbered_workbook's OnePagerDoc): 1 failed — test_a_status_date_is_set_only_by_the_schedule_door_and_the_record_reader.
- M1 17 · M2 13 (incl. F6 [pptx][pdf]) · M3 33 · M4 23 (+ P1 [pptx][pdf][xlsx] 3 failed) · M5 11 (+ P2: 2 failed — the two re-pinned
  tests) · M6 10 (T4r, W-F1a x3, F6 x3 — the LAW-1 witnesses see the PRIOR's date once it is written, F3-C-restore x3) ·
  M7 4 (T2, T4r, T10, F3-T-restore[title]; + P1 [pptx] 1 failed) · M8 5 (T6 x5; the int case is refused either way) ·
  M9 4 · M10 7 · M11 2 (G1, G2) · M12 (READ side, _schedule_from_sheets drops the row) 4 (W-F1a[xlsx], F6[xlsx],
  F3-T-restore[xlsx], F3-C-restore[xlsx]) — P1 is NOT red under it (3 passed): P1 checks the export (write) side, so
  DESIGN-DD-v3 §7's "M12 -> P1 [xlsx]" can only be the WRITE side: added M12w (_schedule_settings writes no row), below ·
  M13 6 · M14 1 (T7p) · M15 10 · M16 9 · M17 1 (W9) · M18 4.
- M12w (the WRITE side: _schedule_settings writes no "{slot} status date" row), 15:06Z: 5 failed — T4r (its xlsx now
  inflated: the CURRENT's date is gone from the workbook), W-F1a[xlsx], F6[xlsx], F3-T-restore[xlsx], F3-C-restore[xlsx];
  + P1 [xlsx] 1 failed. So P1 catches the write side (M4 / M7 / M12w), the witnesses catch both sides.

## GATE (15:06Z-) — statics on T, tests on snap3 (== T: `diff -rq snap2 snap3` = DESIGN-SYSTEM.md only, docs)
- ruff check . "All checks passed!"; ruff format --check . "2504 files already formatted" (after formatting my F1 block);
  mypy src/ strict: 2.3.1 AND 2.5.0 (scratchpad/mypy25, CI's) "Success: no issues found in 195 source files"; bandit -q -r
  src exit 0 (nosec warnings only); node --check lodestar_studio.js OK.
- archive COPY ($S/arch): test_lodestar_py310.py with LODESTAR_PYTHON310=python3.10.20: `11 passed in 15.45s`;
  test_lodestar_pyz.py: `36 passed in 15.52s`.
- 113 non-browser test files naming a changed thing (grep list $S/gate_plain.txt; one pytest per file; runs/gate_plain/):
  107 green (4,329 passed in all), 4 helper modules with no tests (schedule_page.py, deck_population.py,
  page_space_oracle.py, page_space_population.py), audit cui "4 xfailed" and audit tst "3 passed, 2 skipped, 7 xfailed"
  (pre-existing xfails), test_intake_manifest "1 failed, 6 passed, 5 errors" = ENVIRONMENT: the snapshot has no .git
  (`git ls-files … 00_REFERENCE_INTAKE` exit 128) -> re-run on T itself after the browsers.
  POLARIS² guards (A3) green UNEDITED: test_onepager_data_date 7, source 61, page 10, compare_page 18, dd_line_ledger 36,
  dd_line_render 4, deck_page 19, matching_notice 18, change_log_complete 12 (see SUMMARY.txt for each).
- NOTE (F9 reproduced): during the browser battery (16:03-16:07Z) the agent proxy reported 20 refused connections to
  www.google.com:443 — Chromium's own background traffic while my AND other lanes' headless browsers ran; no LODESTAR
  source names that host. Refused by the proxy. Attribution UNVERIFIED.
- Browser files (14, one pytest each, runs/gate_browser/, 16:02Z-16:35Z): 13 green (lodestar deck 13, frame 49, glyph_table 19,
  launch 14, page_hygiene 9, page_space 76, progress 45, schedule_card 13, schedule_page 162, studio 80; web deck 63,
  page_space 44, print_guard_non_chromium 122); web/test_onepager_caption_browser.py "2 failed, 1 passed"
  ([3] and [40]: `assert 495.9784851074219 > 496.5`, the POLARIS² /onepager caption box) — PRE-EXISTING: the SAME two
  fail with the SAME numbers on pristine t0 (runs/caption_t0.log, 16:36Z) and again alone on snap3. Not DD's (POLARIS²'s
  page; DD moves nothing there). NOTE for the lead: environment (fonts?) or a real POLARIS² regression on f197e16 — UNVERIFIED.
- test_intake_manifest.py on T itself (a git worktree): `12 passed in 5.99s` (the snapshot's 5 errors were "no .git").
- Docs-reading tests not in the grep list (DESIGN-SYSTEM.md / README readers), on T: audit doc "1 passed, 16 xfailed",
  precommit_blocklist 179, operator_kit 6, packaging 4, act3_themes_chromium 9, dom_captions_chromium 15,
  launch_sequence 8, target_and_theme 22 — green.
- T == snap3 (diff -rq src tests lodestar docs: no difference) at 16:41Z. `git diff f197e16 | sha256sum` d8697b3c…;
  build patch saved: $B/dd/DD-B-build.patch (1,695 lines, the diff + the new module; `git apply --check` clean on a
  pristine copy).
- 16:42Z R34-on-DD-resolved+Q10b.patch on a copy of the build: `git apply --reject` -> ONE rejected hunk, lodestar_studio.py
  hunk #3 (page_model: R3's `model.notices += _headed_notices(st, model)` — its context was DD-v3's W6 block, which F1
  rewrote). Every other hunk applies. Resolution (as R-180's): the line after the W6 block, before `model.banner, …` —
  done in the copy, parses. For the lead at carry-in.
## Close 16:42:23Z: RETURN written; snap1 / t0w removed; kept t0, snap2, snap3, arch, runs/, probe/.
