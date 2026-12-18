# P-B — lane P BUILD round, STEP 1: the BUILDER (P1 the sheet + P2 the guard and the words), session 18, lead A184
Agent: P-B, Opus 5.5 (EVERY agent of session 18 is Opus 5.5; Fable spent until 2026-12-17 05:00Z). Started 2026-12-12T16:40:49Z (date -u).
T = $B/wt/PB (detached ba09ff5). Scratch $B/scratch/P-B/. Design: $B/lanep/DESIGN-P-v3.md (R-169 Q-a..Q-j YES; R-168).
No predecessor notes existed (fresh start).

## Read whole (before 16:41Z)
_COMMON-S18/S17/S16, STAGE-RULES, LEAD-RULINGS A181/A182/A183/A184, lanes/P-BUILD.md, DESIGN-P-v3, P-F2.md, P-v3.patch,
dlg2/lsrun.py, pdfmatrix.py, p-f2/pdfm3.py, p-f2/README.txt.

## Import trap
/tmp/claude-0/s/670510468272/scratchpad/build/wt/PB/src/schedule_forensics/__init__.py

## QC-3 — the premises the build rests on, each attacked on the UNTOUCHED T (times from date -u)
Probe: P-F2's $B/lanep/dlg2/p-f2/pdfm3.py (a copy-free run; it imports dlg2/lsrun.py) on T; logs $S/qc3/T-{deck,event,guard}.log.
- A1 "T's deck prints the wrong sheets on short paper / scaled" — HELD (red reproduced): k3 Letter/A4 100% 3 sheets OK; A5/Executive/B5/
  Statement/Letter 120/130/A4 110 -> 7 sheets mk [1,0,2,0,2,0,1]; Letter 106/110, A4 103 -> 6 sheets mk [1]*6; A6 100 -> 8; A6 200 -> 14, mk all 0.
- A2 "T serves no printguard.js; T's page is never lifted" — HELD: every T case lifted=False.
- A3 "Ctrl+A's selection survives beforeprint on T" (W12 red) — HELD: example 4297->4297, k3 4408->4408, /launch 2197->2197,
  compare 11392->11392; #lsTitle [0,19,19]->[0,19,19]. Window scroll on every page: scrollTo(0,1400) -> [0,0] (N1: the document never scrolls).
- A4 "T prints nothing marked where nothing prints, and a non-Chromium deck prints K sheets with no notice" — HELD: /launch, empty
  studio, empty compare: 1 sheet, mk 0, lines 0; non-Chromium k3: 3 sheets, notice 0; flipped: umk [2,2,2] ink 5.48; example K=1: 1 sheet mk 2.
- A5 "#lsPrintPages is a BODY child (so a body>* hide rule reaches the deck)" — HELD by reading lodestar_studio.js printPages():
  D.body.appendChild(all) where all.id = "lsPrintPages".
- A6 "the archive builder needs no list edit" — HELD: tools/lodestar/build_lodestar.py static_assets() reads server.py's STATIC_ASSETS by ast.
- A7 "Java is here (the twin's K=2 deck can run)" — HELD: /usr/bin/java present.
- A8 "the 13 pins pass on T as they stand" — HELD ($S/qc3/T-pin-*.log): deck_studio 13 passed, launch 5, server 197, pyz 36,
  deck_browser 13, page_hygiene 13, progress_page -k "source_line_longer or source_line_cut" 20 passed.
Nothing fell; the plan (v3 §3) stands as designed. Only correction to v3 found so far: none.

