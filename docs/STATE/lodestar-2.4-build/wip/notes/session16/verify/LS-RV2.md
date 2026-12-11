# LS-RV2 notes — re-verifier after fixer 2, lane S (LAW 1), lead A182. T = wt/LS @ 1bd831ae (lane staged). Started 2026-12-11 (date -u above in transcript).
- READ WHOLE: _COMMON-S16.md, STAGE-RULES.md, LEAD-RULINGS-A181.md, LEAD-RULINGS-A182.md, lanes/LS.md, the six RETURN files, LS-FIX2.md, LS-V2.json.
- IN PROGRESS: reading LS-V2.md, LS-B.md, LS-V1.*, LS-FIX1.md, LS-RV1.md.
- DONE reading all LS-* testimony (B, V1 .md/.json, FIX1, RV1, V2 .md/.json, FIX2 .md + RETURNs).
- Import trap: PYTHONPATH=T/src:T/tests -> T/src/schedule_forensics/__init__.py, 3.13.18 (01:42Z).
- T state: `git status --short` 18 lines; fixer 2's own work = `git diff` (unstaged, 12 files) + 2 untracked modules
  (test_lodestar_lane_s_fail_closed.py, _marking_doors.py). Staged = builders + fixer 1.
## (a) fixer 2's diff, read whole
- src: session_payload (one site: file_unclassified / kept_cui / KEPT_CUI; marking = rec.get -> absent None -> CUI; _format_named for E1),
  lodestar_actions (Nd: neither word -> Outcome(None, MARKING_REFUSED, "warn")), server.py (_OWN_SITES replaces _FOREIGN_SITES: G1),
  docstrings only in __main__, mpp_bridge, shortcut (X1, X2). Nothing beyond the findings in src.
- pins moved (4 sites, each with old value in comment): restore_api [3] (toast + unclassified False; tuple slot literal True guarded by
  `was[5] is True`), session_payload round trip (True->False + ADDED U->U exactness), session_payload_uid 2.1 + its mutation twin
  (input Session(unclassified=True); digest RESTORED_2_1 unchanged), lane_s_restore E-14-F2 test (now CUI export -> U session).
  None loosened: each lost assertion re-held elsewhere (U->U round trip x4 doors in marking_doors; KEPT_CUI pinned).
- OBSERVATION: Nd refusal returns Outcome(None, ...) directly, NOT the house `_warn(st, page, msg)` -> the no-script banner says
  nothing (fixer said so). To probe.
## (b) mutants: scratch/LS-RV2/mut_rv2.py (LS-V2's mut.py list VERBATIM, 41 entries — not 42: LS-V2's count; F1a/F1b/F1c/M3/M4
  anchors re-expressed at fixer 2's site; + TMD/TFC test modules; + RV1-RV12 mine on fixer 2's code). Copy scratch/LS-RV2/tree (no .git).
  DRY: 53 anchors, each exactly once. BASELINE running.
- BASELINE (copy, archive rebuilt): 21 file runs all green (scratch/LS-RV2/baseline.txt).
- MUTANTS DONE 01:55Z (scratch/LS-RV2/mutants.txt): 53 of 53 RED BY NAME, 0 not applied, 0 survive.
  LS-V2's 41 (B x15, V x4, F1a/b/c, N1a/b/c, M1-M16) all red; its 8 survivors now red by fixer 2's tests by name:
  M1 7 (tools ::test_on_windows_each_program_is_asked_for_by_its_own_name[py|powershell|pwsh] …), M2 12 (…no_full_path_is_never_taken_for_any_program[…]),
  M3 12 (marking_doors ::test_a_padded_or_recased_unclassified…), M5 8 / M6 8 (marking_doors ::test_a_record_with_no_marking_at_all…[xlsx-…|pptx-without-record-…]),
  M11 2 (lane_s_restore ::test_the_restores_sentence_is_on_the_landed_page_only), M14 2 (tools ::test_the_openers_path_holds_only_full_entries…,
  ::test_the_real_opener_is_started_with_only_full_entries…), M15 2 (dates ::test_a_record_window_of_any_other_length_is_not_taken[three-dates|two-dates-and-more]).
  Mine on fixer 2's code: RV1 R-105 rule removed 36; RV2 rule also blocks a raise 62; RV3 KEPT sentence dropped 36; RV4 rule on Timeline record only 16;
  RV5 absent keeps the session (R-103 reverted) 16; RV6 Nd toggles 20; RV7 Nd refused-but-lowered 10; RV8 G1 unknown site passes 28; RV9 E1 whole 8;
  RV10 numeral unbounded 1; RV11 int unbounded 1; RV12 same-site own 10.
