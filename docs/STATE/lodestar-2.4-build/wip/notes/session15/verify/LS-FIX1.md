# LS-FIX1 notes (fixer after verifier 1, lane S, lead A181) — checkout wt/LS @ 1bd831ae, 2026-12-10
- Read: _COMMON-S15-BUILD whole, STAGE-RULES whole, LEAD-RULINGS-A181 whole (R-74..R-98; R-93, R-94, R-98 win), lanes/LS.md whole
  incl. AMENDED BY R-93 / R-94 / R-98, LS-B.md + LS-B-RETURN (items 1-7 built; item 7 FINISHED by the 4th builder, R-96 confirmed),
  LS-V1.json + LS-V1-RETURN + LS-V1.md whole.
- Scratch: scratch/LS-FIX1/
- MY SCOPE: verify items 1-7 by one run of each lane test file (no rebuild; item 7 is built — verify only);
  fix LS-V1-F1 (PRODUCT: marking neither word -> CUI, applied + named, R-98), T1, T2 (TEETH LAW 1: relative-NAMED PATH folder),
  T3 (opener OSError), T4 (banner kind), X1 (TEXT: "a program on this machine"), N1 (R-98: win32 os.startfile itself, no fallback).
- Import trap: PYTHONPATH=T/src:T/tests -> T/src/schedule_forensics/__init__.py, 3.13.18 (printed). TRAP SEEN: `python -I` drops
  PYTHONPATH and imported the MAIN checkout (jinja2 missing) — my probes run WITHOUT -I.
- ITEMS 1-7 VERIFIED, one run each, not rebuilt (`scratch/LS-FIX1/run-verify17.txt`): doors 18, restore 11, card 1, tools 13,
  dates 35, txlog 63 — all passed. Item 7 was FINISHED by the 4th builder (R-96 confirmed it): nothing to build.
## REPRODUCED FIRST (unchanged T)
- F1 `f1_repro.py` -> `f1-repro-before.txt`: into an Unclassified session, a record whose marking is 'CUI', '', 'Unclassified',
  'cui ', None, 0, 'secret' -> unclassified=True, sentence "The computer's date applied to both pages." (no marking). REPRODUCED.
  The xlsx carrier: the settings sheet's B8 is the marking cell (`xlsx_cells.py`).
