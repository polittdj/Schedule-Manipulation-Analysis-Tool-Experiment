# LS-FIX2 notes — fixer after verifier 2, lane S (LAW 1), lead A182 — T = wt/LS @ 1bd831ae (lane staged). Started 2026-12-11 01:16Z.
- READ WHOLE: _COMMON-S16.md, STAGE-RULES.md, LEAD-RULINGS-A181.md, LEAD-RULINGS-A182.md (R-101..R-110), lanes/LS.md (incl. R-93/94/98/103/105/110
  amendments), LS-B.md+RETURN, LS-V1.md+RETURN (+ .json findings), LS-FIX1.md+RETURN, LS-RV1.md+RETURN, LS-V2.md+.json+RETURN.
- Scratch: scratch/LS-FIX2/. LS-V2's scratch (this session) is present: its mut.py / show.py / probes can be re-run.
- Import trap: PYTHONPATH=T/src:T/tests -> T/src/schedule_forensics/__init__.py, 3.13.18 (printed 01:16Z).
- MY LIST (R-110 order): 1 LS-V2-F1 + R-103; 2 R-105 item 8; 3 R-108 Nd; 4 T1-T8; 5 G1; 6 E1; 7 X1 (words), X2 (docstring).
## REPRODUCED FIRST on the unchanged T (01:40Z) — `scratch/LS-FIX2/probes/repro.py` -> `repro-before.txt` (in process, the real routes, form route)
- F1 / R-103: CUI export, record's marking key REMOVED, into an Unclassified session: pptx and pdf -> (303, unclassified=True,
  "... The computer's date applied to both pages.") — REPRODUCED (silent, stays Unclassified).
- R-105: an Unclassified export restored into a CUI session: xlsx, pptx, pdf -> unclassified=True, "... and marking Unclassified
  applied ..." — today's behaviour LOWERS the marking (REPRODUCED).
- Nd (R-108): POST /marking with `xyz`, ``, `secret` into a CUI session -> unclassified=True: an unknown word TOGGLES, so it LOWERS a
  CUI session -> LAW 1 PRODUCT (to fix: unknown word changes nothing, refused by name).