## (c) PRODUCT reproducers — archive FIX2.pyz built in the copy (copy == T, diff -rq), sha256 8c2bc656… (= fixer 2's); T's archive untouched (ae3c69fb…).
- LS-V2-F1: LS-V2 probes/marking.py 310 (copied, lib repointed): NEW "TOTAL 312 cases; PRODUCT/5xx: 0" (ABSENT rows: marking cui, says CUI, every door);
  control = LS-V2's own NEW.pyz (post-fixer-1): "PRODUCT/5xx: 16" (ABSENT x pptx-record/pdf, SILENT). GONE.
- R-105 / Nd / G1 / E1 through the program: probes/rv2.py (mine) 310 new vs old: R105 8/8 OK new (stays CUI, KEPT_CUI said, form + scripted,
  xlsx/pptx/pptx-no-record/pdf) vs 8/8 lowered on control; RAISE 8/8 OK both; Nd form never moves on new, MOVED 8/8 on control; G1 xyz/cross-origin 403
  new vs 200 control; E1 banner 105 chars new vs 100,093 control. 3.10 == 3.13 (cmp) on new.
- NOTE: Nd on the FORM route says nothing (landed banner '' for xyz / '' / secret / no field): R-108's "say so" holds on the scripted route only;
  fixer used Outcome(None, …) not the house `_warn` (which writes the banner). Reachable by a hand-made request only.
## (d) lane guards once more (FIX2.pyz, 3.10): e14 — E-14-F1 8/8 refused by name, KEPTONE kept; E-14-F2 landed banner carries the sentence (+ KEPT_CUI now).
  pathrule — 0 planted runs on relative/empty/dot shapes; 6 on FULL paths naming the working folder (R-110 X1: the user's choice, words corrected).
  listen — 127.0.0.1 only, 1 socket, every flag. doors (Chromium, subset websocket/eventsource/fetch/img) "TOTAL vectors not ok: 0".
  strace on FIX2.pyz: socket 1, bind 127.0.0.1, connect() 0. Proxy's www.google.com refusals during my runs: another agent's FULL chrome
  (xvfb drvA/drvB, HOT lane) was running — R-98's class.
- GATE: running (scratch/LS-RV2/gate.txt, 66 files one at a time in T).
## (e) GATE — T, one file per pytest (scratch/LS-RV2/gate.txt): 66 files (every test file naming a changed module or lodestar_probe, + the lane's
  and fixer's files) + 4 more (label_drop 25, onepager_deck_browser 63, two guard ledgers) — all green EXCEPT:
  * test_lodestar_pyz.py lockstep pair (2) — expected: REBUILD NEEDED.
  * test_pdf_export.py the two pdfdetach tests — environment-only (named in _COMMON).
  * **tests/reports/test_pptx_libreoffice_interop.py: 4 FAILED [timeline]** — test_a_deck_libreoffice_resaved_restores_the_slide_that_was_exported,
    test_mutation_a_resaved_deck_that_lost_its_record_is_caught_as_its_version_shows_it, test_mutation_a_deck_whose_record_is_gone_or_changed_fails_the_restore_check,
    test_mutation_a_program_that_restores_wrongly_is_caught_whatever_the_resave_did — "the deck AS WRITTEN does not restore the session it was exported
    from: ['unclassified']". CAUSE MEASURED: green on the PRE-fixer-2 source (copy scratch/LS-RV2/pre: index versions of the 6 src files, cmp ==
    `git show :f`; 21 passed), red on the fixed source (copy tree: 4 failed). `_timeline_session` sets `st.unclassified = True` and `_SET_BY["timeline"]`
    holds "unclassified": the Timeline export is restored into a fresh (CUI) LodestarState — a LOWERING restore R-105 now forbids. A pin R-105 said must
    move BY NAME; fixer 2's gate (32 files) never ran this file. The behaviour is the ruled one; the GATE is red -> REOPEN (test-only fix, lead reads it).
- statics (scratch/LS-RV2/statics.txt): ruff check . "All checks passed!" rc 0; format "2278 files already formatted" rc 0; mypy "no issues found in 195
  source files" rc 0; bandit rc 0.
- 3.10: the 6 changed src modules ast-parse (feature_version 3.10) and compile under python3.10; test_lodestar_py310.py 11 passed on the copy's archive
  (== FIX2.pyz); every program probe above ran FIX2.pyz under python3.10 -I (rv2 also 3.13, byte-identical).
- T untouched by me: 18 status lines as at start; T's archive ae3c69fb…; nothing of mine still runs.
## FINDINGS STILL STANDING
- RV2-G1 (gate, REOPEN): 4 R-105 lowering pins unmoved in tests/reports/test_pptx_libreoffice_interop.py (above).
- RV2-N1 (NOTE): R-108 Nd's refusal is SAID only on the scripted route; the no-script form route lands with an empty banner (rv2.py: banner='' x8).
  Fixer used Outcome(None, …) not `_warn` (which writes the banner). Reachable only by a hand-made request; fail-closed holds.