## QC-3 (before any edit)
- A1 "restore_payload is the ONE place a record's marking reaches the session": grep `.unclassified =` in src: session_payload
  restore_payload and lodestar_actions' own marking action only; both carriers' readers (xlsx settings, the deck's settings)
  hand `marking` to restore_payload (default "cui" when the ROW is absent). SURVIVES (read).
- A2 "an ABSENT marking": the xlsx and deck readers default it to "cui"; only a JSON record (PPTX/PDF) can lack the key, and
  every writer since the record began (64643f37, ADR-0544) writes it. R-98 rules "present but neither word": absent is NOT
  changed (old == new, kept as the session's) — recorded as a NOTE, not built.
- A3 "N1 needs the transport census pin to move": `os.startfile` is a census primitive (tests/ai/test_txlog_law1.py) -> the
  pin for lodestar/__main__.py must gain it BY NAME, reason R-98. Prediction: red on test_every_transport_primitive_... first.
- A4 "mypy accepts os.startfile under `if sys.platform == "win32"`" (typeshed defines it on win32 only) — to be run.
- A5 "the win32 param of the lane's test_windows_and_macos_keep_the_standard_librarys_own_way goes red under N1" — by design
  (R-98 changes that behaviour); its win32 case moves BY NAME to the new startfile tests.
## FIXES (each red first)
- F1 (PRODUCT, LAW 1) NEW tests/lodestar/test_lodestar_lane_s_marking.py (16): through the real xlsx form route (B8 retyped:
  CUI / Unclassified / "cui " / emptied / secret / a number) + the record door (CUI, "", Unclassified, "cui ", null, 0, a list,
  secret) + 2 controls (cui, unclassified). RED on unchanged T `red-marking.txt`: 14 failed, 2 passed (the controls).
  FIX session_payload.restore_payload: `if "marking" in rec:` -> `st.unclassified = marking == "unclassified"` and the sentence
  names it ("... and marking CUI applied to both pages."). ABSENT key unchanged (R-98 "present"). GREEN 16 passed;
  restore 11, session_payload 18 passed (`green-marking.txt`); reproducer after `f1-repro-after.txt`.
- T1/T2/T3/N1: tests/lodestar/test_lodestar_lane_s_tools.py 13 -> 19: fixture also plants every tool in work/rel; _PATHS
  gains "relative-named-first" (rel:/usr/bin:/bin) -> 3 new cases; NEW test_the_opener_gets_no_relative_named_folder_on_its_path
  (T2); NEW test_an_opener_that_cannot_be_executed_is_no_browser_not_a_traceback (T3); N1: __main__.open_browser on win32 calls
  os.startfile itself (OSError -> False; nosec B606), darwin keeps webbrowser.open. PIN MOVED BY NAME (R-98):
  test_windows_and_macos_keep_the_standard_librarys_own_way[win32|darwin] -> test_macos_keeps_the_standard_librarys_own_way
  (darwin, same asserts) + NEW test_windows_opens_with_os_startfile_itself_and_never_the_bare_name_fallback[opens|fails].
  Before copy: scratch/LS-FIX1/tools-test-before.py.
- T4: test_lodestar_lane_s_restore.py: _Banner records the notice's (class, role); the banner test asserts
  ("aismat-toast aismat-toast--pass", "status"). Before copy: restore-test-before.py.
- X1 (TEXT): server.py module docstring + _may_get docstring: the no-metadata, no-Origin limit now names BOTH senders
  (a program on this machine; a browser that sends no fetch metadata for another site's image or link).
- CENSUS PIN MOVED BY NAME (A3 predicted, SEEN red `red-census.txt`: "lodestar/__main__.py: reaches ['os.startfile'] it is not
  pinned for"): tests/ai/test_txlog_law1.py TRANSPORT_SITES["lodestar/__main__.py"] += "os.startfile", reason beside it (R-98).
  GREEN 63 passed.
- MUTANTS `mutants.txt` (copy scratch/LS-FIX1/mt): V11b -> 4 red; V19 -> 1 red; V16 -> 1 red; V9 -> 2 red; F1a (pre-fix rule)
  -> 14 red; F1b (case/space-blind) -> 2 red; F1c (applied, not said) -> 14 red; N1a (pre-fix win32 via webbrowser) -> 2 red;
  N1b (startfile failure -> webbrowser) -> 1 red; N1c (failure said as opened) -> 1 red. ALL BY NAME.
- STATICS: mypy src/ no issues (195) [A4 SURVIVES]; ruff check . All checks passed (after rewrapping 2 docstrings);
  format 2276 already formatted; bandit rc 0.
- 3.10: the three changed src modules compile under 3.10; archive built in a COPY (scratch/LS-FIX1/arch, T's archive
  untouched) -> probes/p310.py under 3.10.20 -I and 3.13 -I: identical (`p310-310.txt`, `p310-313.txt`).
- IN PROGRESS: run-gate.txt (33 files, one at a time, background).
- GATE DONE `run-gate.txt` (33 files, one at a time): 32 green; tests/lodestar/test_lodestar_pyz.py 2 failed / 34 passed =
  the lockstep pair (test_committed_pyz_is_byte_identical_to_a_fresh_build,
  test_members_are_exactly_the_allowlist_and_each_is_its_source_verbatim) -> REBUILD NEEDED. Copy's fresh archive:
  test_lodestar_py310.py 11 passed (`py310-copy.txt`).
- During the mutant run the proxy reported www.google.com:443 refused x4: my processes ran pytest only (no browser) — the same
  class R-98 settled (another agent's full Chromium); not traced further.
- R-99 (added while I ran) concerns the C' lane only — nothing for lane S.
## STATUS: DONE — F1, T1, T2, T3, T4, X1, N1 fixed in T; items 1-7 verified by one run each. REBUILD NEEDED.
- NOTE for the lead (not built, R-98's "present"): a JSON record (PPTX / PDF) with NO marking key still keeps the session's
  marking; every writer since 64643f37 writes the key, so only a hand-edited record reaches it.