- G1: GET /api/state Sec-Fetch-Site `xyz` / `cross-origin` + foreign Origin -> 200 (fails OPEN); `cross-site` -> 403. REPRODUCED.
- E1: a record whose format is 100,000 characters -> the banner is 100,093 characters long, the value whole in it. REPRODUCED.
- T2 behaviour on the tree: `unclassified ` (padded) -> CUI (the tree is right; only the test is missing — M3 is TEETH).
## QC-3 — assumptions, each attacked on the unchanged T
- A1 "a record's marking reaches a session at ONE site": `grep '\.unclassified\s*='` src: restore_payload (session_payload.py) and
  lodestar_actions.set_unclassified, whose only caller is the `marking` action (the analyst's switch). SURVIVES -> R-103 and R-105
  are built together at that ONE site (the lane brief: "if items 1 and 2 meet at one site, build them there together").
- A2 "every door reaches restore_payload": restore_export (xlsx; pptx record; pptx without record via _payload_from_deck; pdf) ->
  restore_payload; restore_export's ONLY caller is lodestar_actions.perform(upload, kind=restore) (grep); reached by
  /onepager/restore/upload and /onepager-compare/restore/upload (server.py _FORM_ROUTES/_KINDS), each form (303) or scripted
  (Accept: application/json). `/api/upload` is refused by `_api` (404). SURVIVES.
- A3 "the PRODUCT's One-Pager reaches the shared restore path": FELL — grep `restore_payload|restore_export|lodestar_actions` over
  src: only web/lodestar_actions.py, web/onepager_actions.py and lodestar/server.py; web/app.py has no restore route (grep
  'restore' in app.py: 0 route). So R-105's change reaches LODESTAR's two routes only; POLARIS² has no route to it (evidence for
  R-105 (a)). POLARIS²'s OnePagerSession protocol has no `unclassified` (onepager_common.py: 0 hits) -> getattr(..., False) = CUI.
- A4 "the page's own marking switch never sends an unknown word": lodestar_shell.marking_info flip is "cui"/"unclassified";
  lodestar_studio.js posts the hidden flip field / S.marking.flip. One existing test sends NO word:
  tests/lodestar/test_lodestar_progress_page.py `_call(live, "marking", page=t)` — it asserts the source line only (to be run).
- A5 "the xlsx and deck doors default an absent marking to cui" (M5/M6 anchors): read — payload_from_sheets
  `settings.get("marking", "cui")`, onepager_actions._payload_from_deck the same. SURVIVES (tests to kill M5/M6 by name).
- A6 "the E1 site is in a file lane S owns": check_format in reports/session_payload.py. SURVIVES. Existing pins hold the echo for
  3, 0, "2", None, True, 2.5, 5, 2.9 (tests/reports/test_session_payload_uid.py, _schedule.py) -> plan: echo ONLY a short numeral
  (None / bool / a number of <= 12 digits / a string that is a short decimal numeral), else fixed words: no pin moves.
## BUILT (01:24Z-01:40Z), each red on the "before" copy (scratch/LS-FIX2/before = T's src from the INDEX, my tests copied in)
- 1+2 (LS-V2-F1 / R-103 + R-105, ONE site): session_payload.restore_payload — `file_unclassified = marking == "unclassified"`;
  `kept_cui = file_unclassified and not getattr(st, "unclassified", False)`; not kept -> set + "marking X applied"; kept -> the
  session untouched and KEPT_CUI (R-105's default words, a module constant) after the "applied" sentence. Docstring + comments.
  NEW tests/lodestar/test_lodestar_lane_s_marking_doors.py (100): 4 doors (xlsx, pptx record, pptx without record, pdf) x 2 routes
  x no-script/scripted x Timeline/Compare record for ABSENT (R-103) and the lowering (R-105); raise and U->U controls; padded /
  re-cased `unclassified` x 4 doors (T2/M3). RED before: 48 failed / 52 passed (red-doors on before: 32 R-105 + 16 absent JSON);
  GREEN 100 passed.
- 3 (R-108 Nd): lodestar_actions perform("marking"): a word that is neither (after strip/lower) -> Outcome(None, MARKING_REFUSED,
  "warn"), nothing changed, no step. NEW tests/lodestar/test_lodestar_lane_s_fail_closed.py.
- 5 (G1): server.py `_OWN_SITES = {"", "same-origin", "none"}`; any other Sec-Fetch-Site value takes the foreign rule
  (top-level navigation to a page only). `_FOREIGN_SITES` removed (now unused). Same new module.
- 6 (E1): session_payload.check_format -> `_format_named`: repeats only a short number (None/bool, |int| < 1e12, finite float
  < 1e12, a string fullmatching [0-9]{1,12}(.[0-9]{1,12})?), else fixed words "the record names no format this program reads; it
  reads formats 1, 2 and 4". Existing echo pins (3, 0, '2', None, True, 2.5, 5, 2.9) unmoved. Same new module.
  fail_closed RED before (constant added to the before copy so it imports): 56 failed / 8 passed (the 8 = controls); GREEN 64.
- 7 X1 words: shortcut.py module docstring, __main__._full_path_env docstring, tools test module docstring. X2:
  mpp_bridge._program_on_path docstring (os.startfile / osascript not found by it).
- 4 TEETH: tools +T6/M1 (each program asked by its own name, Windows branch simulated), +T1/M2 (no-full-path answer never taken,
  any program; through shortcut._interpreter / write_windows), +control, +T5/M14 (every relative entry of any name dropped; and
  through the real opener). dates +T8/M15 (a window of 3/1/0 entries not taken). restore +T7/M11 (sentence on the landed page only).
- PIN MOVED BY NAME: tests/lodestar/test_lodestar_lane_s_restore.py::test_a_restore_that_changes_the_marking_says_so_on_the_landed_page_with_scripting_off
  [timeline|compare] — was U export -> CUI session, unclassified True, "marking Unclassified applied" (a LOWERING, R-105);
  now CUI export -> U session, unclassified False, "marking CUI applied" (still a change of marking; old values in comments).
## GATE 1 (scratch/LS-FIX2/gate1.txt, 28 files one at a time, 01:44-01:55Z): all green but
- the LOWERING pins (R-105), red BY RUNNING: test_lodestar_restore_api.py::test_a_timeline_export_restores_the_slide_its_links_and_its_risks[pptx|xlsx|pdf],
  test_session_payload.py::test_a_restored_timeline_is_equal_to_the_exported_one_links_and_risks_included,
  test_session_payload_uid.py::test_a_record_lodestar_2_1_wrote_restores_exactly_as_2_1_restored_it -> MOVED BY NAME (below).
- test_lodestar_pyz.py: the lockstep pair (REBUILD NEEDED). progress_page 83 passed (its `_call(live,"marking")` with no word now
  gets the refusal; it asserts the source line only — still green; NOTE: that walk no longer changes the marking there).
- The proxy reported www.google.com:443 refused x17 during the browser files (chrome-headless-shell from the test files; R-98's
  class) — not traced.
## PINS MOVED BY NAME (each with its reason beside it in the file)
- test_session_payload.py::test_a_restored_timeline_is_equal_to_the_exported_one_links_and_risks_included: back.unclassified
  True -> False (+ KEPT_CUI in the message); ADDED the same record into Session(unclassified=True): stays True, "marking
  Unclassified applied". RED on before (1 failed), GREEN on T.
- test_lodestar_restore_api.py::test_a_timeline_export_restores_the_slide_its_links_and_its_risks[3]: "marking Unclassified" in
  toast -> NOT in it + KEPT_CUI in it + unclassified False; `now == was` keeps every other field (the marking slot pinned True by
  the separate assert `was[5] is True`). RED on before (3 failed), GREEN on T.
- test_session_payload_uid.py::test_a_record_lodestar_2_1_wrote_restores_exactly_as_2_1_restored_it + its mutation twin
  test_mutation_a_reader_that_shifts_every_headed_sheet_restores_a_2_1_record_wrongly: Session() -> Session(unclassified=True)
  (the record is "unclassified"; in a CUI session it used to lower it). The digest RESTORED_2_1 is NOT changed (no value from the
  code under test written in); the twin moved too so its != still differs by the mutation only. Green on before and T (equivalent
  input there by construction).
- test_lodestar_lane_s_restore.py::test_a_restore_that_changes_the_marking_says_so_on_the_landed_page_with_scripting_off (above).
## MUTANTS (scratch/LS-FIX2/mut.py on the COPY scratch/LS-FIX2/mt; out: scratch/LS-FIX2/mutants.txt) — 21 of 21 RED BY NAME
- LS-V2's survivors re-created from LS-V2.json / its mut.py (anchors re-expressed where fixer 2 moved the line): M1 9, M2 14, M3 12
  (+M3b case-blind 10), M5 8, M6 8, M11 2, M14 2, M15 2. R-103: A1 absent keeps the session's 16, A2 absent applied not said 16.
  R-105's four: L1 rule removed 32, L2 the workbook door lowers on its own (rule not at that door) 8, L3 sentence dropped 32,
  L4 rule also blocks a raise 77. Nd: N1 toggles again 15, N2 refused but still toggled 20. G1 unknown site passes 28.
  E1a format repeated whole 8, E1b numeral unbounded 1.
- BASELINE of the copy: every file green except test_lodestar_shortcut.py's 1 copy artefact (no archive in the copy; green in T,
  gate1: 8 passed — the same artefact LS-B and LS-V2 recorded).
## GATE (T): gate1.txt (28 files) + gate2.txt (18 files, after ruff format): all green except test_lodestar_pyz.py's lockstep pair
  (test_committed_pyz_is_byte_identical_to_a_fresh_build, test_members_are_exactly_the_allowlist_and_each_is_its_source_verbatim)
  -> REBUILD NEEDED. server 197, mpp_bridge 263, java_search_roots 39, studio_browser 80, frame_browser 49, progress_page 83 ...
  `ruff check .` All checks passed; `ruff format --check .` 2278 already formatted; `mypy src/` no issues in 195; bandit rc 0.
- 3.10: archive built in a COPY (scratch/LS-FIX2/arch: 59 members, sha256 8c2bc656…; T's archive untouched); probes/p310.py under
  python3.10 -I and 3.13 -I: identical output (p310.txt / p313.txt): the marking rule x10, the format refusal x5, the switch x4.
- AFTER reproducer: repro-after.txt — F1 gone (CUI, said), R-105 (stays CUI + KEPT_CUI, xlsx/pptx/pdf), Nd (unchanged both ways),
  G1 403, E1 banner 105 characters.
## R-105 (a) — EVERY ROUTE that reaches the change, before -> after
- LODESTAR POST /onepager/restore/upload and POST /onepager-compare/restore/upload, each plain form (303, landed banner) and
  scripted (Accept: application/json, toast); doors xlsx / pptx record / pptx without record / pdf; Timeline and Compare records.
  BEFORE: a record "unclassified" set the session Unclassified (a CUI session LOWERED, "marking Unclassified applied"); a JSON record
  with no key left the session's marking, silent; any other value CUI, said. AFTER: "unclassified" into CUI -> stays CUI + KEPT_CUI;
  into Unclassified -> Unclassified, said; anything else, absent included -> CUI, said.
- LODESTAR POST /marking and POST /api/marking: BEFORE an unknown / missing word TOGGLED; AFTER refused (MARKING_REFUSED), nothing
  changed (the scripted toast says it; the form route redirects, the banner says nothing — the page's own form never sends one).
- Undo / redo (lodestar_history captures `unclassified`): unchanged — the analyst's own action may still return a restore's raise.
- POLARIS (web/app.py): NO route reaches restore_payload / restore_export (grep: callers are lodestar_actions only); POLARIS²'s
  OnePagerSession protocol (web/onepager_common.py) has no `unclassified` attribute — the product's own session is CUI only.
## NOTES / UNVERIFIED (for the lead)
- E1: the refusal still repeats a SHORT number (<= 12 digits; a string that is such a numeral; None / bool) so that 8 existing
  pins hold unmoved; anything else is fixed words. If the lead wants pure fixed words, those pins move (uid :190, schedule :930/:935).
- TEXT not mine: lanes/LS.md item 1 "never the working folder" (the lead's brief); lodestar/README.md :45 "comes back as it was
  exported … marking" is now false for a lowering restore (R-105 (b): stage F's README sentence).
- tests/lodestar/test_lodestar_progress_page.py `_call(live, "marking", page=t)` sends no word: it now gets the refusal (green; its
  walk no longer changes the marking at that step) — not moved (not a pin; flagged).
- UNVERIFIED: Windows / macOS (the Windows-branch tests SIMULATE `shutil.which`); Python 3.11 / 3.12 not run; real browsers other
  than Chromium; the www.google.com proxy refusals during gate1 not traced (R-98's class).
## STATUS: DONE (01:40Z)

## R-113 (successor of fixer 2, same id; started 02:33Z)
- READ WHOLE: _COMMON-S16.md, STAGE-RULES.md, LEAD-RULINGS-A181.md, LEAD-RULINGS-A182.md (R-101..R-113), lanes/LS.md,
  LS-FIX2.md + RETURN, LS-RV2.md + RETURN, LS-V2-RETURN + LS-V2.json findings list, LS-B/V1/FIX1/RV1 RETURNs, LS-FIX1.md, LS-RV1.md.
- Import trap (02:33Z): PYTHONPATH=T/src:T/tests -> T/src/schedule_forensics/__init__.py.
- T state at start: 18 status lines (fixer 2's work unstaged + 2 untracked modules), HEAD 1bd831ae.
- SCOPE (R-113): (1) move the four [timeline] pins of tests/reports/test_pptx_libreoffice_interop.py BY NAME (receiving session made
  Unclassified first; the attribute census keeps the marking); (2) Nd's refusal SAID on the no-script form route (red first + mutant).
  Then every test file that names a changed function, one file per run.
- Scratch: scratch/LS-FIX2/r113/
- (1) RED SEEN on T before any edit (02:37Z): `pytest tests/reports/test_pptx_libreoffice_interop.py` -> "4 failed, 17 passed"
  (r113/interop-before.txt): the four [timeline] cases, "the deck AS WRITTEN does not restore ... ['unclassified']".
- QC-3 for (1): A1 "all four fail ONLY through `_restored`'s fresh (CUI) receiving state" — read: every one reaches the failing
  assert via `_check_restore` -> `_restored` (LodestarState(), CUI). A2 "making the receiving session Unclassified keeps the
  marking a value every restore here WRITES": Timeline U record into U -> set (said "marking Unclassified applied"); Compare
  CUI record into U -> RAISE to CUI. So the move keeps the marking write exercised (Compare) — to be shown by mutant MA
  ("restore ignores the record's marking") going red BY NAME in this file after the move. Chosen over "receiving = exported's
  marking" (which would leave MA green in this file). A3 the census test keeps `unclassified` in _SET_BY["timeline"]: unchanged.
- PLAN (2): perform("marking") refusal -> `_warn(st, page, MARKING_REFUSED)` (the house refusal: banner + toast); server.py's
  `/marking` form route hands perform the page its `next` lands on (today it hands none -> the Timeline's banner even when the
  form came from Compare). Red first: new tests in test_lodestar_lane_s_fail_closed.py (landed banner says MARKING_REFUSED,
  as a warning, the other page's banner empty, one-shot).
- (1) BUILT 02:38Z: `_restored` (the helper all four reach) — receiving state made Unclassified first (`st.unclassified = True`),
  the old line `st = LodestarState()` kept in a comment with R-105 / R-113 as the reason; `_check_restore` docstring says so.
  `_SET_BY` and `test_the_sessions_exported_here_exercise_every_attribute_a_restore_writes` UNTOUCHED (marking still in the set).
  GREEN: interop "21 passed" (r113/interop-after.txt). The four tests' asserts are unchanged; the Compare cases now restore into
  an Unclassified session and must RAISE it (no assert of theirs changed).
- (2) RED: new tests in test_lodestar_lane_s_fail_closed.py — `test_a_marking_form_naming_neither_word_says_so_on_the_landed_page`
  [5 words x timeline/compare x cui/unclassified] + control `test_a_marking_form_naming_a_word_lands_with_no_refusal` [2]:
  "20 failed, 66 passed" on T before the src edit (landed banner ''; r113/failclosed-red.txt).
  FIX (02:40Z): lodestar_actions.perform("marking") refusal -> `return _warn(st, page, MARKING_REFUSED)` (banner + toast, as
  every refusal); server.py `/marking` form route hands perform `"page": landed` (compare iff next == /onepager-compare).
  GREEN "86 passed" (r113/failclosed-green.txt). Scripted route: studio_state consumes the one-shot banner (house behaviour).
- MUTANTS (copy r113/mt, == T by diff -rq; r113/mutants.txt, mutants-MA-full.txt), each RED BY NAME:
  MA restore ignores the record's marking -> interop 3 red in the copy (non-LibreOffice twins; the LO tests skip there: no
  00_REFERENCE_INTAKE) and 6 red with the intake linked in (…resaved_restores_the_slide_that_was_exported[compare],
  …schedule_fed_compare…survives_libreoffice, …[compare] twins). Under "receiving = exported's marking" MA would survive here.
  MB rule also blocks a raise -> interop 3 red. MC R-105 rule removed -> interop GREEN (by design: R-113 says the lowering is
  held by the KEPT_CUI tests) and marking_doors 32 red (test_a_file_saved_as_unclassified_never_lowers_a_cui_session_and_says_so).
  N3 form route's sentence dropped (Outcome back) -> fail_closed 20 red; N4 the form route hands no page -> 10 red ([*-compare-*]);
  N5 refusal written as a pass on both banners -> 20 red. Copy baseline: 96 passed, 11 skipped (copy artefact, intake absent).
- PINS MOVED BY NAME (R-113 (1)): tests/reports/test_pptx_libreoffice_interop.py — via `_restored`:
  test_a_deck_libreoffice_resaved_restores_the_slide_that_was_exported[timeline],
  test_mutation_a_resaved_deck_that_lost_its_record_is_caught_as_its_version_shows_it[timeline],
  test_mutation_a_deck_whose_record_is_gone_or_changed_fails_the_restore_check[timeline],
  test_mutation_a_program_that_restores_wrongly_is_caught_whatever_the_resave_did[timeline].
- GATE IN PROGRESS: r113/gate.txt — 89 files (every test file naming a changed name of the lane's src diff [r113/changed_names.txt],
  every file posting the marking, RV2's 70), one per run, background.
- GATE DONE 03:20Z (r113/gate.txt; 89 files one per run: every test file naming a changed name of the lane's src diff
  [r113/changed_names.txt, grep -w over tests/], every file posting the marking, RV2's 70): 86 green; NOT green:
  test_lodestar_pyz.py lockstep pair (test_committed_pyz_is_byte_identical_to_a_fresh_build,
  test_members_are_exactly_the_allowlist_and_each_is_its_source_verbatim) -> REBUILD NEEDED; test_pdf_export.py the two
  pdfdetach tests (environment-only, _COMMON); test_lodestar_schedule_page_browser.py::test_a_schedule_session_with_scripting_on_is_one_page_load
  1 failed in the gate (231 s run, machine shared) -> RE-RUN ALONE: "1 passed in 3.53s" (r113/rerun-sched.txt): load, not a finding.
  Lane files: fail_closed 86, marking_doors 100, marking 16, restore 13, restore_api 15, interop 21, session_payload 18,
  session_payload_uid 41, server 197, progress_page 83, mpp_bridge 263, tools 41, dates 39, doors 18, card 1, txlog 63, py310 11.
- STATICS (r113/statics.txt, mypy.txt, bandit.txt): ruff check . "All checks passed!" rc 0; format "2278 files already
  formatted" rc 0; mypy src/ "no issues found in 195 source files" rc 0; bandit rc 0.
- 3.10: lodestar_actions.py and server.py ast-parse (feature_version 3.10) + compile under python3.10. Archive built in the COPY
  (r113/mt, src == T; sha256 05a63ae3…; T's archive untouched ae3c69fb…): r113/probe/nd_form.py through the archive under
  python3.10 -I and 3.13 -I — identical output: 12 of 12 (start CUI/U x next Timeline/Compare x 'xyz'/''/no field) 303 to its
  page, marking kept, landed banner == MARKING_REFUSED, other page '', one-shot.
- The proxy refused www.google.com:443 x~60 during the gate's browser files (chrome-headless-shell; R-98's class) — not traced.
- UNVERIFIED: Windows / macOS; Python 3.11 / 3.12; browsers other than Chromium (no browser test added: the form route is
  scripting-off, measured over HTTP).
## STATUS (R-113): DONE 03:25Z — R-113 (1) and (2) built, red first, mutants red by name; gate as above. REBUILD NEEDED.