- TEXT carried (not fixer 2's files): lanes/LS.md item 1 "never the working folder"; lodestar/README.md marking round-trip sentence (R-105 (b), stage F).
## UNVERIFIED: Windows / macOS (Windows-branch tests SIMULATE shutil.which); a real xdg-open; Python 3.11 / 3.12 (not run by me); browsers but Chromium;
  doors.py run on a subset only (websocket / eventsource / fetch / img); the proxy's www.google.com refusals during my runs not traced (another agent's
  full Chromium was running; strace of FIX2.pyz: connect() 0).
## STATUS: REOPEN (02:32Z)

# second re-verify (LS-RV2, successor after R-113's fixer-2 successor). Started 03:25Z.
- READ WHOLE: _COMMON-S16.md, STAGE-RULES.md, LEAD-RULINGS-A181.md, LEAD-RULINGS-A182.md (R-101..R-113), lanes/LS.md, LS-RV2 (above) +RETURN,
  LS-FIX2.md (incl. "R-113") + RETURN, LS-V2.md/.json/RETURN, LS-B, LS-V1, LS-FIX1, LS-RV1 (+RETURNs).
- Import trap (03:25Z): PYTHONPATH=T/src:T/tests -> T/src/schedule_forensics/__init__.py, 3.13.18. T archive ae3c69fb (untouched). HEAD 1bd831ae, 18 status lines.
- Scratch: scratch/LS-RV2/second/
## (a) second — the fix's diff (R-113 hunks read whole; the first-pass hunks re-read: unchanged from what the first re-verify read)
- src R-113: lodestar_actions.perform("marking") refusal `Outcome(None, …)` -> `return _warn(st, page, MARKING_REFUSED)` (banner + toast, the house
  refusal); server.py `/marking` form route passes `"page": landed` (compare iff next == /onepager-compare, else timeline). Nothing else in src moved.