## RED on T (the two NEW modules written first; src untouched) — 16:48:58Z
cmd: cd T && PYTHONPATH=T/src:T/tests python -u -m pytest tests/lodestar/<file> -q -p no:cacheprovider -rA --tb=line
- test_lodestar_print_sheets_browser.py: "11 failed, 7 passed in 40.59s" ($S/red/T-sheets.log).
  RED: W1 k3 (157 faults, first "A5 100 %: prints 7 sheets, not 3"); W1 twin (Java ran; 114 faults, first "A5 100 %: prints 5
  sheets, not 2"); W2 [k3 unclassified], [pair], views x4 (each first fault "A5 100 %: prints … sheets"). W4 x2 and the m7in twin:
  ERROR-shaped red ("the mutation's anchor moved": the new rule is their anchor — they are guards, not witnesses of the defect).
  GREEN on T as designed (regression guards): W3 (one slide, 14 cases), W5 x4 (ink), mInk / mInkZone twins (anchors exist on T).
- test_lodestar_print_guard_browser.py: "41 failed in 25.06s" ($S/red/T-guard.log) — every test red, each for its reason:
  W6 deck/pair "prints 3 sheets"/"prints 14 sheets" (unclassified pair), one/empty/launch "the sheet reads ''…" or "0 strips";
  W6 flip red; W6 hostile x5 red (anchors absent / the deck prints); W7 x2 red; W8 x6 "Chromium did not lift the guard";
  W9 guarded "[('2027', 1.7…)]" (the slide prints), nothing "[]" (empty sheet); W10 AttributeError PRINT_GUARD_NOTICE;
  W11 "assert 404 == 200"; W12 one [4297,4297,1] title [[0,19],[0,19]], deck [4444,4444,1], launch [2197,2197,1], pair [11211,11211,1];
  twins red on anchors (KeyError 'printguard.js', CSS anchors absent).

## BUILT (in T only, the owned files) — 16:53:23Z
- P1 16:49Z: lodestar_studio.css .ls-print-page height:7.3in -> height:100vh;box-sizing:border-box;overflow:hidden; + its comment.
  GREEN: test_lodestar_print_sheets_browser.py "18 passed in 43.99s" ($S/green/P1-sheets.log) — W1 k3 + twin (Java ran), W2 x6,
  W3, W4 x2, W5 x4, twins m7in / mInk / mInkZone.
- P2 16:50Z: P-v3.patch's hunks (git apply --include) for server.py (STATIC_ASSETS printguard.js FIRST + comment),
  lodestar_launch.py (import, head script first, guard after .ls-root), lodestar_shell.py (_HEAD, PRINT_GUARD_NOTICE,
  PRINT_NOTHING, print_guard(), frame()'s line), lodestar_studio.py (_export_section's sentence), lodestar_studio.js (palette
  label); MINE: the _HEAD comment ("the print guard's script FIRST … then the view switch") and the CSS guard block appended
  after the print block WITH a header comment (v3 §3.3's rules verbatim).
  GREEN: test_lodestar_print_guard_browser.py "41 passed in 27.55s" ($S/green/P2-guard.log).
- README (lodestar/README.md, the export bullet): the patch's Print sentence + limits AND the Q-g sentence ("With scripting
  switched off nothing can clear a selection: part of the page selected and printed with "Selection only" still comes out as one
  blank sheet without the marking (nothing of the slide is on it) — do not use that option."), rewrapped <= 100 cols.
  THESE ARE THE OPERATOR'S WORDS TO CHANGE (R-169 Q-i; R-100 Q5 for PRINT_NOTHING; the studio sentence and palette label too).
- PINS moved BY NAME, each old line kept in a comment with its ruling (R-169 / R-100 Q7): see "PINS" below.
- Statics 16:52Z: ruff check "All checks passed!"; ruff format --check "2470 files already formatted" (my two new files were
  formatted by ruff format); mypy src/ "Success: no issues found in 195 source files"; bandit -q -r src exit 0;
  node --check lodestar_studio.js exit 0.
- 3.10 probe (archive BUILT IN A COPY $S/pyz, "wrote lodestar/LODESTAR.pyz (1,961,329 bytes, 60 members)", python3.10.20 -I,
  $S/probe310.py): /static/printguard.js 200 sha256 bb0f76e81a87e9f3 (= the src file's), /launch /onepager /onepager-compare 200,
  one guard each, printguard.js before lodestar_view.js, the guard after the frame's last bar.

## PINS moved (v3 §8, 13 entries incl. 8b) — each BY NAME, the old line kept in a comment with R-169 / R-100 Q7
1. test_lodestar_deck_studio.py NEW_FINE (used by test_a_fitting_list_is_the_old_studio_plus_three_keys): the studio's new
   sentence; old text in a comment (R-169; R-100 Q6; R-97).
2. test_lodestar_launch.py::test_the_compliance_chrome_and_the_drawer_are_the_frames_own: count(CUI_MARKING) 2 -> 4 and
   count(UNCLASSIFIED_MARKING) 2 -> 4 (the guard's two bars carry the text; the two re.findall bar asserts NOT moved).
3. test_lodestar_launch.py _LAUNCH_ASSETS (…every_asset_the_page_loads…): += "/static/printguard.js".
4-7. test_lodestar_server.py _STUDIO_SCRIPTS (test_every_asset_the_pages_load_is_served_and_there_is_no_ai[4 params]):
   "/static/printguard.js" FIRST; old list in a comment; the docstring-comment above says the guard is first.
   (+ _STATIC_PROBES "/static/printguard.js": 200 — a NEW probe (W11), not a moved pin; the four Polaris² 404s stay.)
8. test_lodestar_pyz.py: MEMBERS += printguard.js (after lodestar_view.js); len 59 -> 60; the test RENAMED
   …exactly_59_members… -> …exactly_60_members… (old name in a comment).
8b. the same test: assert all("/lodestar" in m or "/fonts/" in m …) -> shared == ["schedule_forensics/web/static/printguard.js"]
   (an EXACT list — R-169 Q-h).
9. test_ls08_a_crlf_checkout_builds_the_identical_archive — moves with MEMBERS, no edit.
10-11. test_lodestar_deck_browser.py H_CENSUS 594 -> 599, 878 -> 883 (the guard's five elements; ids / sha / svg unchanged).
12. test_lodestar_progress_page.py::test_a_source_line_longer_than_one_line_of_type_is_whole_on_every_sheet — TIGHTENED
   (`if k == 1 or paper != "A6":` dropped: always == k), docstring corrected; the CUTS `under-the-foot` comment corrected.
13. test_lodestar_page_hygiene.py::test_every_page_opts_out_of_the_browsers_translation — docstring only.
No other existing assert changed.

## DEVIATIONS from v3 (named, none changes behaviour)
- W2's Compare deck is dx._cap_pair() (the 130-row pair, ordinary file names; K = 3), on all 14 cases incl. A6 200 % — NOT the
  _long_named("long") pair: at A6 200 % that pair's bottom strip is CUT (the named bound, v3 §4; a README limit), so it cannot be
  a positive witness there; the long-name pair stays held by progress_page's tightened pin 12 (K sheets on A6).
- W6/W8 read the guard's sheet STRICTLY: its whole normalised text must EQUAL marking + sentence + marking (no other word), and
  its two strip bands each read the marking (joined). W4's oracle is the OLD rule served in memory (same words, same order).
- In-file test_mutation_* twins (repo convention) beside the copy mutants: m7in, mInk/mInkZone, mSel, and two hide-copy twins
  (layered removed / two-ids; @layer + id copy removed / classes).
- NEW mutant beyond v3 §7: mFoot (the deck sheet's middle row fixed at 7.3in: bottom strip / source pushed off the sheet) — W4's teeth.

## THE GATE on T (one file per run, $S/gate/*.log; finished 17:10:21Z)
print_sheets 18 passed · print_guard 41 · deck_studio 13 · launch 5 · server 197 · deck_browser 13 · page_hygiene 13 ·
progress_page 83 · studio_browser 80 · frame_browser 49 · launch_browser 14 · page_hygiene_browser 9 · progress_browser 45 ·
page_space_browser 76 · studio_api 27 · studio_schedule_controls 51 · surface_uid 26 · schedule_card_browser 13 ·
glyph_table_browser 19 · deck_page 3 · web/monolith_split_contract 88 · web/presentation_fixes 5 · web/bar_drill 6 ·
web/axis_titles 35 (+3 skipped, as on T) · guards/intake_manifest 12 · reports/onepager_summary_fit 5 · guards/precommit_blocklist 179.
- pyz: "4 failed, 32 passed" — the LOCKSTEP reds, REBUILD NEEDED: test_committed_pyz_is_byte_identical_to_a_fresh_build,
  test_members_are_exactly_the_allowlist_and_each_is_its_source_verbatim, test_the_archive_holds_exactly_60_members_…,
  test_static_members_are_exactly_what_the_server_serves. In a COPY with the archive rebuilt ($S/pyz2, "wrote lodestar/LODESTAR.pyz
  (1,961,329 bytes, 60 members)"): those four GREEN ("2 failed, 34 passed": the 2 = copy-environment, no .githooks/pre-commit in the
  copy — FileNotFoundError; green on T); test_lodestar_py310.py with LODESTAR_PYTHON310 set, on that rebuilt archive: "11 passed".
- schedule_page_browser: "1 failed, 161 passed" — test_mutation_schedule_forms_left_to_navigate_are_counted "timed out: CURRENT
  loaded" (the named environment-only hang, _COMMON-S16); RE-RUN ALONE once: "1 passed in 3.86s" (load, not the change).
- Statics: see BUILT. 3.10: see BUILT (probe) + py310 module 11 passed on the rebuilt archive.

## PIN 12 red first (a copy: every changed file restored from HEAD ba09ff5 but the tightened test; $S/pin12.log)
"2 failed, 2 passed, 79 deselected": [deck] and [deck-of-a-pair] "AssertionError: A6 … where 7 = _pdf_pages(…, 'A6')"; GREEN on T
(progress_page 83 passed).

## MUTANTS — each in a COPY ($S/mut/<name>: T's src/tests/tools/lodestar, the intake symlinked; $S/mut/mutate.py; logs $S/mut/*.log)
Every one RED BY NAME on its witness (the copy's in-file twins also go red there on their anchors — not counted):
- m7in (sheet 7.3in): W1 k3 + twin, W2 x6, W4 x2 — "11 failed".  mFoot (middle row 7.3in, NEW): W1, W2, W4 x2 — "10 failed".
- mInk (deck strips' print-color-adjust): W1, W2, W5[deck-cui/-unclassified].  mInkZone (OWED by v3; the K=1 zone's):
  W3 + W5[one-cui/-unclassified] — "4 failed".
- mPG (printguard never adds the class): W1, W2, W3, W4, W5[deck], W8 x6 — "22 failed".
- mHide (three hide rules emptied): W6 deck/one/pair x CUI/UNC, flip, hostile x5 — "14 failed".
- mVis: W6 x10 + flip + hostile + W9[guarded-*] — "22 failed".  mEmpty: W8 x6 + W9[nothing-*] x4.
- mMark (python seam: no data-ls-mark on the guard's bars): the flip test (stale CUI) — "1 failed".
- mGuardInk: W6 x10 ("0 strips read the marking"), W8, W9 ("… • CUI', 2.3") — "32 failed".
- mSel / mSelAsync: W12 [one, deck, launch, pair] (selection kept: 4402/4549/2197/11316, title [0,19] kept) + the mSel twin.
- OWED twins (ADR-0566's): mIdHide (the id-boosted hide copy removed) -> test_without_the_layer_the_id_boosted_hide_copy_still_holds
  "prints 14 sheets"; mLayerHide (the layered hide line removed) -> test_a_page_print_rule_cannot_show_what_the_guard_hides[two-ids]
  "prints 14 sheets" — each under a hostile force-show rule, one at a time.
- mPlainHide (the plain unlayered hide copy removed): red ONLY on anchor errors — behaviourally EQUIVALENT: the id-boosted copy's
  selector matches exactly the same elements (no element has id ls-print-guard) at a higher specificity. Kept for POLARIS symmetry.
- NOT RE-RUN (carried from P-A2 / v3): the brand floor ">= 130" / ">= 0" (P5) — printguard.js is POLARIS's file, unchanged, held
  by tests/web/test_print_guard_non_chromium_browser.py; no LODESTAR witness can see it in Chromium 158.

## UNVERIFIED (also v3 §9)
The real print dialog (D1-D8, "Selection only", Margins None/Minimum) — NOT run by me (the verifier's, R-169); CI's runner having
Java >= 17 for the twin witness (a skip there is a finding, Q-f: read the browser job's log); Chrome/Edge stable, Firefox, Safari;
a physical printer; Windows fonts.