- tests R-113: interop `_restored` gains `st.unclassified = True` (old line kept in a comment, R-105/R-113 reason) + `_check_restore` docstring;
  the four [timeline] tests' asserts, `_SET_BY` and the attribute census test UNTOUCHED (git diff). fail_closed gains the landed-banner test
  [5 words x timeline/compare x cui/unclassified] + a 2-case control. No assert deleted or loosened. Behaviour beyond the findings: none
  (the analyst's switch is untouched; only an unknown word now writes a warning banner).
- Gate list (e): changed names recomputed with the fixer's AST script in T -> identical 25 names; grep -w over tests/ with generic names
  (main, PAGES, perform, _window, _Handler, _post) filtered to files naming the defining module, unioned with the fixer's 89 and RV2's 70:
  89 files (= the fixer's set exactly; nothing my grep found is missing from it).
## (b) second — mutants: scratch/LS-RV2/second/mut2.py on a FRESH copy second/tree (src/tests/tools/lodestar/.githooks copied from T, diff -rq
  == T; 00_REFERENCE_INTAKE symlinked read-only so interop's LibreOffice cases run). = the first re-verify's 53 (LS-V2's 41 verbatim, the 5
  marking anchors re-expressed, RV1-RV12) with RV6/RV7's Nd anchor re-expressed at R-113's `_warn` site, + 6 NEW on R-113:
  RV13 form sentence dropped (Outcome back), RV14 form route hands no page, RV15 refusal written as a pass banner, RV16 MA restore ignores the
  record's marking (interop + doors), RV17 MB rule blocks a raise (interop), RV18 the interop pin reverted (`st.unclassified = True` removed).
  DRY: 59 anchors, each exactly once. BASELINE (copy, archive rebuilt): 23 files all green incl. interop 21 passed (LibreOffice ran, 0 skipped).
  Copy's archive = second/FIX2b.pyz sha256 05a63ae3… (= the fixer's r113 copy build; T's archive untouched ae3c69fb…).
- MUTANTS DONE (second/mutants.txt, mut-run.log): **59 of 59 RED BY NAME, 0 survive, 0 not applied.** LS-V2's 41 all red (its 8 survivors red by
  fixer 2's tests: M1 7, M2 12, M3 12, M5 8, M6 8, M11 2, M14 2, M15 2); RV1-RV12 red (RV6 40, RV7 20 at the new `_warn` anchor). R-113's:
  RV13 20 / RV15 20 (fail_closed ::test_a_marking_form_naming_neither_word_says_so_on_the_landed_page[*]), RV14 10 ([*-compare-*]),
  RV16 MA 66 (interop 6 by name: …resaved_restores_the_slide_that_was_exported[compare], …schedule_fed_compare…survives_libreoffice, … + doors),
  RV17 MB 6 (interop, same six), RV18 pin reverted 4 (interop the four [timeline] cases). Copy restored (src/tests == T but pycache; archive 05a63ae3).
## (c)/(d) second — reproducers through the PROGRAM (second/FIX2b.pyz, python3.10 -I; probes copied to second/probes, lib repointed)
- rv2.py 310/313 new (out/rv2-31x-new.txt, byte-identical after port masking): R-105 8/8 OK (stays CUI, KEPT_CUI said; xlsx/pptx/pptx-no-record/pdf
  x form/scripted); RAISE 8/8; Nd form + api never move (8/8), api toast = MARKING_REFUSED; G1 xyz / cross-origin 403, cross-site 403,
  same-origin 200; E1 banner 105 chars, fixed words.
- rv2.py's Nd form column reads banner='' — a PROBE ARTEFACT, measured: it calls GET /api/state (which consumes the one-shot banner) BEFORE
  reading the page. So the first re-verify's RV2-N1 "banner empty" reading was this artefact on the form-route side too? NO — the fixer saw the
  banner empty in its own red tests before its fix, and `Outcome(None, …)` wrote no banner; that note stands for the pre-R-113 code.
- NEW probe nd_form2.py (landed page read FIRST): 310 new 20/20: marking KEPT, landed banner == MARKING_REFUSED, other page '', next view ''
  (one-shot); 313 new == 310 new; CONTROL 310 old (LS-V2's NEW.pyz, post-fixer-1): 20/20 MOVED (toggled), landed banner []. R-113 (2) GONE.
- LS-V2-F1 (marking.py 310 new, out/marking-310-new.txt): "TOTAL 312 cases; PRODUCT/5xx: 0" (32 ABSENT rows: CUI, said, every door). GONE.
- (d) e14 310 new: E-14-F1 8/8 "Nothing restored …" by name, 0 HTTP 500; untouched export restores; E-14-F2 landed banner carries the sentence
  (+ KEPT_CUI). pathrule 310 new: "planted runs on relative / empty / dot shapes: 0 ; on full paths naming the working folder: 6" (R-110 X1:
  the user's choice, words corrected — accepted). listen 310 new: 13/13 LISTEN 127.0.0.1 only, sockets=1. (Chromium doors / strace NOT re-run
  this pass: server.py's door code is unchanged since the first re-verify ran them except the `/marking` form's page argument; the doors test
  file runs in the gate.)
- GATE started (second/gate.txt, 89 files, T, one per run, background).
## (e) second — GATE (second/gate.txt, T, 89 files one per pytest run, 03:42-04:26Z): 87 green; NOT green, each expected:
  test_lodestar_pyz.py lockstep pair (test_committed_pyz_is_byte_identical_to_a_fresh_build, test_members_are_exactly_the_allowlist_and_each_is_its_source_verbatim)
  -> REBUILD NEEDED; test_pdf_export.py the two pdfdetach tests (environment-only, _COMMON). Incl. interop 21 passed (the four [timeline] green),
  fail_closed 86, marking_doors 100, restore_api 15, session_payload 18 / _uid 41 / _schedule 94 / _done_part 62, server 197, progress_page 83.
- STATICS (second/statics.txt): ruff check . "All checks passed!" rc 0; format "2278 files already formatted" rc 0; mypy src/ "no issues found
  in 195 source files" rc 0; bandit rc 0.
- 3.10: the 6 changed src modules ast-parse + compile under python3.10; test_lodestar_py310.py on the COPY's fresh archive (05a63ae3): 11 passed.
- The proxy refused www.google.com:443 during the browser files of the gate and the mutant run (chrome-headless-shell; R-98's class) — not traced.
- T untouched by me: the same 19 status lines; T's archive ae3c69fb…; nothing of mine still runs.
## R-113 re-checked: (1) the four [timeline] interop pins moved exactly as ruled (receiving session Unclassified first; `_SET_BY` and the
  census untouched); green in T; RV18 (pin reverted) red 4 by name; MA/MB red 6 by name in the file. (2) Nd's refusal SAID on the form
  route: 20/20 through the archive (3.10 == 3.13), control 20/20 moved+silent; RV13/RV14/RV15 red by name.
## FINDINGS STILL STANDING: none against the lane. NOTE (carried, not fixer 2's files / stage F): lodestar/README.md marking round-trip sentence
  (R-105 (b)); lanes/LS.md item 1 words (R-113: the lead's). NOTE: the first re-verify's rv2.py Nd form column cannot see a banner (it reads
  /api/state first, which consumes it) — superseded by nd_form2.py.
## UNVERIFIED: Windows / macOS (Windows-branch tests SIMULATE shutil.which); a real xdg-open; Python 3.11 / 3.12 (not run this pass);
  browsers but Chromium; Chromium doors probe and strace NOT re-run this pass (first re-verify ran them on the pre-R-113 build).
## STATUS: PASS (04:27Z)
